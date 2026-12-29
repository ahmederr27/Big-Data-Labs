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
