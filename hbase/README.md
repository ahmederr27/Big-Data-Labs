# HBase and Spark

The coursework used two Maven exercises: a Java client that writes and reads HBase cells, and a Spark job that reads HBase rows using an input format. The reviewed local versions used HBase 2.5.8 and Spark 3.5.0.

A typical HBase row key sorts lexicographically. The column family is declared at table creation and qualifiers identify fields within that family. The following shell commands exercise those operations with a dedicated training table.

```ruby
create 'portfolio_lab_telemetry', 'sensor'
put 'portfolio_lab_telemetry', 'demo-001', 'sensor:temperature', '26.5'
get 'portfolio_lab_telemetry', 'demo-001'
scan 'portfolio_lab_telemetry', { LIMIT => 10 }
```

The two Java modules were compiled in the local audit. This public lab includes the shell walkthrough. The course-distributed Java modules and sample records remain in the local coursework.
