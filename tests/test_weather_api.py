import pytest
from unittest.mock import patch,mock_open
from requests.exceptions import Timeout,HTTPError,JSONDecodeError
import src.extract.weather_api as weather_api 
from src.extract.weather_api import api_call

@patch("src.extract.weather_api.requests.get")
def test_api_call_timeout(mock_get):
    mock_get.side_effect =Timeout
    result= api_call (43.6532, -79.3832, "America/Toronto")

    mock_get.assert_called_once_with(
    "https://api.open-meteo.com/v1/forecast?latitude=43.6532&longitude=-79.3832&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max&timezone=America/Toronto&forecast_days=1",
    timeout=30
)
    assert result is None

@patch("src.extract.weather_api.requests.get")
def test_api_call_http_error(mock_get):
    mock_get.side_effect=HTTPError
    result= api_call(43.6532, -79.3832, "America/Toronto")

    assert result is None

@patch("src.extract.weather_api.requests.get")
def test_api_call_http_500(mock_get):
    response=mock_get.return_value
    response.raise_for_status.side_effect= HTTPError

    result= api_call(43.6532, -79.3832, "America/Toronto")
    mock_get.assert_called_once()
    
    assert result is None

@patch("src.extract.weather_api.requests.get")
def test_api_call_invalid_json(mock_get):
    response=mock_get.return_value
    response.json.side_effect = JSONDecodeError(
    "Invalid JSON",
    "invalid json",
    0
    )
    result= api_call(43.6532, -79.3832, "America/Toronto")
    mock_get.assert_called_once()
        
    assert result is None

@patch("src.extract.weather_api.requests.get")
def test_api_call_success(mock_get):
    expected_data = {
        "daily": {
            "time": ["2026-11-25"],
            "temperature_2m_max": [15],
            "temperature_2m_min": [8],
            "precipitation_sum": [0],
            "wind_speed_10m_max": [20]
        }
    }
    response = mock_get.return_value
    response.json.return_value = expected_data

    result = api_call(43.6532, -79.3832, "America/Toronto")

    mock_get.assert_called_once()
    response.raise_for_status.assert_called_once()
    assert result == expected_data

@patch("src.extract.weather_api.requests.get")
def test_api_call_empty_response(mock_get):
    response = mock_get.return_value
    response.json.return_value = {}

    result = api_call(43.6532, -79.3832, "America/Toronto")

    mock_get.assert_called_once()
    response.raise_for_status.assert_called_once()
    assert result == {}

@patch("src.extract.weather_api.api_call")
def test_file_write(mock_api):
    mock_api.return_value={
        "daily": {
            "time": ["2026-11-25"],
            "temperature_2m_max": [15],
            "temperature_2m_min": [8],
            "precipitation_sum": [0],
            "wind_speed_10m_max": [20]
        }
    }
    
    test_file = mock_open(read_data="[]")
    with patch("builtins.open",test_file):
        weather_api.run_pipeline()
    
    assert mock_api.call_count == 4
    test_file.assert_any_call("data/processed/weather.json", "w")    

