-- Shift report: boxes by result
SELECT result, COUNT(*) AS boxes, ROUND(SUM(net_g) / 1000.0, 1) AS total_kg
FROM box_log GROUP BY result ORDER BY boxes DESC;

-- Reject rate (%) by recipe
SELECT recipe,
       ROUND(100.0 * SUM(result <> 'ACCEPT') / COUNT(*), 2) AS weigh_reject_pct,
       (SELECT COUNT(*) FROM metal_reject m WHERE m.recipe = b.recipe) AS metal_rejects
FROM box_log b GROUP BY recipe;

-- Giveaway on fixed-weight product (recipe 2, nominal 1000 g): grams given away per accepted pack
SELECT ROUND(AVG(net_g - 1000), 1) AS avg_giveaway_g, COUNT(*) AS packs
FROM box_log WHERE recipe = 2 AND result = 'ACCEPT';

-- Alarm frequency: the "bad actors" list used in alarm rationalization (ISA-18.2)
SELECT tag, priority, COUNT(*) AS activations
FROM alarm_log WHERE state = 'ACTIVE' GROUP BY tag, priority ORDER BY activations DESC;

-- Traceability: find a box from its label serial
SELECT * FROM box_log WHERE serial = 125;
