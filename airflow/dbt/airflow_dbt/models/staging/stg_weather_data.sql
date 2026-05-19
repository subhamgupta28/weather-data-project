{{
    config(
        materialized='table',
        unique_key='id'
    )
}}

with source_data as (
    SELECT *
    FROM {{ source('dev', 'raw_weather_data') }}
),

de_dup as (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY id ORDER BY inserted_at DESC) as row_num
    FROM source_data
)

select
    id,
    city,
    temperature,
    weather_descriptions,
    wind_speed,
    time as weather_time_local,
    (inserted_at + (ufc_offset || ' hours')::interval) as inserted_at_local
from de_dup
where row_num = 1