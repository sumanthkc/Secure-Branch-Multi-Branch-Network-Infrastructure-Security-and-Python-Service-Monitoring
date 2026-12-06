
import socket
import time
from datetime import datetime

SERVER_IP = "192.168.158.128"
SERVER_PORT = 5000
TIMEOUT = 3
CHECK_INTERVAL = 5

previous_status = None


def check_server():

    global previous_status

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        connection = socket.create_connection(
            (SERVER_IP, SERVER_PORT),
            timeout=TIMEOUT
        )
        connection.close()

        current_status = "ONLINE"
        message = f"{SERVER_IP}:{SERVER_PORT} is reachable"

    except (socket.timeout, OSError) as error:

        current_status = "OFFLINE"
        message = str(error)

    result = f"{timestamp} | {current_status} | {message}"

    print(result)

    with open("logs/monitor.log", "a") as log_file:
        log_file.write(result + "\n")

    if current_status != previous_status:

        if current_status == "OFFLINE":
            alert = "ALERT: Server is OFFLINE!"

        elif previous_status == "OFFLINE":
            alert = "RECOVERY: Server is ONLINE again!"

        else:
            alert = "INFO: Server is ONLINE."

        event = f"{timestamp} | {alert}"

        print(event)

        with open("logs/events.log", "a") as event_file:
            event_file.write(event + "\n")

        previous_status = current_status


if __name__ == "__main__":

    print("===================================")
    print(" SECUREBRANCH NETWORK MONITOR")
    print("===================================")

    try:
        while True:
            check_server()
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
