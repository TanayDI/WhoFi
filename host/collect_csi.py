import serial
import csv
import argparse
import sys
from datetime import datetime
import os

def collect_csi_data(port, baudrate, output_file, duration_sec):
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"Connected to ESP32 on {port} at {baudrate} baud.")
    except serial.SerialException as e:
        print(f"Failed to connect to {port}: {e}")
        sys.exit(1)

    print(f"Saving data to {output_file}...")
    start_time = datetime.now()
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.writer(f)
        
        try:
            while True:
                line = ser.readline()
                if not line:
                    continue
                try:
                    line_str = line.decode('utf-8').strip()
                except UnicodeDecodeError:
                    continue
                
                if line_str.startswith("CSI_DATA"):
                    parts = line_str.split(",")
                    # First is CSI_DATA, next is RSSI, next are alternating Re and Im parts
                    writer.writerow(parts[1:])
                    print(".", end="", flush=True)
                
                # Check Duration
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed >= duration_sec:
                    print(f"\nCompleted {duration_sec} seconds of capture.")
                    break
        except KeyboardInterrupt:
            print("\nCapture interrupted by user.")
        finally:
            ser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect CSI Data from ESP32")
    parser.add_argument("--port", type=str, required=True, help="Serial port of ESP32 (e.g., COM3, /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default: 115200)")
    parser.add_argument("--out", type=str, default="data/csi_sample.csv", help="Output CSV file path")
    parser.add_argument("--duration", type=int, default=10, help="Duration to capture in seconds")
    
    args = parser.parse_args()
    collect_csi_data(args.port, args.baud, args.out, args.duration)
