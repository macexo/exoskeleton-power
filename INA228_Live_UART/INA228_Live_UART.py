"""
INA228 Live Data Logger
======================

Title: Serial Data Logger for INA228 Power Monitoring

Description:
    This script communicates with an STM32 Nucleo microcontroller via serial
    to collect power measurements from an INA228 power monitor IC. It logs
    voltage, current, and power data at a user-specified sampling rate and
    duration, then visualizes the results.

Usage:
    1. Connect STM32 Nucleo to PC via USB (serial interface)
    2. Update SERIAL_PORT if needed (default: COM5)
    3. Run: python ina228_live_data_logger.py
    4. Enter the sampling rate (Hz) and capture duration (seconds)
    5. Enter 1 to start the capture and print each incoming measurement
    6. View the plots after the capture ends

Requirements:
    - pyserial
    - numpy
    - matplotlib

Author: Exoskeleton Power Team
Date: January 2026
"""

import serial
import time
import numpy as np
import matplotlib.pyplot as plt

############################################
# 1. Serial Configuration
############################################

SERIAL_PORT = "COM5"      # <-- change if needed
BAUD_RATE   = 115200
TIMEOUT_S   = 2

MAX_SAMPLES = 10000  # Matches the STM32 firmware

sampling_rate = int(input("Enter sampling rate (Hz): "))
total_time = int(input("Enter total time (seconds): "))
if sampling_rate <= 0 or total_time <= 0:
    raise SystemExit("Sampling rate and duration must be positive integers.")

expected_samples = min(sampling_rate * total_time, MAX_SAMPLES)

voltages = []
currents = []
powers = []

with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT_S) as ser:
    time.sleep(2)  # Allow Nucleo reset before accepting the start command.
    while input("Enter '1' to start sampling: ").strip() != "1":
        pass

    # Discard startup messages before sending this capture request.
    ser.reset_input_buffer()
    command = f"START,{sampling_rate},{total_time}\n"
    ser.write(command.encode("ascii"))

    response = ser.readline().decode("ascii", errors="ignore").strip()
    if response != "OK":
        raise SystemExit(f"STM32 did not acknowledge START ({response or 'timeout'}).")

    print(f"{'Sample':<8} {'Voltage (V)':<15} {'Current (A)':<15} {'Power (W)':<15}",
          flush=True)
    while True:
        raw_line = ser.readline()
        if not raw_line:
            raise SystemExit("Timed out waiting for data from the STM32.")

        line = raw_line.decode("ascii", errors="ignore").strip()
        if line == "DONE":
            break
        if line == "ERR_SENSOR":
            raise SystemExit("STM32 could not read the INA228.")
        if line == "ERR_FORMAT":
            raise SystemExit("STM32 could not format a sample.")

        try:
            voltage, current, power = map(float, line.split(","))
        except ValueError:
            continue

        voltages.append(voltage)
        currents.append(current)
        powers.append(power)
        print(f"{len(voltages):<8} {voltage:<15.6f} {current:<15.6f} {power:<15.6f}",
              flush=True)

if len(voltages) != expected_samples:
    raise SystemExit(f"Received {len(voltages)} of {expected_samples} expected samples.")

print("Sampling complete.")

############################################
# 5. Convert to NumPy
############################################

voltages = np.array(voltages)
currents = np.array(currents)
powers   = np.array(powers)

num_samples = len(voltages)

time_vector = np.arange(num_samples) / sampling_rate

############################################
# 6. Plot Results
############################################

plt.style.use("seaborn-v0_8")

# Voltage
plt.figure(figsize=(10, 5))
plt.plot(time_vector, voltages, label="Voltage (V)")
plt.xlabel("Time (s)")
plt.ylabel("Voltage (V)")
plt.title("Voltage vs Time")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# Current
plt.figure(figsize=(10, 5))
plt.plot(time_vector, currents, label="Current (A)")
plt.xlabel("Time (s)")
plt.ylabel("Current (A)")
plt.title("Current vs Time")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# Power
plt.figure(figsize=(10, 5))
plt.plot(time_vector, powers, label="Power (W)")
plt.xlabel("Time (s)")
plt.ylabel("Power (W)")
plt.title("Power vs Time")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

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
