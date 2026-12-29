const sample = db.getSiblingDB("portfolio_mongodb_lab");
printjson(sample.orders.find({_id: {$in: [1, 2, 3, 4]}}).toArray());
