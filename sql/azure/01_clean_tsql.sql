DROP TABLE IF EXISTS dbo.delays;

SELECT
    [Date]                    AS delay_date,
    [Time]                    AS delay_time,
    [Day]                     AS day_of_week,
    Station                   AS station,
    Code                      AS code,
    CAST(Min_Delay AS INT)    AS min_delay,
    CAST(Min_Gap AS INT)      AS min_gap,
    Bound                     AS bound,
    Line                      AS line
INTO dbo.delays
FROM dbo.raw_delays;