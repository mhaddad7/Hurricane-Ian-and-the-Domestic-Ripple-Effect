{{ config(materialized='view') }}

WITH flights_ian_cleaned AS (
    SELECT * 
    FROM {{source('hurricane_ian', 'flights_ian')}}
)
SELECT * FROM flights_ian_cleaned