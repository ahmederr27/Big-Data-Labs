import json
import math
import time

from kafka import KafkaConsumer
from redis.exceptions import ConnectionError, TimeoutError

from settings import (
    ALERT_THRESHOLD, ALERTS_KEY, CACHE_TTL, CURRENT_KEY,
    KAFKA_SERVER, SENSOR_ID, TOPIC, redis_connection,
)


def decode_reading(value):
    data = json.loads(value)
    if not isinstance(data, dict) or data.get("sensor_id") != SENSOR_ID:
        raise ValueError("Identifiant de capteur invalide")
    timestamp = data.get("timestamp")
    if type(timestamp) is not int or timestamp < 0:
        raise ValueError("Horodatage Unix invalide")
    for field in ("temperature", "humidity", "battery"):
        number = data.get(field)
        if type(number) not in (int, float) or not math.isfinite(number):
            raise ValueError(f"Mesure invalide: {field}")
        if field != "temperature" and not 0 <= number <= 100:
            raise ValueError(f"Pourcentage invalide: {field}")
    return data


def process_reading(cache, data, event_id):
    temperature = data["temperature"]
    current = {key: data[key] for key in ("temperature", "humidity", "battery")}
    current["last_update"] = data["timestamp"]
    alert = temperature > ALERT_THRESHOLD
    if alert:
        notification = json.dumps({
            "event_id": event_id,
            "sensor_id": SENSOR_ID,
            "temperature": temperature,
            "timestamp": data["timestamp"],
        })
        # Ce marqueur protège la liste lors d'une relivraison du même offset.
        dedup_key = f"sensor:alert:processed:{event_id}"
        with cache.pipeline() as transaction:
            transaction.watch(dedup_key)
            already_processed = transaction.exists(dedup_key)
            transaction.multi()
            transaction.hset(CURRENT_KEY, mapping=current)
            transaction.expire(CURRENT_KEY, CACHE_TTL)
            if not already_processed:
                transaction.lpush(ALERTS_KEY, notification)
                transaction.set(dedup_key, 1, ex=7 * 24 * 3600)
            transaction.execute()
    else:
        with cache.pipeline() as transaction:
            transaction.hset(CURRENT_KEY, mapping=current)
            transaction.expire(CURRENT_KEY, CACHE_TTL)
            transaction.execute()
    return alert


def main():
    from redis.exceptions import WatchError

    cache = redis_connection()
    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_SERVER,
        group_id="iot-cache",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        max_poll_records=1,
    )
    print(f"Consommateur en ecoute sur {TOPIC}", flush=True)
    try:
        for record in consumer:
            event_id = f"{record.partition}:{record.offset}:{record.timestamp}"
            try:
                data = decode_reading(record.value)
            except (ValueError, OverflowError) as error:
                print(f"Message ignore ({event_id}): {error}", flush=True)
            else:
                while True:
                    try:
                        alert = process_reading(cache, data, event_id)
                        break
                    except (ConnectionError, TimeoutError, WatchError) as error:
                        print(f"Redis, nouvelle tentative: {error}", flush=True)
                        time.sleep(2)
                print(
                    f"partition={record.partition} offset={record.offset} | "
                    f"{SENSOR_ID} {data['temperature']} C | TTL={CACHE_TTL}s | "
                    f"alerte={'oui' if alert else 'non'}",
                    flush=True,
                )
            consumer.commit()
    except KeyboardInterrupt:
        print("Consommateur arrete.")
    finally:
        consumer.close()
        cache.close()


if __name__ == "__main__":
    main()
