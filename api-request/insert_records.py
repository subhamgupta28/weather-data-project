from api_request import get_weather_data
import psycopg2

def connect_to_db():
    print("Connecting to the database...")
    try:
        connection = psycopg2.connect(
            host="192.168.1.54",
            port=5432,
            database="weather_data",
            user="root",
            password="root"  # Replace with your actual password
        )
        print("Connection successful!")
        return connection
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        raise e
        return None

def create_table(connection):
    try:
        cursor = connection.cursor()
        query = """
            CREATE SCHEMA IF NOT EXISTS dev;
            CREATE TABLE IF NOT EXISTS dev.raw_weather_data (
                id SERIAL PRIMARY KEY,
                city TEXT,
                temperature FLOAT,
                weather_descriptions TEXT,
                wind_speed FLOAT,
                time TIMESTAMP,
                inserted_at TIMESTAMP DEFAULT NOW(),
                ufc_offset TEXT
            );
        """
        cursor.execute(query)
        connection.commit()
        print("Table created successfully!")
    except Exception as e:
        print(f"Error inserting data: {e}")
        raise e
    finally:
        cursor.close()




def insert_records(conn, data):
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO dev.raw_weather_data (city, temperature, weather_descriptions, wind_speed, time, inserted_at, ufc_offset)
            VALUES (%s, %s, %s, %s, %s, NOW(), %s);
        """
        cursor.execute(query, (
            data['location']['name'],
            data['current']['temperature'],
            ', '.join(data['current']['weather_descriptions']),
            data['current']['wind_speed'],
            data['location']['localtime'],
            data['location']['utc_offset']
        ))
        conn.commit()
        print("Record inserted successfully!")
    except Exception as e:
        print(f"Error inserting data: {e}")
        raise e
    finally:
        cursor.close()
    

def main():
    try:
        conn = connect_to_db()
        create_table(conn)
        data = get_weather_data("Hyderabad")
        print(data)
        print(type(data))
        insert_records(conn, data)
    except Exception as e:
        print(f"An error occurred: {e}")
        raise e
    finally:        
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    main()