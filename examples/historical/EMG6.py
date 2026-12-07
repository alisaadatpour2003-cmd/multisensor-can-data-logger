import can
import struct
import csv
import time

# Define the sensors for each CAN ID and their corresponding 2-byte indices
CAN_SENSOR_MAPPING = {
    '00A': {
        "sensor_A1": (0, 2),
        "sensor_A2": (2, 4),
        "sensor_A3": (4, 6),
        "sensor_A4": (6, 8)
    },
    '00B': {
        "sensor_B1": (0, 2),
        "sensor_B2": (2, 4),
        "sensor_B3": (4, 6),
        "sensor_B4": (6, 8)
    },
    '00C': {
        "sensor_C1": (0, 2),
        "sensor_C2": (2, 4),
        "sensor_C3": (4, 6),
        "sensor_C4": (6, 8)
    }
}

# Initialize CAN interface (replace 'vcan0' with your CAN interface)
can_interface = 'can0'

try:
    # Initialize the CAN bus
    bus = can.Bus(channel=can_interface, bustype='socketcan')
    print("CAN bus initialized successfully!")
except AttributeError as e:
    print("AttributeError: {}".format(e))
except Exception as e:
    print("An error occurred: {}".format(e))
    exit(1)  # Exit if the bus initialization fails

# CSV file to save the data
output_file = 'can_data.csv'

# Function to extract sensor data from CAN message and filter out zeros
def extract_sensor_data(can_id, data):
    sensor_data = {}
    if can_id in CAN_SENSOR_MAPPING:
        for sensor, (start, end) in CAN_SENSOR_MAPPING[can_id].items():
            # Extract 2 bytes and convert them to an integer
            sensor_value = struct.unpack(">H", data[start:end])[0]
            
            # Only add non-zero values
            if sensor_value != 0:
                sensor_data[sensor] = sensor_value
                
    return sensor_data

# Write headers to the CSV file
with open(output_file, mode='w', newline='') as file:
    # Collecting all sensor names from all CAN IDs
    all_sensors = []
    for sensors in CAN_SENSOR_MAPPING.values():
        all_sensors.extend(sensors.keys())
    fieldnames = ['timestamp', 'can_id'] + all_sensors
    
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    # Initialize an empty list to collect rows
    rows = []

    # Listening to CAN bus
    print("Listening on CAN bus...")
    try:
        while True:
            # Wait for a message
            message = bus.recv()
            can_id = format(message.arbitration_id, '03X')  # Format CAN ID to match '00A', '00B', '00C'

            # Extract sensor data if CAN ID is in our mapping
            if can_id in CAN_SENSOR_MAPPING:
                sensor_data = extract_sensor_data(can_id, message.data)
                
                # Check if there is any valid (non-zero) sensor data
                if sensor_data:
                    # Prepare the row data with timestamp and CAN ID
                    row_data = {'timestamp': time.time(), 'can_id': can_id}
                    row_data.update(sensor_data)

                    # Append the valid row data to the list
                    rows.append(row_data)

    except KeyboardInterrupt:
        print("\nStopped by user")
    except can.CanError as e:
        print("CAN Error: {}".format(e))

    # Remove columns with all null values
    if rows:
        valid_columns = [col for col in fieldnames if any(row.get(col) for row in rows)]
        valid_rows = [{k: v for k, v in row.items() if k in valid_columns} for row in rows]

        # Write the filtered rows to the CSV
        with open(output_file, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=valid_columns)
            writer.writeheader()
            writer.writerows(valid_rows)

