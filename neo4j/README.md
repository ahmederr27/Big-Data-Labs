# Neo4j

The local coursework models customer purchases. `Client` and `Produit` nodes are connected by `Vente` relationships. The original script remains local while the provenance of its sample records is reviewed.

After loading authorized practice data into a disposable graph, run [the Cypher query](inspect-sales.cypher) in Neo4j Browser or with `cypher-shell -f inspect-sales.cypher`. It checks the shape of the imported graph by counting distinct customers, products and sales.
