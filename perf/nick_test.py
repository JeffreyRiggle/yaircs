from tcp_user import TcpClient
from utils import generate_user, generate_nick

from locust import User, task, between

class NickTest(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.client = TcpClient(host, int(port), self.environment.events)
        try:
            self.client.connect()
            selected_nick += generate_nick()
            selected_user += generate_user()
            self.send(f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
        except Exception:
            pass

    def on_stop(self):
        self.client.close()

    def send(self, msg):
        self.client.send_and_recv(msg)

    @task
    def set_nick(self):
        selected_nick = generate_nick()
        self.send(f"Nick {selected_nick}\r\n".encode())