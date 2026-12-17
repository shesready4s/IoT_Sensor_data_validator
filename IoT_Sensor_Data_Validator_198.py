# IoT Sensor Data Validator
# Student Name: Aliva Roy
# Student Code: BWU/BTA/25/198
# Module 1: Introduction, Conditional Statements and Loop
# Project No. 5: IoT Sensor Data Validator

import math
import random

# Sensor validation thresholds (in degrees Celsius)
HARDWARE_MIN_TEMP = -50.0
HARDWARE_MAX_TEMP = 150.0
NORMAL_MIN_TEMP = 10.0
NORMAL_MAX_TEMP = 45.0
MAX_SUDDEN_JUMP = 15.0

# Built-in simulated temperature stream covering valid, invalid, and anomalous cases
SAMPLE_STREAM = [
    22.5,
    23.1,
    "ERR",
    24.0,
    43.5,     # Sudden jump (+19.5 C from 24.0 C) -> anomalous
    24.8,
    -999.0,   # Outside hardware limits -> invalid
    52.4,     # Outside normal operating range -> anomalous
    None,     # Missing value -> invalid
    25.3,
    4.2,      # Below normal operating range -> anomalous
    26.0,
]


def parse_temperature(raw_value):
    """Try to convert a raw sensor reading into a valid float, or return None."""
    if raw_value is None or isinstance(raw_value, bool):
        return None

    if isinstance(raw_value, (int, float)):
        temp = float(raw_value)
    elif isinstance(raw_value, str):
        text = raw_value.strip()
        if text == "":
            return None
        try:
            temp = float(text)
        except ValueError:
            return None
    else:
        return None

    if math.isnan(temp) or math.isinf(temp):
        return None

    return temp


def classify_reading(raw_value, last_valid_temp):
    """
    Classify one sensor reading into:
    ('VALID', value, reason), ('INVALID', None, reason), or ('ANOMALOUS', value, reason).
    """
    temp = parse_temperature(raw_value)

    # Reject non-numeric or missing sensor values
    if temp is None:
        return "INVALID", None, "Missing or non-numeric reading"

    # Reject values outside physical sensor hardware limits
    if temp < HARDWARE_MIN_TEMP or temp > HARDWARE_MAX_TEMP:
        return (
            "INVALID",
            None,
            f"Hardware fault: {temp:.1f} C outside [{HARDWARE_MIN_TEMP:.1f}, {HARDWARE_MAX_TEMP:.1f}] C",
        )

    # Reject readings outside normal operating temperature limits
    if temp < NORMAL_MIN_TEMP or temp > NORMAL_MAX_TEMP:
        return (
            "ANOMALOUS",
            temp,
            f"Out of normal range ({NORMAL_MIN_TEMP:.1f} C to {NORMAL_MAX_TEMP:.1f} C)",
        )

    # Reject sudden unrealistic spikes compared to the last valid reading
    if last_valid_temp is not None:
        jump = abs(temp - last_valid_temp)
        if jump > MAX_SUDDEN_JUMP:
            return (
                "ANOMALOUS",
                temp,
                f"Sudden spike of {jump:.1f} C from last valid {last_valid_temp:.1f} C",
            )

    return "VALID", temp, "Within normal range"


def validate_stream(stream):
    """Filter a list of raw sensor readings using loops and conditionals."""
    filtered_stream = []
    invalid_readings = []
    anomalous_readings = []
    last_valid_temp = None

    print("\n--- STREAM VALIDATION LOG ---")
    for index, raw_value in enumerate(stream, start=1):
        status, parsed_temp, reason = classify_reading(raw_value, last_valid_temp)

        if status == "INVALID":
            invalid_readings.append(raw_value)
            print(f"[{index:02d}] Raw: {str(raw_value):<8} -> REJECTED (Invalid)     | {reason}")
            continue

        if status == "ANOMALOUS":
            anomalous_readings.append(parsed_temp)
            print(f"[{index:02d}] Raw: {str(raw_value):<8} -> REJECTED (Anomalous) | {reason}")
            continue

        # Reading passed all validation checks
        filtered_stream.append(parsed_temp)
        last_valid_temp = parsed_temp
        print(f"[{index:02d}] Raw: {str(raw_value):<8} -> ACCEPTED (Valid)      | {parsed_temp:.1f} C")

    print_summary(len(stream), filtered_stream, invalid_readings, anomalous_readings)
    return filtered_stream


