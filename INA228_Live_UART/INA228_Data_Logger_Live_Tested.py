import csv
from datetime import datetime
from pathlib import Path

import serial
import time
import numpy as np
import matplotlib.pyplot as plt

############################################
#This program allows INA228 data to be
#transmitted via UART from the NUCLEOF466RE
#to a laptop.

##VERY IMPORTANT
#Must use a version of python that supports
#the serial library. Python 3.10 is recommended.

#The user will specify the sampling rate and
#the time duration to measure the data. As
#soon as they enter the time, data collection
#begins.

#Sampling rate should be less than 10Hz for
#better performance.

#Author: Curtis Viherjoki, Power Architecture Lead
#December 17, 2025

#Testing assistance from Emily Chan
############################################

############################################
# 1. Serial Configuration
############################################

SERIAL_PORT = "COM5"      # <-- change if needed
BAUD_RATE   = 115200
TIMEOUT_S   = 2

ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT_S)
time.sleep(2)  # allow Nucleo reset

############################################
# 2. User Input
############################################

sampling_rate = int(input("Enter sampling rate (Hz): "))
total_time    = int(input("Enter total time (seconds): "))

command = f"START,{sampling_rate},{total_time}\n"
print("Sending:", command.strip())

ser.write(command.encode("ascii"))

############################################
# 3. Wait for MCU Acknowledgment
############################################

response = ser.readline().decode("ascii", errors="ignore").strip()
print("MCU response:", response)

if response != "OK":
    print("MCU did not acknowledge command.")
    ser.close()
    exit(1)

############################################
# 4. Receive Samples
############################################

voltages = []
currents = []
powers   = []

print("Receiving samples...")



from threading import Event, Thread

stop_logging = Event()

def wait_for_stop():
    try:
        input("Press Enter to stop logging and save the samples received so far.\n")
    except EOFError:
        return
    stop_logging.set()

Thread(target=wait_for_stop, daemon=True).start()

try:
    while not stop_logging.is_set():
        line = ser.readline().decode("ascii", errors="ignore").strip()

        if stop_logging.is_set():
            print("Logging stopped.")
            break

        if not line:
            continue

        if line == "DONE":
            print("Sampling complete.")
            break

        try:
            v, i, p = map(float, line.split(","))
        except ValueError:
            continue

        voltages.append(v)
        currents.append(i)
        powers.append(p)
finally:
    ser.close()

############################################
# 5. Convert to NumPy
############################################

voltages = np.array(voltages)
currents = np.array(currents)
powers   = np.array(powers)

num_samples = len(voltages)

if num_samples == 0:
    print("No data received.")
    exit(1)

# Use the same elapsed-time values as the plot.
time_vector = np.arange(num_samples) / sampling_rate
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
csv_path = Path.cwd() / f"ina228_data_{timestamp}.csv"

with csv_path.open("x", newline="", encoding="utf-8") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["Time (s)", "Voltage (V)", "Current (A)", "Power (W)"])
    writer.writerows(zip(time_vector, voltages, currents, powers))

print(f"Saved {num_samples} samples to {csv_path}")

##############################################
### 6. Plot Results
##############################################
##
##plt.style.use("seaborn-v0_8")
##
### Voltage
##plt.figure(figsize=(10, 5))
##plt.plot(time_vector, voltages, label="Voltage (V)")
##plt.xlabel("Time (s)")
##plt.ylabel("Voltage (V)")
##plt.title("Voltage vs Time")
##plt.grid(True)
##plt.legend()
##plt.tight_layout()
##plt.show()
##
### Current
##plt.figure(figsize=(10, 5))
##plt.plot(time_vector, currents, label="Current (A)")
##plt.xlabel("Time (s)")
##plt.ylabel("Current (A)")
##plt.title("Current vs Time")
##plt.grid(True)
##plt.legend()
##plt.tight_layout()
##plt.show()
##
### Power
##plt.figure(figsize=(10, 5))
##plt.plot(time_vector, powers, label="Power (W)")
##plt.xlabel("Time (s)")
##plt.ylabel("Power (W)")
##plt.title("Power vs Time")
##plt.grid(True)
##plt.legend()
##plt.tight_layout()
##plt.show()
##
# Combined
plt.figure(figsize=(10, 5))
plt.plot(time_vector, voltages, label="Voltage (V)")
plt.plot(time_vector, currents, label="Current (A)")
plt.plot(time_vector, powers,   label="Power (W)")
plt.xlabel("Time (s)")
plt.ylabel("Value")
plt.title("Voltage, Current, and Power vs Time")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

############################################
# 7. Summary
############################################

print(f"\nReceived {num_samples} samples.")
print("Plotting complete.")

