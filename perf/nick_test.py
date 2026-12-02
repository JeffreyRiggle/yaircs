from tcp_user import TcpClient
from utils import nicks

from locust import User, task, between
from random import randint

class NickTest(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        print("Starting")
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.client = TcpClient(host, int(port), self.environment.events)
        try:
            self.client.connect()
            selected_nick += nicks[randint(1, len(nicks) - 1)]
            selected_user += nicks[randint(1, len(nicks) - 1)]
            self.send(f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
        except Exception:
            pass

    def on_stop(self):
        print("Stopping")
        self.client.close()

    def send(self, msg):
        self.client.send_and_recv(msg)

    @task
    def set_nick(self):
        nick_parts = randint(1, 3)
        selected_nick = ""
        for _ in range(nick_parts):
            selected_nick += nicks[randint(1, len(nicks) - 1)]

        print(f"Setting nick to {selected_nick}")
        self.send(f"Nick {selected_nick}\r\n".encode())