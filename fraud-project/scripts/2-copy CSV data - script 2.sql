\set ON_ERROR_STOP on
--connect to database
\c fraud_sql
begin;


--load base tables
\copy bank(bank_id, name) from 'C:/FraudDetection Project/fraud-project/prep/banks.csv' with (format csv, header true);
\copy customer (customer_id, name, national_id, phone, email) from 'C:/FraudDetection Project/fraud-project/prep/customers.csv' with (format csv, header true);
\copy account (bank_id, account_id,customer_id, balance, status) from 'C:/FraudDetection Project/fraud-project/prep/accounts.csv' with (format csv, header true);
\copy alert (alert_id, account_id, severity, status) from 'C:/FraudDetection Project/fraud-project/prep/alerts.csv' with (format csv, header true);

--devices stage them and then split into device
create table stg_dev (customer_id varchar(40), device_id varchar(20));
\copy stg_dev from 'C:/FraudDetection Project/fraud-project/prep/devices.csv' with (format csv, header true, encoding 'utf8')
insert into device (device_id) select distinct device_id from stg_dev;
insert into customer_device (customer_id, device_id) select customer_id, device_id from stg_dev;
drop table stg_dev;

--transactions, stage and lookup final tables
create table stg_tx(
tx_id bigint, 
ts timestamp,
from_acct varchar(20),
to_acct varchar(20),
amount numeric(16,2),
currency text, payment_format text, is_laundering boolean);

\copy stg_tx from 'C:/FraudDetection Project/fraud-project/prep/transactions.csv' with (format csv, header true, encoding 'utf8')

insert into currency (name) select distinct currency from stg_tx where currency is not null;
insert into payment_format (name) select distinct payment_format from stg_tx where payment_format is not null;

insert into transfer (tx_id, ts, from_acct, to_acct, amount, currency_id, format_id, is_laundering )
select s.tx_id, s.ts, s.from_acct, s.to_acct, s.amount, c.currency_id, p.format_id, s.is_laundering
from stg_tx s
left join currency c on s.currency = c.name
left join payment_format p on s.payment_format = p.name;

drop table stg_tx;

commit;
analyze;

--verify
SELECT 'bank' AS table_name, COUNT(*) FROM bank
UNION ALL SELECT 'customer', COUNT(*) FROM customer
UNION ALL SELECT 'device', COUNT(*) FROM device
UNION ALL SELECT 'customer_device', COUNT(*) FROM customer_device
UNION ALL SELECT 'account', COUNT(*) FROM account
UNION ALL SELECT 'alert', COUNT(*) FROM alert
UNION ALL SELECT 'currency', COUNT(*) FROM currency
UNION ALL SELECT 'payment_format', COUNT(*) FROM payment_format
UNION ALL SELECT 'transfer', COUNT(*) FROM transfer;