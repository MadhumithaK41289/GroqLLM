import requests
import os
from groq import Groq

# OpenWeatherMap setup
OWM_API_KEY = "7d7f944e8a781f9b27afd25576bafcbd"  # New valid API key
OWM_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

def get_weather(city):
    params = {
        "q": city,
        "appid": OWM_API_KEY,
        "units": "metric"  # Use Celsius for temperature
    }
    try:
        url = requests.get(OWM_BASE_URL, params=params).url
        print(f"Request URL: {url}")
        response = requests.get(OWM_BASE_URL, params=params)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        if response.status_code != 200:
            return None, f"Error fetching weather data: {response.status_code} - {response.text}"
        
        data = response.json()
        if data["cod"] != 200:
            return None, f"City not found: {data.get('message', '')}"
        
        weather_info = {
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "city": data["name"]
        }
        return weather_info, None
    except requests.exceptions.RequestException as e:
        return None, f"Network error: {str(e)}"

def get_trip_suggestions(weather_info):
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    prompt = f"""
    Based on the weather in {weather_info['city']}: 
    - Temperature: {weather_info['temperature']}°C
    - Humidity: {weather_info['humidity']}%
    - Description: {weather_info['description']}
    
    Suggest 3-5 activities or tips for a day trip. Keep it fun, practical, and weather-appropriate.
    """
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.1-8b-instant",
        temperature=0.7,
        max_tokens=300
    )
    return chat_completion.choices[0].message.content

if __name__ == "__main__":
    city = input("Enter city name: ").strip()
    weather, error = get_weather(city)
    if error:
        print(error)
    else:
        print(f"Weather in {weather['city']}: {weather['description']}, {weather['temperature']}°C, Humidity: {weather['humidity']}%")
        suggestions = get_trip_suggestions(weather)
        print("\nTrip Suggestions:\n" + suggestions)