const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const coins = client.db().collection("coins");

    const pipeline = [
      { $unwind: "$features" },
      {
        $group: {
          _id: "$features",
          coin_count: { $sum: 1 },
          avg_catalog_price: { $avg: "$coin_catalog_price" }
        }
      },
      { $sort: { coin_count: -1, _id: 1 } }
    ];

    const result = await coins.aggregate(pipeline).toArray();

    console.log("Количество монет и средняя каталожная цена по признакам:");
    console.dir(result, { depth: null });
  } catch (error) {
    console.error("Ошибка агрегации:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
