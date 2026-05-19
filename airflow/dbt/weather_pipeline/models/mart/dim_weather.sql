{{
    config(
        materialized='table',
        schema='mart',
        tags=['weather', 'dimension']
    )
}}

-- WMO Weather interpretation codes
-- Reference: https://www.noaa.gov/media/news/noaa-releases-weather-code-conversion-standards

select
    code,
    description,
    category,
    is_severe
from (
    values
        (0, 'Clear sky', 'Clear', false),
        (1, 'Mainly clear', 'Mostly Clear', false),
        (2, 'Partly cloudy', 'Cloudy', false),
        (3, 'Overcast', 'Cloudy', false),
        (45, 'Foggy', 'Fog', false),
        (48, 'Depositing rime fog', 'Fog', false),
        (51, 'Light drizzle', 'Drizzle', false),
        (53, 'Moderate drizzle', 'Drizzle', false),
        (55, 'Dense drizzle', 'Drizzle', false),
        (61, 'Slight rain', 'Rain', false),
        (63, 'Moderate rain', 'Rain', false),
        (65, 'Heavy rain', 'Rain', true),
        (71, 'Slight snow', 'Snow', false),
        (73, 'Moderate snow', 'Snow', false),
        (75, 'Heavy snow', 'Snow', true),
        (77, 'Snow grains', 'Snow', false),
        (80, 'Slight rain showers', 'Showers', false),
        (81, 'Moderate rain showers', 'Showers', false),
        (82, 'Violent rain showers', 'Showers', true),
        (85, 'Slight snow showers', 'Snow', false),
        (86, 'Heavy snow showers', 'Snow', true),
        (95, 'Thunderstorm', 'Thunderstorm', true),
        (96, 'Thunderstorm with slight hail', 'Thunderstorm', true),
        (99, 'Thunderstorm with heavy hail', 'Thunderstorm', true)
) as weather_codes(code, description, category, is_severe)