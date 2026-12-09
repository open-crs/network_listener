# TCP server that sends and receives messages

import os
import socket
import threading

PORT = int(os.environ.get("PORT", "8080"))


def send_messages(connection, stop):
    number = 1

    try:
        while not stop.is_set():
            message = f"salut from receiver {number}\n"

            connection.sendall(message.encode())
            print(f"Sent: {message.strip()}", flush=True)

            number += 1
            stop.wait(3)

    except OSError:
        stop.set()

        try:
            connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


def handle_connection(connection):
    stop = threading.Event()

    sender_thread = threading.Thread(
        target=send_messages,
        args=(connection, stop),
        daemon=True
    )

    sender_thread.start()

    try:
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


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", PORT))
        server.listen()

        print(f"Listening on port {PORT}", flush=True)

        while True:
            connection, address = server.accept()

            print(f"Connected: {address}", flush=True)

            handle_connection(connection)

            print("Connection closed", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopping")
