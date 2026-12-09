# TCP proxy that intercepts messages in both directions

import os
import socket
import threading
from datetime import datetime

PORT = int(os.environ.get("PORT", "8080"))

TARGET_HOST = os.environ.get("TARGET_HOST", "receiver")
TARGET_PORT = int(os.environ.get("TARGET_PORT", "8080"))

LOG_DIR = "/app/logs"

# Create a separate log file for each run
os.makedirs(LOG_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
LOG_FILE = os.path.join(LOG_DIR, f"run_{timestamp}.log")

log_lock = threading.Lock()


def forward_messages(source, destination, direction):
    try:
        with source.makefile("rb") as stream:
            for data in stream:

                # Decode the intercepted message
                message = data.decode(errors="replace").rstrip("\n")

                # Add the direction of the message
                log_message = f"{direction}: {message}"

                # Print and save the intercepted message
                with log_lock:
                    print(log_message, flush=True)

                    with open(LOG_FILE, "a", encoding="utf-8") as file:
                        file.write(log_message + "\n")

                # Forward the original message
                destination.sendall(data)

    except OSError as error:
        print(f"Connection error: {error}", flush=True)

    finally:
        # End the session if one connection closes
        for connection in (source, destination):
            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle_session(sender_connection):

    try:
        receiver_connection = socket.create_connection(
            (TARGET_HOST, TARGET_PORT), timeout=5
        )
        receiver_connection.settimeout(None)

    except OSError as error:
        print(f"Could not connect to receiver: {error}", flush=True)
        sender_connection.close()
        return

    print("Session started", flush=True)

    # Sender -> Receiver
    thread1 = threading.Thread(
        target=forward_messages,
        args=(
            sender_connection,
            receiver_connection,
            "Sender -> Receiver"
        )
    )

    # Receiver -> Sender
    thread2 = threading.Thread(
        target=forward_messages,
        args=(
            receiver_connection,
            sender_connection,
            "Receiver -> Sender"
        )
    )

    thread1.start()
    thread2.start()

    thread1.join()
    thread2.join()

    sender_connection.close()
    receiver_connection.close()

    print("Session ended", flush=True)


def main():

    # Initialize the log file
    with open(LOG_FILE, "a", encoding="utf-8"):
        pass

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", PORT))
        server.listen()

        print(f"Proxy listening on port {PORT}", flush=True)
        print(f"Forwarding to {TARGET_HOST}:{TARGET_PORT}", flush=True)
        print(f"Logging to {LOG_FILE}", flush=True)

        while True:
            sender_connection, address = server.accept()

            print(f"Sender connected: {address}", flush=True)

            handle_session(sender_connection)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopping")
