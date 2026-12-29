@echo off
setlocal
pushd "%~dp0" || exit /b 1

python -c "import kafka, redis, flask"
if errorlevel 1 goto failed

docker info --format "{{.OSType}}"
if errorlevel 1 goto failed

docker compose up -d --wait
if errorlevel 1 goto failed

docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:19092 --create --if-not-exists --topic iot-sensor-data --partitions 1 --replication-factor 1
if errorlevel 1 goto failed

python -c "from kafka import KafkaConsumer; from settings import KAFKA_SERVER, TOPIC; consumer=KafkaConsumer(bootstrap_servers=KAFKA_SERVER, bootstrap_timeout_ms=10000, allow_auto_create_topics=False); partitions=consumer.partitions_for_topic(TOPIC); consumer.close(); raise SystemExit(0 if partitions == {0} else 'Le topic iot-sensor-data doit avoir une seule partition.')"
if errorlevel 1 goto failed

start "TP IoT - consommateur" python -u consumer.py
start "TP IoT - Flask" python -u app.py
start "TP IoT - simulateur" python -u producer.py
echo Tableau de bord http://127.0.0.1:5000
popd
exit /b 0

:failed
echo Le projet n'a pas pu demarrer. Consultez le message ci-dessus.
popd
exit /b 1
