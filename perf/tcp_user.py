import socket
import time
from locust import User, task, between

class TcpClient:
    def __init__(self, host, port, events, timeout=5.0):
        self.host = host
        self.port = port
        self.events = events
        self.timeout = timeout
        self.sock = None

    def connect(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            finally:
                self.sock = None

    # TODO clean this up a bit
    def send_and_recv(self, payload: bytes, name: str = "tcp_request", bufsize: int = 4096):
        start_time = time.time()
        start_perf = time.perf_counter()
        exception = None
        response_length = 0

        try:
            if not self.sock:
                self.connect()
            self.sock.sendall(payload)
            data = self.sock.recv(bufsize)
            response_length = len(data)
            print(f"Got data %s", data)
            if not data:
                raise ConnectionError("Server closed connection without data")
            
        except Exception as e:
            exception = e
            self.close()
        finally:
            response_time_ms = (time.perf_counter() - start_perf) * 1000
            self.events.request.fire(
                request_type="TCP",
                name=name,
                response_time=response_time_ms,
                response_length=response_length,
                exception=exception,
                context={},
                start_time=start_time,
            )


class TcpUser(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        print("Starting")
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.client = TcpClient(host, int(port), self.environment.events)
        try:
            self.client.connect()
        except Exception:
            pass

    def on_stop(self):
        print("Stopping")
        self.client.close()

    def send(self, msg):
        self.client.send_and_recv(msg)