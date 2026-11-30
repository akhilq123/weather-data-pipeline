
import requests
import json
import logging

from datetime import datetime, timedelta

from src.transform.weather_transformation import transform_weather
from src.transform.weather_validation import validate_weather

from src.validation.source_target_validation import (
    validate_record_count,
    find_missing_records,
    find_extra_records,
    compare_record_values
)


logging.basicConfig(
    filename="logs/weather-pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

CONFIG_FILE = BASE_DIR / "config" / "locations.json"

with open(CONFIG_FILE, "r") as file:
    locations = json.load(file)

import os
from dotenv import load_dotenv

load_dotenv()

API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


def api_call(latitude, longitude, timezone):
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={latitude}&longitude={longitude}"
            f"&daily=temperature_2m_max,temperature_2m_min,"
            f"precipitation_sum,wind_speed_10m_max"
            f"&timezone={timezone}&forecast_days=1"
        )

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        print("success")
        return response.json()

    except requests.exceptions.RequestException as e:
        logging.error("API request failed: %s", e)
        return None


def run_pipeline():

    weather_records = []
    raw_weather_records = []
    valid_records = []
    invalid_records = []

    existing_valid_records = []
    existing_invalid_records = []
    existing_raw_records = []

    cutoff_date = (
        datetime.now().date() - timedelta(days=29)
    ).isoformat()

    # Read existing data

    try:
        with open("data/processed/weather.json", "r") as file:
            existing_valid_records = json.load(file)
    except FileNotFoundError:
        pass

    try:
        with open("data/processed/invalid_weather.json", "r") as file:
            existing_invalid_records = json.load(file)
    except FileNotFoundError:
        pass

    try:
        with open("data/raw/weather.json", "r") as file:
            existing_raw_records = json.load(file)
    except FileNotFoundError:
        pass

    # Extraction

    logging.info("Weather extraction starting")

    for location in locations:

        latitude = locations[location]["latitude"]
        longitude = locations[location]["longitude"]
        timezone = locations[location]["timezone"]

        data = api_call(latitude, longitude, timezone)

        if data is not None:

            raw_weather_records.append({
                "location": location,
                "date": data["daily"]["time"][0],
                "response": data
            })

            weather_record = transform_weather(location, data)

            if weather_record is not None:
                weather_records.append(weather_record)

    logging.info("Weather extraction completed")

    # Individual record validation

    for weather_record in weather_records:

        if validate_weather(weather_record):
            valid_records.append(weather_record)
        else:
            invalid_records.append(weather_record)

    # Merge existing and new valid records

    all_valid_records = existing_valid_records + valid_records

    unique_records = {}

    for record in all_valid_records:

        key = (record["location"], record["date"])
        unique_records[key] = record

    final_valid_records = list(unique_records.values())

    # Rolling 30-day retention

    final_valid_records = [
        record for record in final_valid_records
        if record["date"] >= cutoff_date
    ]

    all_invalid_records = existing_invalid_records + invalid_records

    all_invalid_records = [
        record for record in all_invalid_records
        if record["date"] >= cutoff_date
    ]

    # Raw data is intentionally non-idempotent

    all_raw_records = existing_raw_records + raw_weather_records

    all_raw_records = [
        record for record in all_raw_records
        if record["date"] >= cutoff_date
    ]

    # Write processed and raw data

    with open("data/processed/weather.json", "w") as file:
        json.dump(final_valid_records, file, indent=4)

    with open("data/raw/weather.json", "w") as file:
        json.dump(all_raw_records, file, indent=4)

    with open("data/processed/invalid_weather.json", "w") as file:
        json.dump(all_invalid_records, file, indent=4)

    # Source-to-target validation

    current_source_records = [
        record for record in valid_records
        if record["date"] >= cutoff_date
    ]

    current_source_keys = {
        (record["location"], record["date"])
        for record in current_source_records
    }

    current_target_records = [
        record for record in final_valid_records
        if (record["location"], record["date"]) in current_source_keys
    ]

    count_result = validate_record_count(
        current_source_records,
        current_target_records
    )

    missing_records = find_missing_records(
        current_source_records,
        current_target_records
    )

    extra_records = find_extra_records(
        current_source_records,
        current_target_records
    )

    value_mismatches = compare_record_values(
        current_source_records,
        current_target_records
    )

    logging.info("Source-to-target count validation: %s", count_result)
    logging.info("Missing records: %s", missing_records)
    logging.info("Extra records: %s", extra_records)
    logging.info("Value mismatches: %s", value_mismatches)

    logging.info("Valid records = %s", len(valid_records))
    logging.info("Invalid records = %s", len(invalid_records))
    logging.info("Raw records stored = %s", len(all_raw_records))


if __name__ == "__main__":
    run_pipeline()
