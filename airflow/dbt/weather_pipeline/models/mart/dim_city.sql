{{
    config(
        materialized='table',
        schema='mart',
        tags=['weather', 'dimension'],
        indexes=[
            {'columns': ['city_name'], 'type': 'btree'}
        ]
    )
}}

with distinct_cities as (
    select distinct
        city_name,
        location_latitude,
        location_longitude
    from {{ source('dev', 'open_weather_data') }}
    
    union all
    
    select distinct
        city_name,
        location_latitude,
        location_longitude
    from {{ source('dev', 'raw_weather_hourly') }}
)

select
    -- Generate surrogate key using MD5 hash of city name and coordinates
    abs(('x' || substr(md5(city_name || location_latitude::text || location_longitude::text), 1, 8))::bit(32)::bigint) as city_key,
    row_number() over (order by city_name) as city_id,
    city_name,
    location_latitude,
    location_longitude,
    -- Calculate approximate timezone based on longitude (rough estimation)
    round((location_longitude + 7.5) / 15)::int as estimated_timezone_offset,
    current_timestamp as dbt_load_timestamp
from distinct_cities
where city_name is not null
order by city_name