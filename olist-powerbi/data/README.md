# Olist source

Olist, [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), via Kaggle. The original data is attributed to Olist under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Prepared data extracts include English category mapping, selected fields, filtered canceled orders and derived delivery and cohort attributes. Their data are shared under the same license.

To rebuild the extracts, unpack the Kaggle archive into a directory and run from the project root with Node.js 22 or later:

```powershell
node tools/prepare.mjs olist "C:/path/to/olist-csv" data
```

The model uses orders, order items, customers, products, sellers, reviews and category translation. The refresh files exclude review text, payments and geolocation. This folder's CSVs are excluded from Git by default.
