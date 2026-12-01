# HTTP proxy that logs messages and forwards them to the receiver.

import os
import urllib.request
import urllib.error
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
TARGET_URL = os.environ.get("TARGET_URL", "http://receiver:8080")
LOG_DIR = "/app/logs"

# Create a separate log file for each run.
os.makedirs(LOG_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
LOG_FILE = os.path.join(LOG_DIR, f"run_{timestamp}.log")


class Handler(BaseHTTPRequestHandler):

    def do_POST(self):
        # Read the message received from the sender.
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length) #original message that is transmited to the receiver
        message = data.decode(errors="replace") #what we save in the log file

        # Print the intercepted message.
        print(f"Intercepted: {message}", flush=True)

        # Save the message to the log file.
        with open(LOG_FILE, "a", encoding="utf-8") as file:
            file.write(message + "\n")

        # Forward the message to the receiver.
        try:
            with urllib.request.urlopen(
                TARGET_URL, data=data, timeout=4
            ) as response:
                reply = response.read()
                status = response.status
                content_type = response.headers.get(
                    "Content-Type", "text/plain"
                )
        # Receiver responds with an error
        except urllib.error.HTTPError as error:
            reply = error.read()
            status = error.code
            content_type = error.headers.get(
                "Content-Type", "text/plain"
            )
        # Receiver can't be conctated
        except OSError as error:
            print(f"Could not forward: {error}", flush=True)
            self.send_error(502, "Bad Gateway")
            return

        # Send the receiver's response back to the sender.
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)


if __name__ == "__main__":
    # Initialize the log file.
    with open(LOG_FILE, "a", encoding="utf-8"):
        pass

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)

    print(f"Proxy listening on port {PORT}", flush=True)
    print(f"Forwarding to {TARGET_URL}", flush=True)
    print(f"Logging to {LOG_FILE}", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopping")
    finally:
        server.server_close()
