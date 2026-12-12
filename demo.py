# Trimite automat cateva mesaje prin proxy
import os
import socket
import threading
import time

HOST = os.environ.get("TARGET_HOST", "proxy")
PORT = int(os.environ.get("TARGET_PORT", "8080"))

MESSAGES = [
    "Salut!",
    "Acesta este un demo CDL 2026",
    "Proxy-ul vede fiecare mesaj",
    "Si il salveaza in log",
    "La revedere!",
]


def receive(connection):
    with connection.makefile("rb") as stream:
        for data in stream:
            print(f"Received: {data.decode(errors='replace').strip()}", flush=True)


with socket.create_connection((HOST, PORT), timeout=5) as connection:
    connection.settimeout(None)
    thread = threading.Thread(target=receive, args=(connection,))
    thread.start()

    for message in MESSAGES:
        connection.sendall(f"{message}\n".encode())
        print(f"Sent: {message}", flush=True)
        time.sleep(2)

    connection.shutdown(socket.SHUT_RDWR)
    thread.join()