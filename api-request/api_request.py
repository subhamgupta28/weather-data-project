import requests


api_key = "2da3e86015276fa3d9438fd4b47732be"  # Replace with your actual API key   
def get_weather_data(city_name):
    url = f"https://api.weatherstack.com/current?access_key={api_key}&query={city_name}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: {response.status_code}")
        return None

if __name__ == "__main__":
    city = "Hyderabad"
    weather_data = get_weather_data(city)
    if weather_data:
        print(weather_data)