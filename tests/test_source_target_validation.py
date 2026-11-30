
import pytest

from src.validation.source_target_validation import (
    validate_record_count,
    find_missing_records,
    find_extra_records,
    compare_record_values
)


@pytest.fixture
def source_records():
    return [
        {
            "location": "Toronto",
            "date": "2026-11-30",
            "temperature_max": 15,
            "temperature_min": 8,
            "precipitation": 0,
            "wind_speed_max": 20
        },
        {
            "location": "Kochi",
            "date": "2026-11-30",
            "temperature_max": 30,
            "temperature_min": 25,
            "precipitation": 5,
            "wind_speed_max": 15
        }
    ]


@pytest.fixture
def target_records():
    return [
        {
            "location": "Toronto",
            "date": "2026-11-30",
            "temperature_max": 15,
            "temperature_min": 8,
            "precipitation": 0,
            "wind_speed_max": 20
        },
        {
            "location": "Kochi",
            "date": "2026-11-30",
            "temperature_max": 30,
            "temperature_min": 25,
            "precipitation": 5,
            "wind_speed_max": 15
        }
    ]
def test_validate_record_count(source_records, target_records):
    assert validate_record_count(source_records, target_records) is True



def test_find_missing_records(source_records, target_records):
    target_records.pop()

    missing = find_missing_records(source_records, target_records)

    assert len(missing) == 1
    assert missing[0]["location"] == "Kochi"

def test_find_extra_records(source_records, target_records):
    source_records.pop()

    extra = find_extra_records(source_records, target_records)

    assert len(extra) == 1
    assert extra[0]["location"] == "Kochi"

def test_compare_record_values(source_records, target_records):
    target_records[0]["temperature_max"] = 20

    mismatches = compare_record_values(source_records, target_records)

    assert len(mismatches) == 1
    assert mismatches[0]["field"] == "temperature_max"
    assert mismatches[0]["source_value"] == 15
    assert mismatches[0]["target_value"] == 20

def test_find_extra_records(source_records, target_records):
    target_records.append({
        "location": "Mumbai",
        "date": "2026-11-30",
        "temperature_max": 32,
        "temperature_min": 26,
        "precipitation": 2,
        "wind_speed_max": 18
    })

    extra = find_extra_records(source_records, target_records)

    assert len(extra) == 1
    assert extra[0]["location"] == "Mumbai"

def test_compare_record_values(source_records, target_records):
    target_records[0]["temperature_max"] = 20

    mismatches = compare_record_values(source_records, target_records)

    assert len(mismatches) == 1
    assert mismatches[0]["field"] == "temperature_max"
    assert mismatches[0]["source_value"] == 15
    assert mismatches[0]["target_value"] == 20

def test_validate_record_count_mismatch(source_records, target_records):
    target_records.pop()

    assert validate_record_count(source_records, target_records) is False