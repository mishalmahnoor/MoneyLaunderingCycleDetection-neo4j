# import pandas as pd, random
# from faker import Faker
# fake = Faker(); 
# SEED = 42
# Faker.seed(SEED); random.seed(SEED)
# # load and rename columns
# tx = pd.read_csv("\raw\HI-Small_accounts.csv")
# tx.columns = ["ts","from_bank","from_acct","to_bank","to_acct",
# "amt_recv","cur_recv","amt_paid","cur_paid","format","is_laundering"]

# #slice all laundering accounts + every transaction
# ill = tx[tx.is_laundering == 1]
# core = set(ill.from_acct) | set(ill.to_acct)
# sl = tx[tx.from_acct.isin(core) | tx.to_acct.isin(core)].copy()
# print("rows after slice:", len(sl))          # target 100k-300k
# if len(sl) > 300_000:                         # too big? keep the earliest days
#     sl = sl.sort_values("ts").head(300_000).copy()

# sl["ts"] = pd.to_datetime(sl["ts"], format="%Y/%m/%d %H:%M").dt.strftime("%Y-%m-%dT%H:%M:%S")
# sl = sl.reset_index(drop=True)
# sl["txId"] = sl.index + 1

# #transactions
# out = sl[["txId","ts","from_acct","to_acct","amt_paid","cur_paid","format","is_laundering"]]
# out.columns = ["txId","ts","from_acct","to_acct","amount","currency","format","isLaundering"]
# out.to_csv("prep/transactions.csv", index=False)

# #accounts and banks
# a = pd.concat([sl[["from_bank","from_acct"]].set_axis(["bankId","accountId"], axis=1),
#                sl[["to_bank","to_acct"]].set_axis(["bankId","accountId"], axis=1)])
# accounts = a.drop_duplicates("accountId").copy()
# assert accounts.accountId.is_unique

# #entity (customer) mapping from accounts file
# try:
#     acc_file = pd.read_csv("raw/HI-Small_accounts.csv")
#     acc_file.columns = ["bank_name","bank_id","acct","entity_id","entity_name"]
#     ent = dict(zip(acc_file.acct, acc_file.entity_id))
#     ent_name = dict(zip(acc_file.entity_id, acc_file.entity_name))
#     bank_name = dict(zip(acc_file.bank_id.astype(str), acc_file.bank_name))
# except FileNotFoundError:
#     ent, ent_name, bank_name = {}, {}, {}
# accounts["entityId"] = accounts.accountId.map(lambda x: ent.get(x, "E_" + x))
# accounts["balance"] = [round(random.uniform(1000, 500000), 2) for _ in range(len(accounts))]
# accounts["status"] = "ACTIVE"
# accounts["bankId"] = accounts.bankId.astype(str)
# accounts.to_csv("prep/accounts.csv", index=False)

# banks = pd.DataFrame({"bankId": accounts.bankId.unique()})
# banks["name"] = banks.bankId.map(lambda b: bank_name.get(b, f"Bank {b}"))
# banks.to_csv("prep/banks.csv", index=False)

# #customers (sensitive data)
# cust_ids = accounts.entityId.unique()
# customers = pd.DataFrame({
#     "customerId": cust_ids,
#     "name": [ent_name.get(c, fake.company()) for c in cust_ids],
#     "nationalId": [fake.ssn() for _ in cust_ids],
#     "phone": [fake.phone_number() for _ in cust_ids],
#     "email": [fake.email() for _ in cust_ids],
# })
# customers.to_csv("prep/customers.csv", index=False)

# #devices used by fraud ring customers
# ring_accts = set(ill.from_acct) | set(ill.to_acct)
# ring_custs = list(accounts[accounts.accountId.isin(ring_accts)].entityId.unique())
# random.shuffle(ring_custs)
# rows, d = [], 0
# i = 0
# while i < len(ring_custs):                    # groups of 3-5 customers share one device
#     size = random.randint(3, 5)
#     d += 1
#     for c in ring_custs[i:i+size]:
#         rows.append((c, f"DEV-{d:06d}"))
#     i += size
# ring_set = set(ring_custs)
# for c in cust_ids:
#     if c not in ring_set:
#         d += 1
#         rows.append((c, f"DEV-{d:06d}"))
# pd.DataFrame(rows, columns=["customerId","deviceId"]).to_csv("prep/devices.csv", index=False)

# #alerts for 60% laundering senders
# senders = list(set(ill.from_acct) & set(accounts.accountId))
# random.shuffle(senders)
# senders = senders[: int(len(senders) * 0.6)]
# alerts = pd.DataFrame({
#     "alertId": [f"AL-{i+1:06d}" for i in range(len(senders))],
#     "accountId": senders,
#     "severity": [random.choice(["LOW","MEDIUM","HIGH"]) for _ in senders],
#     "status": [random.choice(["OPEN","UNDER_REVIEW","CLOSED"]) for _ in senders],
# })
# alerts.to_csv("prep/alerts.csv", index=False)
# print("done")

