# Big Data Labs

Coursework exercises in streaming, distributed storage and data processing.

| Lab | Focus | Contents |
| --- | --- | --- |
| [Kafka and Redis](kafka-redis/) | Simulated telemetry, Kafka ingestion, Redis state and alerts | Runnable Python/Flask lab and Docker Compose |
| [HBase](hbase/) | Java client and Spark integration | Shell walkthrough and notes |
| [Hive](hive/) | CSV parsing, ORC and query plans | Reviewed excerpts and notes |
| [MongoDB](mongodb/) | Document structure and query patterns | Reviewed shell examples and notes |
| [Hadoop](hadoop/) | HDFS navigation and file operations | Command excerpts and notes |
| [Neo4j](neo4j/) | Graph modeling and Cypher exploration | Notes on the graph exercise |

## Streaming lab

```mermaid
flowchart LR
    P[Python sensor simulator] --> K[Kafka topic]
    K --> C[Python consumer]
    C --> R[(Redis state and alerts)]
    R --> F[Flask dashboard]
```

From `kafka-redis/`, install the pinned dependencies with `python -m pip install -r requirements.txt` and start Docker Desktop. Run `.\start.cmd` from PowerShell. The dashboard opens at http://127.0.0.1:5000. Kafka uses port 9092 and Redis uses 6380. Stop the Python processes and use `.\stop.cmd` when done.

The repository preparation keeps coursework binaries, class reports and original datasets outside the Git snapshot. Each lab documents its input requirements and which parts were verified.

GitHub topics proposed `big-data`, `data-engineering`, `apache-kafka`, `redis`, `hbase`, `hadoop`, `apache-hive`, `mongodb`, `neo4j`.

### Verify the telemetry demonstration

Run these commands from `kafka-redis/` after startup. The first command emits JSON locally. The next two check the Kafka topic and Redis state with Compose. The dashboard API returns an empty sensor measurement until a message reaches Redis.

```powershell
python producer.py --stdout-only --count 1 --temperature 32.5
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:19092 --describe --topic iot-sensor-data
docker compose exec -T redis redis-cli HGETALL sensor:current:capteur_salon
Invoke-RestMethod http://127.0.0.1:5000/api/sensor
```

Each storage lab documents its client and input requirements. The Hive, Hadoop, HBase, MongoDB and Neo4j exercises each require a suitable local service or client to run.

The streaming check was run with a fresh Compose project: Kafka accepted the simulated event, Redis stored the measurement and alert, and the Flask sensor API returned the reading. The temporary test containers and volumes were removed.
