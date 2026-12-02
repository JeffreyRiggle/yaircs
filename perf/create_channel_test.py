from utils import nicks, words, channel_names
from tcp_user import TcpClient
from locust import User, task, between
from random import randint

class ChannelCreateTest(User):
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

    def send_and_wait(self, msg):
        self.client.send_and_recv(msg)

    def send(self, msg):
        self.client.send_no_wait(msg)

    @task
    def create_channel(self):
        selected_channel = channel_names[randint(1, len(channel_names) - 1)]
        selected_topic = ""

        for _ in range(randint(1, 3)):
            selected_topic += words[randint(1, len(words) - 1)] + " "

        print(f"Creating channel {selected_channel} with topic {selected_topic}")
        self.send_and_wait(f"JOIN {selected_channel}\r\nTOPIC {selected_channel} :{selected_topic}\r\n".encode())

        print(f"Leaving channel")
        self.send(f"PART {selected_channel} :{words[randint(1, len(words) - 1)]}\r\n".encode())