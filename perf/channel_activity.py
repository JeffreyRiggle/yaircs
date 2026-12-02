from utils import nicks, words, channel_names
from tcp_user import TcpClient
from locust import User, task, between
from random import randint

class ChannelActivityTest(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        print("Starting")
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.clients = []

        for _ in range(randint(2, 10)):
            client = TcpClient(host, int(port), self.environment.events)
            try:
                client.connect()
                selected_nick = nicks[randint(1, len(nicks) - 1)]
                selected_user = nicks[randint(1, len(nicks) - 1)]
                self.clients.append(client)
                self.send(client, f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
            except Exception as e:
                print("Got execption", e)
                pass

        self.channel_name = channel_names[randint(1, len(channel_names) - 1)]
        selected_topic = ""

        for _ in range(randint(1, 3)):
            selected_topic += words[randint(1, len(words) - 1)] + " "

        print(f"Creating channel {self.channel_name} with topic {selected_topic} and {len(self.clients)} participants")
        self.send_and_wait(self.clients[0], f"JOIN {self.channel_name}\r\nTOPIC {self.channel_name} :{selected_topic}\r\n".encode())

    def on_stop(self):
        print("Stopping")
        for client in self.clients:
            client.close()

    def send_and_wait(self, client, msg):
        client.send_and_recv(msg)

    def send(self, client, msg):
        client.send_no_wait(msg)

    @task
    def send_message(self):
        message = ""

        for _ in range(randint(1, 3)):
            message += words[randint(1, len(words) - 1)] + " "

        self.send(
            self.clients[randint(0, len(self.clients) - 1)],
            f"PRIVMSG {self.channel_name} :{message}".encode()
        )