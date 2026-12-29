#!/usr/bin/env sh
set -eu

hdfs dfsadmin -report
hdfs dfs -ls /
