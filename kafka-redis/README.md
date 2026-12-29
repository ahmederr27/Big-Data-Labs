# Simulation d’un capteur IoT sans fil

Le simulateur `capteur_salon` publie ses mesures JSON sur `iot-sensor-data`. Le consommateur actualise un Hash Redis et ajoute une notification dans une liste lorsque la température dépasse 30 °C. Flask lit directement Redis. Le navigateur consulte l’API toutes les deux secondes.

## Démarrage sous Windows

Ouvrir Docker Desktop en mode conteneurs Linux. Depuis ce dossier dans PowerShell, installer les dépendances Python, puis lancer le projet.

```powershell
python -m pip install -r requirements.txt
.\start.cmd
```

Le script vérifie l’accès au moteur Docker, attend que Kafka et Redis soient prêts, crée le topic si nécessaire, contrôle qu’il possède une seule partition et ouvre les trois consoles Python. Le tableau de bord est accessible sur <http://127.0.0.1:5000/> et l’API sur <http://127.0.0.1:5000/api/sensor>.

Les scripts Python utilisent Kafka sur le port local 9092 et Redis sur le port local 6380. Le conteneur Redis écoute sur 6379 en interne. Le port 6380 permet de laisser le service Memurai déjà présent sous Windows sur 6379.

Pour un lancement manuel, démarrer les services, créer le topic, puis lancer les scripts Python dans trois terminaux.

```powershell
docker compose up -d --wait
docker compose ps
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:19092 --create --if-not-exists --topic iot-sensor-data --partitions 1 --replication-factor 1
python -u consumer.py
python -u app.py
python -u producer.py
```

Le producteur émet toutes les trois secondes par défaut. Il affiche chaque mesure et son offset après acquittement. `--interval` change la cadence, `--count` fixe le nombre de mesures et `--temperature` impose une valeur pour un test. Le mode `--stdout-only` permet d’observer la génération JSON seule. Les adresses côté Python peuvent être configurées via `KAFKA_BOOTSTRAP_SERVERS` et `REDIS_URL`.

## Vérification

```powershell
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:19092 --describe --topic iot-sensor-data
docker compose exec -T kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server kafka:19092 --topic iot-sensor-data --from-beginning --max-messages 3 --property print.offset=true --property print.partition=true
docker compose exec -T redis redis-cli HGETALL sensor:current:capteur_salon
docker compose exec -T redis redis-cli HGET sensor:current:capteur_salon temperature
docker compose exec -T redis redis-cli TTL sensor:current:capteur_salon
docker compose exec -T redis redis-cli EXISTS sensor:current:capteur_salon
docker compose exec -T redis redis-cli LRANGE sensor:alerts 0 -1
```

Arrêter le producteur continu avec Ctrl+C et relever le contenu initial de la liste d’alertes. Envoyer une mesure de 30 °C avec `python producer.py --count 1 --temperature 30`, puis vérifier que la liste garde le même contenu. Envoyer une mesure de 32,5 °C avec `python producer.py --count 1 --temperature 32.5`, puis vérifier qu’elle apparaît en tête de liste.

Consulter le TTL après chaque mesure. À partir de la dernière réception par le consommateur, attendre au moins 300 secondes sans produire de nouvelle mesure. Les commandes `TTL` et `EXISTS` doivent alors renvoyer respectivement `-2` et `0`. Le tableau de bord doit afficher « Hors ligne ». Les alertes récentes restent visibles après l’expiration du Hash.

Pour terminer, arrêter les trois consoles Python avec Ctrl+C, puis lancer `.\stop.cmd`. Les volumes conservent les données des services entre les démarrages.

Kafka monte son volume nommé dans `/var/lib/kafka/data`, le répertoire préparé pour l'utilisateur du conteneur. En cas de volume existant non accessible, faire contrôler ses permissions avant de le réutiliser.
