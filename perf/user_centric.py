from utils import generate_nick, generate_user, generate_channel, generate_message, validate_login, get_popular_channel
from tcp_user import TcpClient
from locust import User, task, between
from random import randint

class UserCentric(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.client = TcpClient(host, int(port), self.environment.events)
        self.joined_channels = []

        selected_nick = generate_nick()
        selected_user = generate_user()
        res = self.send_and_wait(f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
        validate_login(res)

    def on_stop(self):
        self.client.close()

    def send_and_wait(self, msg):
        return self.client.send_and_recv(msg)

    def send(self, msg):
        self.client.send_no_wait(msg)

    def get_or_join_channel(self):
        if len(self.joined_channels) < 1:
            self.join_channel()
        
        return self.joined_channels[randint(0, len(self.joined_channels) - 1)]

    @task(3)
    def join_channel(self):
        channel_name = ""
        if randint(1, 10) > 4:
            channel_name = get_popular_channel()
        else:
            channel_name = generate_channel()

        if channel_name in self.joined_channels:
            # TODO handle this
            print(f"Double joining channel {channel_name}")
        
        print(f"JOIN channel {channel_name}\n")
        self.send_and_wait(f"JOIN {channel_name}\r\n".encode())
        self.joined_channels.append(channel_name)

    @task(1)
    def set_topic(self):
        target_channel = self.get_or_join_channel()
        topic = generate_message(randint(1, 5))

        print(f"set topic on channel {target_channel}: {topic}\n")
        self.send_and_wait(f"TOPIC {target_channel} :{topic}\r\n".encode())

    @task(1)
    def send_list(self):
        # I think this will fail on multiple payloads
        print("LIST channels\n")
        self.send_and_wait(b"LIST\r\n")

    @task(3)
    def ping(self):
        print("Doing ping")
        self.send_and_wait(b"PING\r\n")

    @task(2)
    def part(self):
        if len(self.joined_channels) < 1:
            return
        
        target_channel = self.get_or_join_channel()
        message = generate_message(randint(1, 5))
        print(f"Leaving channel {target_channel} with message {message}")
        self.send(f"PART {target_channel} :{message}".encode())

    @task(10)
    def send_message(self):
        target_channel = self.get_or_join_channel()
        message = generate_message(randint(1, 5))

        print(f"Sending message to channel {target_channel}: {message}")
        self.send(f"PRIVMSG {target_channel} :{message}".encode())