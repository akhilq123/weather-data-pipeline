import pytest
from src.transform.weather_transformation import transform_weather


def test_transform_weather():
    source_data = {
    "daily": {
        "time": ["2026-11-25"],
        "temperature_2m_max": [15],
        "temperature_2m_min": [8],
        "precipitation_sum": [0],
        "wind_speed_10m_max": [20]
        }
    }
    expected = {
        "location": "Toronto",
        "date": "2026-11-25",
        "temperature_max": 15,
        "temperature_min": 8,
        "precipitation": 0,
        "wind_speed_max": 20
    }

    result=transform_weather("Toronto",source_data)
    assert result==expected

def test_transform_weather_none_data():
    assert transform_weather("Kochi",None) is None

def test_transform_weather_missing_field():
    source_data = {
        "daily": {
            "time": ["2026-11-25"],
            "temperature_2m_min": [],
            "temperature_2m_max": [],
            "precipitation_sum": [0],
            "wind_speed_10m_max": [20]
        }
    }

    with pytest.raises(IndexError):
        transform_weather("Toronto", source_data)