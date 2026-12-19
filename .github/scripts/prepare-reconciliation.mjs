import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { olist, writeCsv } from '../../olist-powerbi/tools/prepare.mjs';
import { rossmann } from '../../rossmann-controlling/tools/prepare.mjs';
import { adherence } from '../../adherence-analysis/tools/prepare.mjs';
import { airQuality } from '../../alexandria-air-quality/tools/prepare.mjs';

const output = path.resolve(process.argv[2] ?? '.');
const source = fs.mkdtempSync(path.join(os.tmpdir(), 'olist-ci-'));
const make = (name, columns, rows) => writeCsv(source, name, columns, rows);

make('olist_customers_dataset', ['customer_id', 'customer_unique_id', 'customer_city', 'customer_state'], [
  ['c1', 'buyer1', 'sao paulo', 'SP'], ['c2', 'buyer1', 'sao paulo', 'SP'], ['c3', 'buyer2', 'recife', 'PE']
]);
make('olist_orders_dataset', [
  'order_id', 'customer_id', 'order_status', 'order_purchase_timestamp', 'order_approved_at',
  'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date'
], [
  ['o1', 'c1', 'delivered', '2017-01-02', '2017-01-02', '2017-01-03', '2017-01-04', '2017-01-05'],
  ['o2', 'c2', 'delivered', '2017-02-02', '2017-02-02', '2017-02-03', '2017-02-15', '2017-02-07'],
  ['o3', 'c3', 'canceled', '2017-03-02', '', '', '', '2017-03-05']
]);
make('olist_products_dataset', ['product_id', 'product_category_name'], [
  ['p1', 'sample'], ['p2', 'sample']
]);
make('olist_sellers_dataset', ['seller_id', 'seller_state'], [['s1', 'SP']]);
make('olist_order_items_dataset', ['order_id', 'order_item_id', 'product_id', 'seller_id', 'price', 'freight_value'], [
  ['o1', 1, 'p1', 's1', 100, 5],
  ['o2', 1, 'p1', 's1', 30, 7],
  ['o2', 2, 'p2', 's1', 20, 2],
  ['o3', 1, 'p1', 's1', 100, 5]
]);
make('olist_order_reviews_dataset', [
  'review_id', 'order_id', 'review_score', 'review_creation_date', 'review_answer_timestamp'
], [['r1', 'o1', 5, '2017-01-04', '2017-01-05'], ['r2', 'o2', 1, '2017-02-15', '2017-02-16']]);
make('product_category_name_translation', ['product_category_name', 'product_category_name_english'], [['sample', 'sample']]);

olist(source, path.join(output, 'olist-powerbi', 'data'));
rossmann(null, path.join(output, 'rossmann-controlling', 'data'));
adherence(path.join(output, 'adherence-analysis', 'data'));
airQuality(output);
