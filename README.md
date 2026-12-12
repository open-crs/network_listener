# network_listener

Network listener across Docker containers. A TCP proxy sits between two containers, intercepts the messages sent in both directions, logs them and forwards them unchanged.

```
sender  <-->  proxy (logs everything)  <-->  receiver
```

## Services

| Service    | Directory   | Description                                                          |
| ---------- | ----------- | -------------------------------------------------------------------- |
| `sender`   | `sender/`   | TCP client. Sends a message every 2 seconds and prints what it gets |
| `proxy`    | `proxy/`    | TCP proxy. Logs each message with its direction, then forwards it    |
| `receiver` | `receiver/` | TCP server. Sends a message every 3 seconds and prints what it gets  |

All services run in Docker on a private network (`app-net`). The sender only knows the proxy; the proxy forwards to the receiver.

## Requirements

- Docker with the Compose plugin ([installation guide](https://docs.docker.com/engine/install/))

## Usage

Build and start everything:

```bash
docker compose up --build
```

Stop it and remove the containers:

```bash
docker compose down
```

Run a single service in the background and follow its output:

```bash
docker compose up --build -d proxy receiver
docker compose logs -f proxy
```

## Demo

`demo.py` connects to the proxy and sends a few messages automatically, so you can watch them being intercepted. Use two terminals.

Terminal 1, start the proxy and follow what it intercepts:

```bash
docker compose down
docker compose up --build -d proxy receiver
docker compose logs -f proxy
```

Terminal 2, send the messages:

```bash
docker compose build sender
docker compose run --rm -T --no-deps sender python3 - < demo.py
```

Do not start the regular `sender` service at the same time, because the proxy handles one sender at a time.

## Logs

The proxy prints every intercepted message and also saves it in `logs/`, in a new file for each run (`run_<date>_<time>.log`). Each line shows the direction and the message:

```
Sender -> Receiver: salut from sender 1
Receiver -> Sender: salut from receiver 1
```

## Configuration

Set in `compose.yaml`:

| Variable      | Service            | Default    | Description                    |
| ------------- | ------------------ | ---------- | ------------------------------ |
| `TARGET_HOST` | `proxy`, `sender`  | `receiver` / `proxy` | Host to connect to   |
| `TARGET_PORT` | `proxy`, `sender`  | `8080`     | Port to connect to             |
| `PORT`        | `proxy`, `receiver`| `8080`     | Port the service listens on    |

## Limitations

- The proxy handles one sender at a time; a second sender waits until the first one disconnects.
- Messages are read line by line (they must end with a newline).

## Troubleshooting

`Waiting for proxy...` in the sender output: the proxy is not ready yet. The sender retries every 2 seconds and connects on its own.

`docker: 'compose' is not a docker command`: the Compose plugin is missing. Install it with your Docker installation, or on Ubuntu run `sudo apt install docker-compose-v2`.

