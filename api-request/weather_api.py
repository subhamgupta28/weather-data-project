import requests
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_weather_data(latitude: float, longitude: float, city_name: str = None):
    """
    Fetch weather data from Open-Meteo API for given coordinates.
    
    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
        city_name: Optional city name for reference
    
    Returns:
        Dictionary containing current and hourly weather data
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m,relative_humidity_2m,weather_code",
            "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
            "forecast_days": 1
        }
        
        logger.info(f"Fetching weather data for coordinates: {latitude}, {longitude}")
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Enrich with city name and metadata
        data['city_name'] = city_name or f"Lat:{latitude},Lon:{longitude}"
        data['location_latitude'] = latitude
        data['location_longitude'] = longitude
        data['fetch_timestamp'] = datetime.utcnow().isoformat()
        
        logger.info(f"Successfully fetched weather data for {data['city_name']}")
        return data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching weather data: {e}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise e


def get_weather_data_by_city(city_name: str):
    """
    Fetch weather data using city coordinates (requires geocoding).
    For simplicity, using hardcoded coordinates for Hyderabad.
    You can extend this with a geocoding service.
    
    Args:
        city_name: Name of the city
    
    Returns:
        Dictionary containing weather data
    """
    # Hardcoded city coordinates - extend with geocoding service as needed
    city_coords = {
        "Hyderabad": (17.3850, 78.4867),
        "Berlin": (52.52, 13.41),
        "New York": (40.7128, -74.0060),
        "London": (51.5074, -0.1278),
        "Tokyo": (35.6762, 139.6503)
    }
    
    if city_name not in city_coords:
        logger.warning(f"City {city_name} not found in predefined coordinates")
        raise ValueError(f"City {city_name} not supported")
    
    latitude, longitude = city_coords[city_name]
    return get_weather_data(latitude, longitude, city_name)