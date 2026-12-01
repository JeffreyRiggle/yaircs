from tcp_user import TcpUser
from locust import task

class HelloWorld(TcpUser):
    @task(1)
    def hello_world(self):
        print("Hello World")
        self.send(b"User steve 0 steve\r\nNick Steve\r\n")