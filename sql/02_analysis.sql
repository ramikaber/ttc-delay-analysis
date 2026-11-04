SELECT COUNT(*) AS total_delays FROM delays;
SELECT station, COUNT(*) AS delays
FROM delays
GROUP BY station
ORDER BY delays DESC
LIMIT 10;
SELECT station, SUM(min_delay) AS total_minutes
FROM delays
GROUP BY station
ORDER BY total_minutes DESC
LIMIT 10;
SELECT line, COUNT(*) AS delays, ROUND(AVG(min_delay), 1) AS avg_minutes
FROM delays
WHERE min_delay > 0
GROUP BY Line
ORDER BY delays DESC;
SELECT day_of_week, COUNT(*) AS delays
FROM delays
WHERE min_delay > 0
GROUP BY day_of_week
ORDER BY delays DESC;