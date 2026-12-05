from utils import generate_nick, generate_user, generate_channel, generate_message, validate_login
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

        self.channel_name = generate_channel()
        selected_topic = generate_message(randint(1, 3))

        for _ in range(randint(2, 10)):
            client = TcpClient(host, int(port), self.environment.events)
            try:
                client.connect()
                selected_nick = generate_nick()
                selected_user = generate_user()
                self.clients.append(client)
                self.send(client, f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
                res = self.send_and_wait(self.clients[0], f"JOIN {self.channel_name}\r\n".encode())
                validate_login(res)
            except Exception as e:
                print("Got execption", e)

        print(f"Created channel {self.channel_name} with topic {selected_topic} and {len(self.clients)} participants")
        self.send_and_wait(self.clients[0], f"TOPIC {self.channel_name} :{selected_topic}\r\n".encode())

    def on_stop(self):
        for client in self.clients:
            client.close()

    def send_and_wait(self, client, msg):
        client.send_and_recv(msg)

    def send(self, client, msg):
        client.send_no_wait(msg)

    @task
    def send_message(self):
        message = generate_message(randint(1, 5))

        self.send(
            self.clients[randint(0, len(self.clients) - 1)],
            f"PRIVMSG {self.channel_name} :{message}".encode()
        )