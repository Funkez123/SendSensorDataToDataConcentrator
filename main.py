import socket
import time
import random


# UDP target
UDP_IP = "192.168.2.100"
UDP_PORT = 217

PROTOCOL_VERSION = "V1"

# Create UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


# Example identifiers for sensors
SENSORS = [
{"id": "PSU001", "type": "T", "name": "Temperature", "min": 20, "max": 60, "interval": 10, "priority" : 2}, # °C every 10s
{"id": "PSU001", "type": "W", "name": "Wattage", "min": 200, "max": 1000, "interval": 1,"priority" : 5}, # Watts 
{"id": "PSU001", "type": "V", "name": "Voltage", "min": 11.7, "max": 12.4, "interval": 1,"priority" : 5}, # Volts 

{"id": "PSU002", "type": "T", "name": "Temperature", "min": 30, "max": 40, "interval": 8,"priority" : 2}, # °C
{"id": "PSU002", "type": "W", "name": "Wattage", "min": 50, "max": 200, "interval": 5,"priority" : 5}, # Watts
{"id": "PSU002", "type": "V", "name": "Voltage", "min": 23.5, "max": 24.5, "interval": 5,"priority" : 5}, # Volts 

{"id": "PSU003", "type": "T", "name": "Temperature", "min": 30, "max": 40, "interval": 8,"priority" : 7}, # °C 
{"id": "PSU003", "type": "W", "name": "Wattage", "min": 0, "max": 30, "interval": 5,"priority" : 6}, # Watts 
{"id": "PSU003", "type": "V", "name": "Voltage", "min": 3.0, "max": 3.6, "interval": 5,"priority" : 6}, # Volts 

{"id": "COIL001", "type": "M", "name": "MagneticField", "min": 0, "max": 14, "interval": 1,"priority" :0}, # T(esla)
{"id": "COIL001", "type": "T", "name": "Temperature", "min": 20, "max": 100, "interval": 2,"priority" :0}, # °C 

{"id": "FAN001", "type": "O", "name": "RPM", "min": 1000, "max": 2000, "interval": 10,"priority" :5}, # RPM every 10s
{"id": "FAN002", "type": "O", "name": "RPM", "min": 500, "max": 1800, "interval": 5,"priority" :7}, # RPM

{"id": "SYSTEM001", "type": "P", "name": "Load", "min": 0, "max": 100, "interval": 5,"priority" :4} # System CPU Load (%)
]

# 0 being highest priority, 7 lowest priority

# Track last send time for each sensor uniquely by id+type
last_sent = {f"{sensor['id']}:{sensor['type']}": 0 for sensor in SENSORS}

while True:
    current_time = time.time()

    for sensor in SENSORS:
        sensor_key = f"{sensor['id']}:{sensor['type']}"
        
        # Check if it's time to send this sensor's data
        if current_time - last_sent[sensor_key] >= sensor["interval"]:
            # Generate random value within range
            value = random.uniform(sensor["min"], sensor["max"])

            # Round values nicely
            if sensor["type"] in ["T", "W"]:
                value = round(value, 1)
            else:
                value = round(value, 2)

            # Create payload string
            message = f"{PROTOCOL_VERSION}:{sensor['id']}:{sensor['type']}:{value}"

            # Send UDP packet
            sock.sendto(message.encode(), (UDP_IP, UDP_PORT + sensor["priority"]))

            print(f"Sent: {message}")
            last_sent[sensor_key] = current_time

    time.sleep(0.1)  # Small delay to prevent busy loop
    
# The reason it is sent like PROTOCOL_VERSION:ID:TYPE:VALUE is to allow easy parsing on the receiving end.
# For example, V1;PSU001:T:45.3 means the temperature reading from power supply unit 001 is 45.3°C.