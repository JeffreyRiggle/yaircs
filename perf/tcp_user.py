import time
from gevent import socket, spawn

class TcpClient:
    def __init__(self, host, port, events, timeout=5.0):
        self.host = host
        self.port = port
        self.events = events
        self.timeout = timeout
        self.sock = None
        self.receiver = None
        self.bytes_received = 0
        self.receive_error = None

    def start_receiver(self):
        self.receiver = spawn(self.receive_loop)

    def receive_loop(self):
        while True:
            try:
                data = self.sock.recv(65536)

                if not data:
                    self.receive_error = ConnectionError(
                        "Server closed connection"
                    )
                    break

                self.bytes_received += len(data)

            except socket.timeout:
                continue

            except OSError as e:
                self.receive_error = e
                break

    def connect(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)

    def close(self):
        if self.receiver is not None:
            self.receiver.kill()
            self.receiver = None

        if self.sock is not None:
            self.sock.close()
            self.sock = None

    def validate_socket(self):
        if not self.sock:
            raise ConnectionError("Socket is closed")

        if self.receive_error is not None:
            raise self.receive_error

    def send_no_wait(self, payload: bytes, name: str = "tcp_request", bufsize: int = 4096):
        start_time = time.time()
        start_perf = time.perf_counter()
        exception = None
        response_length = 0
    
        try:
            self.validate_socket()

            self.sock.sendall(payload)
            
        except Exception as e:
            print(f"Closing due to exception: {e}")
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

    def send_and_recv(self, payload: bytes, name: str = "tcp_request", bufsize: int = 4096) -> str:
        start_time = time.time()
        start_perf = time.perf_counter()
        exception = None
        response_length = 0

        try:
            self.validate_socket()
            self.sock.sendall(payload)
            data = self.sock.recv(bufsize)
            response_length = len(data)
            if not data:
                raise ConnectionError("Server closed connection without data")
            
            return str(data)
            
        except Exception as e:
            print(f"Closing due to exception: {e}")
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