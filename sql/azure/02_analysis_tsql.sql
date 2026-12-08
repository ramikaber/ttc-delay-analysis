-- 1. Total delay records
SELECT COUNT(*) AS total_delays FROM dbo.delays;

-- 2. Top 10 stations by number of delays
SELECT TOP 10 station, COUNT(*) AS delays
FROM dbo.delays
GROUP BY station
ORDER BY delays DESC;

-- 3. Top 10 stations by total minutes lost
SELECT TOP 10 station, SUM(min_delay) AS total_minutes
FROM dbo.delays
GROUP BY station
ORDER BY total_minutes DESC;

-- 4. Delays and average length per line (1+ minutes)
SELECT line,
       COUNT(*) AS delays,
       ROUND(AVG(CAST(min_delay AS FLOAT)), 2) AS avg_minutes
FROM dbo.delays
WHERE min_delay > 0
GROUP BY line
ORDER BY delays DESC;

-- 5. Delays per day of the week (1+ minutes)
SELECT day_of_week, COUNT(*) AS delays
FROM dbo.delays
WHERE min_delay > 0
GROUP BY day_of_week
ORDER BY delays DESC;

-- 6. Reconciliation against the Power BI dashboard
-- Expected: 16548 delays, 126575 minutes, 7.65 average
SELECT COUNT(*) AS delays,
       SUM(min_delay) AS total_minutes,
       ROUND(AVG(CAST(min_delay AS FLOAT)), 2) AS avg_minutes
FROM dbo.delays
WHERE line IN ('YU','BD','SHP') AND min_delay >= 1;