import pandas as pd, random
from faker import Faker
fake = Faker(); Faker.seed(42); random.seed(42)

# ---------- 1. Load + rename columns (duplicate 'Account' headers break LOAD CSV) ----------
tx = pd.read_csv("raw/HI-Small_Trans.csv")
tx.columns = ["ts","from_bank","from_acct","to_bank","to_acct",
              "amt_recv","cur_recv","amt_paid","cur_paid","format","is_laundering"]

# ---------- 2. Slice: all laundering accounts + every transaction touching them ----------
ill = tx[tx.is_laundering == 1]
core = set(ill.from_acct) | set(ill.to_acct)
sl = tx[tx.from_acct.isin(core) | tx.to_acct.isin(core)].copy()
print("rows after slice:", len(sl))          # target 100k-300k
if len(sl) > 300_000:                         # too big? keep the earliest days
    sl = sl.sort_values("ts").head(300_000).copy()

sl["ts"] = pd.to_datetime(sl["ts"], format="%Y/%m/%d %H:%M").dt.strftime("%Y-%m-%dT%H:%M:%S")
sl = sl.reset_index(drop=True)
sl["txId"] = sl.index + 1

# ---------- 3. transactions.csv ----------
out = sl[["txId","ts","from_acct","to_acct","amt_paid","cur_paid","format","is_laundering"]]
out.columns = ["txId","ts","from_acct","to_acct","amount","currency","format","isLaundering"]
out.to_csv("prep/transactions.csv", index=False)

# ---------- 4. accounts + banks ----------
a = pd.concat([sl[["from_bank","from_acct"]].set_axis(["bankId","accountId"], axis=1),
               sl[["to_bank","to_acct"]].set_axis(["bankId","accountId"], axis=1)])
accounts = a.drop_duplicates("accountId").copy()
assert accounts.accountId.is_unique

# entity (customer) mapping from the accounts file if you have it
try:
    acc_file = pd.read_csv("raw/HI-Small_accounts.csv")
    acc_file.columns = ["bank_name","bank_id","acct","entity_id","entity_name"]
    ent = dict(zip(acc_file.acct, acc_file.entity_id))
    ent_name = dict(zip(acc_file.entity_id, acc_file.entity_name))
    bank_name = dict(zip(acc_file.bank_id.astype(str), acc_file.bank_name))
except FileNotFoundError:
    ent, ent_name, bank_name = {}, {}, {}

accounts["entityId"] = accounts.accountId.map(lambda x: ent.get(x, "E_" + x))
accounts["balance"] = [round(random.uniform(1000, 500000), 2) for _ in range(len(accounts))]
accounts["status"] = "ACTIVE"
accounts["bankId"] = accounts.bankId.astype(str)
accounts.to_csv("prep/accounts.csv", index=False)

banks = pd.DataFrame({"bankId": accounts.bankId.unique()})
banks["name"] = banks.bankId.map(lambda b: bank_name.get(b, f"Bank {b}"))
banks.to_csv("prep/banks.csv", index=False)

# ---------- 5. customers (synthetic sensitive fields: this is what you protect in Security) ----------
cust_ids = accounts.entityId.unique()
customers = pd.DataFrame({
    "customerId": cust_ids,
    "name": [ent_name.get(c, fake.company()) for c in cust_ids],
    "nationalId": [fake.ssn() for _ in cust_ids],
    "phone": [fake.phone_number() for _ in cust_ids],
    "email": [fake.email() for _ in cust_ids],
})
customers.to_csv("prep/customers.csv", index=False)

# ---------- 6. devices: fraud-ring customers share devices on purpose ----------
ring_accts = set(ill.from_acct) | set(ill.to_acct)
ring_custs = list(accounts[accounts.accountId.isin(ring_accts)].entityId.unique())
random.shuffle(ring_custs)
rows, d = [], 0
i = 0
while i < len(ring_custs):                    # groups of 3-5 customers share one device
    size = random.randint(3, 5)
    d += 1
    for c in ring_custs[i:i+size]:
        rows.append((c, f"DEV-{d:06d}"))
    i += size
ring_set = set(ring_custs)
for c in cust_ids:
    if c not in ring_set:
        d += 1
        rows.append((c, f"DEV-{d:06d}"))
pd.DataFrame(rows, columns=["customerId","deviceId"]).to_csv("prep/devices.csv", index=False)

# ---------- 7. alerts for ~60% of laundering senders ----------
senders = list(set(ill.from_acct) & set(accounts.accountId))
random.shuffle(senders)
senders = senders[: int(len(senders) * 0.6)]
alerts = pd.DataFrame({
    "alertId": [f"AL-{i+1:06d}" for i in range(len(senders))],
    "accountId": senders,
    "severity": [random.choice(["LOW","MEDIUM","HIGH"]) for _ in senders],
    "status": [random.choice(["OPEN","UNDER_REVIEW","CLOSED"]) for _ in senders],
})
alerts.to_csv("prep/alerts.csv", index=False)
print("done")