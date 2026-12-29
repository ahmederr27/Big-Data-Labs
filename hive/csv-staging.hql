CREATE TABLE clients_naif (
  client_id INT, nom STRING, ville STRING, adresse STRING,
  segment STRING, date_inscription STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
TBLPROPERTIES ("skip.header.line.count"="1");