def print_summary(total_count, filtered_stream, invalid_readings, anomalous_readings):
    """Print summary counts and basic statistics for the filtered valid readings."""
    print("\n--- VALIDATION SUMMARY ---")
    print("Total Readings     :", total_count)
    print("Valid Accepted     :", len(filtered_stream))
    print("Invalid Rejected   :", len(invalid_readings))
    print("Anomalous Rejected :", len(anomalous_readings))
    print("Filtered Stream    :", [round(val, 2) for val in filtered_stream])

    if len(filtered_stream) > 0:
        min_temp = min(filtered_stream)
        max_temp = max(filtered_stream)
        avg_temp = sum(filtered_stream) / len(filtered_stream)
        print(f"Valid Min Temp     : {min_temp:.2f} C")
        print(f"Valid Max Temp     : {max_temp:.2f} C")
        print(f"Valid Avg Temp     : {avg_temp:.2f} C")
    else:
        print("No valid readings available for statistics.")


def generate_random_stream(count):
    """Generate a simulated sensor stream containing normal readings and occasional faults."""
    stream = []
    current_temp = 24.0

    for _ in range(count):
        roll = random.randint(1, 10)
        if roll == 1:
            stream.append(random.choice(["ERR", "", None]))
        elif roll == 2:
            stream.append(random.choice([-999.0, 220.0]))
        elif roll == 3:
            stream.append(round(random.choice([3.5, 54.0, current_temp + 20.0]), 1))
        else:
            step = random.uniform(-2.5, 2.5)
            candidate = round(current_temp + step, 1)
            if NORMAL_MIN_TEMP <= candidate <= NORMAL_MAX_TEMP:
                current_temp = candidate
            stream.append(current_temp)

    return stream


def run_random_simulation():
    """Prompt the user for stream size and validate a randomly simulated stream."""
    try:
        count = int(input("Enter number of readings to simulate (1-50): ").strip())
    except ValueError:
        print("Please enter a valid whole number.")
        return

    if count < 1 or count > 50:
        print("Please choose a count between 1 and 50.")
        return

    stream = generate_random_stream(count)
    print("\nGenerated Stream:", stream)
    validate_stream(stream)


def run_manual_mode():
    """Accept live temperature readings from the user until they type 'done'."""
    filtered_stream = []
    invalid_readings = []
    anomalous_readings = []
    total_count = 0
    last_valid_temp = None

    print("\nEnter temperature readings in Celsius one by one.")
    print("Type 'done' to finish and view the summary.")

    while True:
        user_input = input("Reading: ").strip()
        if user_input.lower() == "done":
            break

        total_count += 1
        status, parsed_temp, reason = classify_reading(user_input, last_valid_temp)

        if status == "INVALID":
            invalid_readings.append(user_input)
            print(f" -> REJECTED (Invalid): {reason}")
        elif status == "ANOMALOUS":
            anomalous_readings.append(parsed_temp)
            print(f" -> REJECTED (Anomalous): {reason}")
        else:
            filtered_stream.append(parsed_temp)
            last_valid_temp = parsed_temp
            print(f" -> ACCEPTED: {parsed_temp:.1f} C")

    print_summary(total_count, filtered_stream, invalid_readings, anomalous_readings)


def show_rules():
    """Display the sensor validation rules and thresholds."""
    print("\n--- SENSOR VALIDATION RULES ---")
    print(f"1. Numeric Check        : Rejects missing, blank, or non-numeric readings")
    print(f"2. Hardware Limits      : {HARDWARE_MIN_TEMP:.1f} C to {HARDWARE_MAX_TEMP:.1f} C (outside = Invalid)")
    print(f"3. Normal Operating Band: {NORMAL_MIN_TEMP:.1f} C to {NORMAL_MAX_TEMP:.1f} C (outside = Anomalous)")
    print(f"4. Sudden Spike Limit   : Max {MAX_SUDDEN_JUMP:.1f} C change from previous valid reading")


def main():
    while True:
        print("\n===== IoT SENSOR DATA VALIDATOR =====")
        print("1. Validate Sample Simulated Stream")
        print("2. Generate & Validate Random Stream")
        print("3. Enter Custom Readings Manually")
        print("4. View Validation Rules & Thresholds")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            validate_stream(SAMPLE_STREAM)
        elif choice == "2":
            run_random_simulation()
        elif choice == "3":
            run_manual_mode()
        elif choice == "4":
            show_rules()
        elif choice == "5":
            print("Thank you for using the IoT Sensor Data Validator.")
            break
        else:
            print("Invalid choice. Please select from 1 to 5.")


if __name__ == "__main__":
    main()
