def transform_weather(location, data):
    if data is not None:
        weather_record={}

        weather_record["location"]=location
        weather_record["date"] = data['daily']['time'][0]
        weather_record["temperature_max"] = data['daily']['temperature_2m_max'][0]
        weather_record["temperature_min"] = data['daily']['temperature_2m_min'][0]
        weather_record["precipitation"] = data['daily']['precipitation_sum'][0]
        weather_record["wind_speed_max"] = data['daily']['wind_speed_10m_max'][0]
        return weather_record