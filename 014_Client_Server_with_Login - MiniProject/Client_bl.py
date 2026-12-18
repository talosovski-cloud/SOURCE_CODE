# Client_bl.py

import socket
import logging
import protocol27

# configure logging
logging.basicConfig(level=logging.INFO, filename='Clientlog.txt', format='%(asctime)s - %(levelname)s - %(message)s')

SERVER_IP = "127.0.0.1"
PORT = 8820

class Client_bl:
    def __init__(self, ip = SERVER_IP, port = PORT):
        self.server_ip = ip
        self.port = port
        self.client_socket = None

    def connect(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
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
            logging.info(f"[CLIENT] - data sent to {self.server_ip}:{self.port}")

    def receive_data(self):
        data = ""
        length = int(self.client_socket.recv(protocol27.HEADER_SIZE).decode("utf-8"))
        data = self.client_socket.recv(length).decode("utf-8")
        logging.info(f'[CLIENT] - message received: {data}')
        return data
