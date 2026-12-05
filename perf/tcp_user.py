import socket
import time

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

    def send_no_wait(self, payload: bytes, name: str = "tcp_request", bufsize: int = 4096):
        start_time = time.time()
        start_perf = time.perf_counter()
        exception = None
        response_length = 0
    
        try:
            if not self.sock:
                self.connect()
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
            if not self.sock:
                self.connect()
            self.sock.sendall(payload)
            data = self.sock.recv(bufsize)
            response_length = len(data)
            print(f"Got data %s\n", data)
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