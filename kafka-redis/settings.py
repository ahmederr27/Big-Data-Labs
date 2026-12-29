import os

from redis import Redis

SENSOR_ID = "capteur_salon"
TOPIC = "iot-sensor-data"
KAFKA_SERVER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:9092")
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6380/0")
CURRENT_KEY = f"sensor:current:{SENSOR_ID}"
ALERTS_KEY = "sensor:alerts"
CACHE_TTL = 300
ALERT_THRESHOLD = 30


def redis_connection():
    return Redis.from_url(
        REDIS_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2
    )
