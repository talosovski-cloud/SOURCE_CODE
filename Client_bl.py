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
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client_socket.connect((self.server_ip, self.port))
        except OSError as error:
            # close the socket and pass the error on to Client_gui, which shows a messagebox
            logging.error(f"[CLIENT] - cannot connect to {self.server_ip}:{self.port}: {error}")
            self.client_socket.close()
            self.client_socket = None
            raise
        logging.info(f"[CLIENT] - socket is connected to {self.server_ip}:{self.port}")

    def disconnect(self):
        self.client_socket.close()
        logging.info(f"[CLIENT] - socket disconnected")

    def send_data(self, msg):
        # sendall() sends ALL bytes; send() may send only part of them and return how many were sent
        self.client_socket.sendall(protocol27.create_request(msg).encode("utf-8"))
        logging.info(f"[CLIENT] - data sent to {self.server_ip}:{self.port}")

    def receive_data(self):
        header = protocol27.recv_exact(self.client_socket, protocol27.HEADER_SIZE)
        if not header:
            raise ConnectionError("Server closed the connection")
        length = int(header.decode("utf-8"))
        data = protocol27.recv_exact(self.client_socket, length).decode("utf-8")
        logging.info(f'[CLIENT] - message received: {data}')
        return data
