DROP TABLE IF EXISTS delays;
CREATE TABLE delays AS
SELECT
	"Date"		AS delay_date,
	"Time"		AS delay_time,
	"Day"		AS day_of_week,
	"Station"	AS station,
	"Code"		AS code,
	CAST("Min Delay" AS INTEGER) AS min_delay,
	CAST("Min Gap"	 AS INTEGER) AS min_gap,
	"Line"		AS Line
FROM raw_delays;