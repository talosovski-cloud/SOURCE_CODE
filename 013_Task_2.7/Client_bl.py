import socket
import logging
import protocol27

logging.basicConfig(level=logging.INFO, filename='Clientlog.txt', format='%(asctime)s - %(levelname)s - %(message)s')

SERVER_IP = "127.0.0.1"
PORT = 8820

class Client_bl:
    def __init__(self):
        self.server_ip = SERVER_IP
        self.port = PORT
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        try:
            self.client_socket.connect((self.server_ip, self.port))
            logging.info(f"[CLIENT] - socket is connected to {SERVER_IP}:{PORT}")
        finally:
            logging.info(f"[CLIENT] - socket connected")

    def disconnect(self):
        self.client_socket.close()
        logging.info(f"[CLIENT] - socket disconnected")

    def send_data(self, msg):
        try:
            self.client_socket.send(protocol27.create_request(msg).encode())
        finally:
            logging.info(f"[CLIENT] - data sent to {SERVER_IP}:{PORT}")

    def receive_data(self):
        data = ""
        length = int(self.client_socket.recv(protocol27.HEADER_SIZE).decode("utf-8"))
        data = self.client_socket.recv(length).decode("utf-8")
        logging.info(f'[CLIENT] - message received: {data}')
        return data
