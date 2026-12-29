MATCH (client:Client)-[sale:Vente]-(product:Produit)
RETURN count(DISTINCT client) AS customers,
       count(DISTINCT product) AS products,
       count(sale) AS sales;
