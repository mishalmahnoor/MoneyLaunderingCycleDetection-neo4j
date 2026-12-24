--cycle query (3-hops in a relational database)
set statement_timeout = '120s';
select t1.from_acct AS a, t1.to_acct AS b, t2.to_acct AS c, COUNT(*) AS combos
FROM transfer t1
JOIN transfer t2 ON t2.from_acct = t1.to_acct
JOIN transfer t3 ON t3.from_acct = t2.to_acct AND t3.to_acct = t1.from_acct
WHERE t1.is_laundering AND t2.is_laundering AND t3.is_laundering
  AND t1.to_acct   <> t1.from_acct
  AND t2.to_acct   <> t1.from_acct
  AND t2.to_acct   <> t1.to_acct
GROUP BY 1, 2, 3
ORDER BY combos DESC
LIMIT 10;

SELECT from_acct, COUNT(*) AS n FROM transfer GROUP BY 1 ORDER BY n DESC OFFSET 4 LIMIT 3;
--hub account:
SELECT from_acct, COUNT(*) AS n FROM transfer GROUP BY 1 HAVING COUNT(*) BETWEEN 3 AND 6 LIMIT 3;

--check whether there are any indexes:
--done on psql

set max_parallel_workers_per_gather = 0;
SET statement_timeout = '120s';

--cycle account:
SELECT t1.from_acct AS a, t1.to_acct AS b, t2.to_acct AS c, COUNT(*) AS combos
FROM transfer t1
JOIN transfer t2 ON t2.from_acct = t1.to_acct
JOIN transfer t3 ON t3.from_acct = t2.to_acct AND t3.to_acct = t1.from_acct
WHERE t1.from_acct = '811C597B0'
  AND t1.to_acct <> t1.from_acct
  AND t2.to_acct <> t1.from_acct
  AND t2.to_acct <> t1.to_acct
GROUP BY 1, 2, 3
ORDER BY combos DESC;
