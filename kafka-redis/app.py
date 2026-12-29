import json

from flask import Flask, jsonify, render_template
from redis.exceptions import RedisError

from settings import ALERTS_KEY, ALERT_THRESHOLD, CURRENT_KEY, SENSOR_ID, redis_connection

app = Flask(__name__)
cache = redis_connection()


@app.get("/")
def dashboard():
    return render_template("index.html", threshold=ALERT_THRESHOLD)


@app.get("/api/sensor")
def sensor():
    try:
        with cache.pipeline() as query:
            query.hgetall(CURRENT_KEY)
            query.lrange(ALERTS_KEY, 0, 19)
            latest, raw_alerts = query.execute()
    except RedisError:
        return jsonify(error="Redis est indisponible."), 503, {"Cache-Control": "no-store"}

    measurements = None
    if latest:
        measurements = {
            "temperature": float(latest["temperature"]),
            "humidity": float(latest["humidity"]),
            "battery": float(latest["battery"]),
            "last_update": int(latest["last_update"]),
        }
    return jsonify(
        sensor_id=SENSOR_ID,
        status="online" if latest else "offline",
        measurements=measurements,
        alerts=[json.loads(alert) for alert in raw_alerts],
    ), 200, {"Cache-Control": "no-store"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
