const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const coins = client.db().collection("coins");

    const cursor = coins
      .find(
        {},
        {
          projection: {
            _id: 0,
            coin_title: 1,
            coin_year: 1,
            coin_catalog_price: 1
          }
        }
      )
      .sort({ coin_year: 1 })
      .limit(5);

    let position = 1;
    while (await cursor.hasNext()) {
      const document = await cursor.next();
      console.log(`Документ ${position++}:`);
      console.dir(document, { depth: null });
    }
  } catch (error) {
    console.error("Ошибка обработки курсора:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
