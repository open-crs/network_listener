# TCP client that sends and receives messages

import os
import socket
import threading
import time

TARGET_HOST = os.environ.get("TARGET_HOST", "proxy")
TARGET_PORT = int(os.environ.get("TARGET_PORT", "8080"))


def send_messages(connection, stop):
    number = 1

    try:
        while not stop.is_set():
            message = f"salut from sender {number}\n"

            connection.sendall(message.encode())
            print(f"Sent: {message.strip()}", flush=True)

            number += 1
            stop.wait(2)

    except OSError:
        stop.set()

        try:
            connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


def main():
    # Keep trying until the proxy is available
    while True:
        try:
            connection = socket.create_connection(
                (TARGET_HOST, TARGET_PORT), timeout=5
            )
            connection.settimeout(None)
            break
        except OSError:
            print("Waiting for proxy...", flush=True)
            time.sleep(2)

    print("Connected to proxy", flush=True)

    stop = threading.Event()

    # Start sending messages in a separate thread
    sender_thread = threading.Thread(
        target=send_messages,
        args=(connection, stop),
        daemon=True
    )

    sender_thread.start()

    try:
        # Receive messages while the other thread sends
        with connection.makefile("rb") as stream:
            for data in stream:
                message = data.decode(errors="replace").strip()
                print(f"Received: {message}", flush=True)

    except OSError as error:
        print(f"Connection error: {error}", flush=True)

    finally:
        stop.set()

        try:
            connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        sender_thread.join()
        connection.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopping")
