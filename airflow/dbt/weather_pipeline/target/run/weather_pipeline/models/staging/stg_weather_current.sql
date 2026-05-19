
  
    

  create  table "weather_data"."dev_staging"."stg_weather_current__dbt_tmp"
  
  
    as
  
  (
    

with source_data as (
    select
        id,
        city_name,
        location_latitude,
        location_longitude,
        temperature_2m,
        wind_speed_10m,
        relative_humidity_2m,
        weather_code,
        observation_time,
        fetch_timestamp,
        inserted_at,
        raw_data,
        -- Add row number for deduplication if needed
        row_number() over (
            partition by city_name, observation_time 
            order by inserted_at desc
        ) as rn
    from "weather_data"."dev"."open_weather_data"
)

select
    id,
    city_name,
    location_latitude,
    location_longitude,
    temperature_2m::numeric(5,2) as temperature_celsius,
    wind_speed_10m::numeric(6,2) as wind_speed_kmh,
    relative_humidity_2m::int as relative_humidity_percent,
    weather_code,
    observation_time,
    fetch_timestamp,
    inserted_at,
    current_timestamp as dbt_load_timestamp,
    raw_data
from source_data
where rn = 1  -- Keep only the most recent record per city per time
  );
  