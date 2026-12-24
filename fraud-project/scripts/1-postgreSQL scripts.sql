create table bank (bank_id varchar(20) primary key, 
name text not null);

create table customer (customer_id varchar(40) primary key,
name text not null,
national_id varchar(20),
phone text,
email text);

create table account(account_id varchar(20) primary key,
bank_id varchar(20) not null references bank,
customer_id varchar(40) not null references customer,
balance numeric(14,2) check (balance >=0), status varchar(15) not null);

create table device (device_id varchar(20) primary key);

create table customer_device (customer_id varchar(40) references customer,
device_id varchar(20) references device, 
primary key (customer_id, device_id));

create table currency (currency_id serial primary key, name text unique not null);
create table payment_format (format_id serial primary key, name text unique not null);
create table transfer(tx_id bigint primary key, ts timestamp not null,
from_acct varchar(20) not null references account,
to_acct varchar(20) not null references account,
amount numeric(16,2) not null check (amount >=0),
currency_id int references currency, format_id int references payment_format,
is_laundering boolean not null);

create table alert (alert_id varchar(20) primary key,
account_id varchar(20) not null references account,
severity varchar(10), status varchar(15));