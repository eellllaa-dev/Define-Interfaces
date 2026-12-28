
import csv
import math
from datetime import datetime

# These are the sensor types and status values allowed by our interface.
VALID_SENSORS = ["voltage", "current", "temperature"]
VALID_STATUSES = ["open", "pending", "closed"]

# Every sensor record must contain these six fields.
REQUIRED_FIELDS = [
    "sample_id",
    "timestamp",
    "sensor",
    "value",
    "threshold",
    "status"
]


def validate_record(record):
    errors = []

    # First, check that none of the required fields is missing or blank.
    for field in REQUIRED_FIELDS:
        if field not in record or not record[field].strip():
            errors.append(f"Missing or empty field: {field}")

    # There is no need to continue if important fields are missing.
    if errors:
        return errors

    # Check whether the sensor type is supported.
    if record["sensor"].strip() not in VALID_SENSORS:
        errors.append("Unsupported sensor category")

    # Check whether the status is one of the allowed values.
    if record["status"].strip() not in VALID_STATUSES:
        errors.append("Invalid status")

    # Check that the sensor measurement is a valid finite number.
    try:
        value = float(record["value"])
        if not math.isfinite(value):
            errors.append("Value must be a finite number")
    except ValueError:
        errors.append("Value must be numeric")

    # Check that the threshold is also a valid finite number.
    try:
        threshold = float(record["threshold"])
        if not math.isfinite(threshold):
            errors.append("Threshold must be a finite number")
    except ValueError:
        errors.append("Threshold must be numeric")

    # Check that the timestamp follows our required UTC format.
    try:
        datetime.strptime(record["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append("Invalid UTC timestamp")

    return errors


# Open the working copy of the sensor data.
try:
    with open("practice_working_copy.csv", "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        # Make sure the CSV contains all the required column headings.
        if reader.fieldnames is None:
            raise ValueError("The CSV file is empty or has no header row.")

        missing_columns = [
            field for field in REQUIRED_FIELDS
            if field not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(f"Missing CSV columns: {missing_columns}")

        accepted = 0
        rejected = 0

        print("SENSOR DATA VALIDATION")
        print("-" * 35)

        # Check each sensor record one at a time.
        for record in reader:
            errors = validate_record(record)

            sample_id = record.get("sample_id") or "Unknown ID"

            if errors:
                rejected += 1
                print(f"{sample_id}: REJECTED")
                for error in errors:
                    print(f"  - {error}")
            else:
                accepted += 1
                print(f"{sample_id}: ACCEPTED")

        # Display the final results.
        print("\nVALIDATION SUMMARY")
        print("-" * 35)
        print(f"Total records checked: {accepted + rejected}")
        print(f"Accepted records: {accepted}")
        print(f"Rejected records: {rejected}")

except FileNotFoundError:
    print("Error: practice-data-working.csv was not found.")

except (OSError, ValueError, csv.Error) as error:
    print(f"Unable to complete validation: {error}")
