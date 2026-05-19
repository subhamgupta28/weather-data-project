{{
    config(
        materialized='table',
        schema='mart',
        tags=['weather', 'analytics'],
        indexes=[
            {'columns': ['city_name', 'observation_date'], 'type': 'btree'},
            {'columns': ['observation_date'], 'type': 'btree'}
        ]
    )
}}

with current_weather as (
    select
        city_name,
        location_latitude,
        location_longitude,
        temperature_celsius,
        wind_speed_kmh,
        relative_humidity_percent,
        weather_code,
        observation_time,
        fetch_timestamp,
        inserted_at
    from {{ ref('stg_weather_current') }}
),

hourly_aggregates as (
    select
        city_name,
        date(observation_time) as observation_date,
        extract(hour from observation_time) as hour_of_day,
        
        -- Temperature statistics
        round(avg(temperature_celsius)::numeric, 2) as avg_temperature_celsius,
        round(min(temperature_celsius)::numeric, 2) as min_temperature_celsius,
        round(max(temperature_celsius)::numeric, 2) as max_temperature_celsius,
        
        -- Wind statistics
        round(avg(wind_speed_kmh)::numeric, 2) as avg_wind_speed_kmh,
        round(max(wind_speed_kmh)::numeric, 2) as max_wind_speed_kmh,
        
        -- Humidity statistics
        round(avg(relative_humidity_percent)::numeric, 2) as avg_humidity_percent,
        
        -- Count of observations
        count(*) as observation_count,
        
        max(observation_time) as latest_observation_time
    from {{ ref('stg_weather_hourly') }}
    group by city_name, date(observation_time), extract(hour from observation_time)
),

daily_aggregates as (
    select
        city_name,
        date(observation_time) as observation_date,
        
        -- Temperature statistics for the day
        round(avg(temperature_celsius)::numeric, 2) as daily_avg_temperature_celsius,
        round(min(temperature_celsius)::numeric, 2) as daily_min_temperature_celsius,
        round(max(temperature_celsius)::numeric, 2) as daily_max_temperature_celsius,
        
        -- Wind statistics for the day
        round(avg(wind_speed_kmh)::numeric, 2) as daily_avg_wind_speed_kmh,
        round(max(wind_speed_kmh)::numeric, 2) as daily_max_wind_speed_kmh,
        
        -- Humidity statistics for the day
        round(avg(relative_humidity_percent)::numeric, 2) as daily_avg_humidity_percent,
        
        count(*) as hourly_observations_count,
        max(observation_time) as last_observation_time
    from {{ ref('stg_weather_hourly') }}
    group by city_name, date(observation_time)
)

select
    cw.city_name,
    cw.location_latitude,
    cw.location_longitude,
    cw.temperature_celsius as current_temperature_celsius,
    cw.wind_speed_kmh as current_wind_speed_kmh,
    cw.relative_humidity_percent as current_humidity_percent,
    cw.weather_code as current_weather_code,
    cw.observation_time as current_observation_time,
    
    -- Daily aggregates
    da.observation_date,
    da.daily_avg_temperature_celsius,
    da.daily_min_temperature_celsius,
    da.daily_max_temperature_celsius,
    da.daily_avg_wind_speed_kmh,
    da.daily_max_wind_speed_kmh,
    da.daily_avg_humidity_percent,
    da.hourly_observations_count,
    
    -- Hourly data
    ha.hour_of_day,
    ha.avg_temperature_celsius as hourly_avg_temperature_celsius,
    ha.min_temperature_celsius as hourly_min_temperature_celsius,
    ha.max_temperature_celsius as hourly_max_temperature_celsius,
    ha.avg_wind_speed_kmh as hourly_avg_wind_speed_kmh,
    ha.max_wind_speed_kmh as hourly_max_wind_speed_kmh,
    ha.avg_humidity_percent as hourly_avg_humidity_percent,
    
    -- Metadata
    cw.fetch_timestamp,
    cw.inserted_at,
    current_timestamp as dbt_load_timestamp
    
from current_weather cw
left join daily_aggregates da 
    on cw.city_name = da.city_name 
    and date(cw.observation_time) = da.observation_date
left join hourly_aggregates ha 
    on cw.city_name = ha.city_name 
    and date(cw.observation_time) = ha.observation_date
    and extract(hour from cw.observation_time) = ha.hour_of_day