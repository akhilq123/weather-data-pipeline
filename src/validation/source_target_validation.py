import logging

def validate_record_count(source_records, target_records):
    if len(source_records)==len(target_records):
        logging.info("Source-to-target count validation passed")
        return True
    else:
        logging.error(
        "Source-to-target count mismatch: source=%s, target=%s",len(source_records),len(target_records))
        return False

def find_missing_records(source_records,target_records):
    target_keys={
        (record["location"],record["date"])
        for record in target_records
    }
    missing_records=[
        record for record in source_records
        if (record["location"],record["date"]) not in target_keys
    ]
    return missing_records

def find_extra_records(source_records, target_records):
    source_keys={
        (record["location"],record["date"])
        for record in source_records
    }

    extra_records=[
        record for record in target_records
        if (record["location"],record["date"]) not in source_keys
    ]

    return extra_records

def compare_record_values(source_records, target_records):
    source_lookup={
            (record["location"],record["date"]):record
        for record in source_records
    }
    mismatches=[]
    for target_record in target_records:
        key=(target_record["location"],target_record["date"])

        if key in source_lookup:
            source_record=source_lookup[key]
            for field in [
                "temperature_max",
                "temperature_min",
                "precipitation",
                "wind_speed_max"
            ]:
                if source_record[field]!=target_record[field]:
                    mismatches.append({
                        "location":key[0],
                        "date":key[1],
                        "field":field,
                        "field": field,
                        "source_value": source_record[field],
                        "target_value": target_record[field]
                    }
                    )
    return mismatches