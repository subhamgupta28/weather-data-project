from weather_api import get_weather_data, get_weather_data_by_city
import psycopg2
from datetime import datetime
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def connect_to_db(host="postgres", port=5432, database="weather_data", user="root", password="root"):
    """
    Establish a connection to the PostgreSQL database.
    
    Args:
        host: Database host
        port: Database port
        database: Database name
        user: Database user
        password: Database password
    
    Returns:
        Database connection object
    """
    print("Connecting to the database...")
    try:
        connection = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password
        )
        print("✓ Connection successful!")
        return connection
    except Exception as e:
        logger.error(f"Error connecting to the database: {e}")
        raise e


def create_schema_and_tables(connection):
    """
    Create the dev schema and open_weather_data table.
    
    Args:
        connection: Database connection object
    """
    try:
        cursor = connection.cursor()
        
        # Create schema
        cursor.execute("CREATE SCHEMA IF NOT EXISTS dev;")
        
        # Create raw weather data table
        create_table_query = """
            CREATE TABLE IF NOT EXISTS dev.open_weather_data (
                id SERIAL PRIMARY KEY,
                city_name TEXT NOT NULL,
                location_latitude FLOAT,
                location_longitude FLOAT,
                temperature_2m FLOAT,
                wind_speed_10m FLOAT,
                relative_humidity_2m FLOAT,
                weather_code INT,
                observation_time TIMESTAMP,
                fetch_timestamp TIMESTAMP,
                inserted_at TIMESTAMP DEFAULT NOW(),
                raw_data JSONB
            );
        """
        cursor.execute(create_table_query)
        
        # Create hourly weather data table
        create_hourly_table_query = """
            CREATE TABLE IF NOT EXISTS dev.raw_weather_hourly (
                id SERIAL PRIMARY KEY,
                city_name TEXT NOT NULL,
                location_latitude FLOAT,
                location_longitude FLOAT,
                temperature_2m FLOAT,
                wind_speed_10m FLOAT,
                relative_humidity_2m FLOAT,
                weather_code INT,
                observation_time TIMESTAMP,
                fetch_timestamp TIMESTAMP,
                inserted_at TIMESTAMP DEFAULT NOW(),
                raw_data JSONB
            );
        """
        cursor.execute(create_hourly_table_query)
        
        # Create index for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_open_weather_data_city_time 
            ON dev.open_weather_data (city_name, observation_time DESC);
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_raw_weather_hourly_city_time 
            ON dev.raw_weather_hourly (city_name, observation_time DESC);
        """)
        
        connection.commit()
        print("✓ Schema and tables created successfully!")
        
    except Exception as e:
        logger.error(f"Error creating schema/tables: {e}")
        raise e
    finally:
        cursor.close()


def insert_current_weather(connection, data, city):
    """
    Insert current weather data into the database.
    
    Args:
        connection: Database connection object
        data: Weather data from API
    """
    try:
        cursor = connection.cursor()
        
        current = data.get('current', {})
        
        insert_query = """
            INSERT INTO dev.open_weather_data 
            (city_name, location_latitude, location_longitude, temperature_2m, 
             wind_speed_10m, relative_humidity_2m, weather_code, observation_time, 
             fetch_timestamp, raw_data)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (
            city,
            data['location_latitude'],
            data['location_longitude'],
            current.get('temperature_2m'),
            current.get('wind_speed_10m'),
            current.get('relative_humidity_2m'),
            current.get('weather_code'),
            current.get('time'),
            data['fetch_timestamp'],
            json.dumps(current)
        ))
        
        connection.commit()
        logger.info(f"✓ Current weather record inserted for {city}")
        
    except Exception as e:
        logger.error(f"Error inserting current weather data: {e}")
        connection.rollback()
        raise e
    finally:
        cursor.close()


def insert_hourly_weather(connection, data, city):
    """
    Insert hourly weather data into the database.
    
    Args:
        connection: Database connection object
        data: Weather data from API
    """
    try:
        cursor = connection.cursor()
        
        hourly = data.get('hourly', {})
        times = hourly.get('time', [])
        temperatures = hourly.get('temperature_2m', [])
        wind_speeds = hourly.get('wind_speed_10m', [])
        humidity = hourly.get('relative_humidity_2m', [])
        weather_codes = hourly.get('weather_code', [])
        
        insert_query = """
            INSERT INTO dev.raw_weather_hourly 
            (city_name, location_latitude, location_longitude, temperature_2m, 
             wind_speed_10m, relative_humidity_2m, weather_code, observation_time, 
             fetch_timestamp, raw_data)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for i, time in enumerate(times):
            cursor.execute(insert_query, (
                city,
                data['location_latitude'],
                data['location_longitude'],
                temperatures[i] if i < len(temperatures) else None,
                wind_speeds[i] if i < len(wind_speeds) else None,
                humidity[i] if i < len(humidity) else None,
                weather_codes[i] if i < len(weather_codes) else None,
                time,
                data['fetch_timestamp'],
                json.dumps({
                    'temperature_2m': temperatures[i] if i < len(temperatures) else None,
                    'wind_speed_10m': wind_speeds[i] if i < len(wind_speeds) else None,
                    'relative_humidity_2m': humidity[i] if i < len(humidity) else None,
                    'weather_code': weather_codes[i] if i < len(weather_codes) else None,
                })
            ))
        
        connection.commit()
        logger.info(f"✓ {len(times)} hourly weather records inserted for {city}")
        
    except Exception as e:
        logger.error(f"Error inserting hourly weather data: {e}")
        connection.rollback()
        raise e
    finally:
        cursor.close()


def main(db_config=None):
    cities = ["Hyderabad", "Berlin", "London"]

    if db_config is None:
        db_config = {
            "host": "postgres",
            "port": 5432,
            "database": "weather_data",
            "user": "root",
            "password": "root"
        }
    
    connection = None
    try:
        # Connect to database
        connection = connect_to_db(**db_config)
        
        # Create schema and tables
        create_schema_and_tables(connection)
        
        # Fetch and insert data for each city
        for city in cities:
            try:
                logger.info(f"\n--- Processing {city} ---")
                data = get_weather_data_by_city(city)
                
                # Insert current weather
                insert_current_weather(connection, data, city)
                
                # Insert hourly weather
                insert_hourly_weather(connection, data, city)
                
                logger.info(f"✓ Successfully processed {city}\n")
                
            except Exception as e:
                logger.error(f"Error processing city {city}: {e}")
                continue
        
        logger.info("✓ ETL pipeline completed successfully!")
        
    except Exception as e:
        logger.error(f"Fatal error in ETL pipeline: {e}")
        raise e
    finally:
        if connection:
            connection.close()
            print("✓ Database connection closed.")


if __name__ == "__main__":
    # Example usage with multiple cities
    
    main()