import argparse
import itertools
import json
import math
import random
import time

from kafka import KafkaProducer
from kafka.errors import KafkaError

from settings import KAFKA_SERVER, SENSOR_ID, TOPIC


def reading(fixed_temperature, battery):
    temperature = random.uniform(22, 34) if fixed_temperature is None else fixed_temperature
    return {
        "sensor_id": SENSOR_ID,
        "timestamp": int(time.time()),
        "temperature": round(temperature, 2),
        "humidity": round(random.uniform(45, 65), 1),
        "battery": round(battery, 1),
    }


def main():
    parser = argparse.ArgumentParser(description="Simulateur du capteur capteur_salon")
    parser.add_argument("--interval", type=float, default=3, help="intervalle en secondes")
    parser.add_argument("--count", type=int, default=0, help="0 pour un flux continu")
    parser.add_argument("--temperature", type=float, help="valeur fixe pour un essai")
    parser.add_argument("--stdout-only", action="store_true", help="simulation locale sans Kafka")
    args = parser.parse_args()
    if not math.isfinite(args.interval) or args.interval <= 0 or args.count < 0:
        parser.error("intervalle strictement positif et nombre de messages positif ou nul requis")
    if args.temperature is not None and not math.isfinite(args.temperature):
        parser.error("la temperature doit etre un nombre fini")

    producer = None
    try:
        if not args.stdout_only:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_SERVER, acks="all", enable_idempotence=True
            )
        battery = 98.0
        sequence = range(args.count) if args.count else itertools.count()
        for index in sequence:
            message = json.dumps(reading(args.temperature, battery), allow_nan=False)
            print(message, flush=True)
            if producer is not None:
                metadata = producer.send(
                    TOPIC, key=SENSOR_ID.encode(), value=message.encode()
                ).get(timeout=20)
                print(f"Kafka partition={metadata.partition} offset={metadata.offset}", flush=True)
            battery = max(0, battery - 0.1)
            if not args.count or index + 1 < args.count:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Simulateur arrete.")
    except KafkaError as error:
        parser.exit(1, f"Erreur Kafka ({KAFKA_SERVER}): {error}\n")
    finally:
        if producer is not None:
            producer.close(timeout=5)


if __name__ == "__main__":
    main()
