TTC Subway Delay Analysis (SQL)
Proves: SQL (SELECT, WHERE, GROUP BY, aggregates) and data cleaning on real public data.
Data: City of Toronto Open Data, TTC Subway Delay Data, 2025, 47,915 rows.

Dashboard 
![TTC delay dashboard](dashboard/dashboard.png)
Built in Power BI Desktop from the same data. Open dashboard/ttc-delay-dashboard.pbix to explore it. It has delay counts by station, delays by month, and a day-by-hour heatmap, with a filter by subway line.

RESULTS

    - Total delays: 47,915
    - Station with the most delays: Bloor Station, 1967 delays
    - Station losing the most minutes: Eglinton Station, 4091 minutes
    - Worst line by delay count: YU, averaging 7.5 minutes
    - Worst day of the week: Thursday

HOW IT WORKS

    1. Loaded the raw CSV into SQLite as raw_delays.
    2. sql/01_clean.sql renames columns and converts minutes to numbers.
    3. sql/02_analysis.sql answers five questionos with GROUP BY queries.

RUN IT

    1. Download the CSV from open.toronto.ca into data/.
    2. In DB Browser for SQLite: File -> Import -> Table from CSV, name it raw_delays.
    3. Run sql/01_clean.sql, then sql/02_analysis.sql.

WHAT I'D DO NEXT
    
    Move the data to Azure, then add a somple prediction model.