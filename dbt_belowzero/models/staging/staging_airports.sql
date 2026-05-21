WITH airports_regions_join AS (
    SELECT * 
    FROM {{source('hurricane_ian', 'airports')}}
    LEFT JOIN {{source('hurricane_ian', 'regions')}}
    USING (country)
)
SELECT * FROM airports_regions_join