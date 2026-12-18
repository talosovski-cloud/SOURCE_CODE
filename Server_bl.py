# Server_bl.py

import socket
import logging
import threading
import protocol27
from queue import Queue

# configure logging
logging.basicConfig(level=logging.INFO, filename='Serverlog.txt', format='%(asctime)s - %(levelname)s - %(message)s')

IP= '0.0.0.0'	# address for listening on all IPv4 interfaces
PORT = 8820

GUI_EVENTS = ["ERROR_EVENT", "RECEIVED_EVENT"]

class Server_bl:
	def __init__(self):
		self.server_ip = IP
		self.port = PORT

		# queue for all requests, obtained from all clients
		self.gui_events = Queue()

		# flag to stop server
		self.stop_requested = threading.Event()

	# function to run server_bl thread
	def start_server(self):

		# dictionary for all connected clients data
		# no need to define clients as "data-member" of the class server_bl
		# these clients exist during server run-time only
		clients = {}

		try:

			with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
				listener.bind((self.server_ip, self.port))
				listener.listen(5)
				logging.info(f"[SERVER] - up and listening on port {self.port}")

				# A 0.2-second timeout for `accept()` allows for regular checks of the `Stop` signal, even in the absence of new connections.
				listener.settimeout(0.2)

				while not self.stop_requested.is_set():
					try:
						client_socket, client_address = listener.accept()
						logging.info( f"[SERVER] - accepted request from client {client_address}")
					except socket.timeout:
						continue

					if self.stop_requested.is_set():
						client_socket.close()
						logging.info(f"[SERVER] - closed connection with client {client_address}")
						break

					# Update dictionary, keep it with active clients only.
					# It removes entries for completed client threads from the dictionary.
					# It does not stop the threads or close the sockets.
					active_clients = {}

					for sock, worker in clients.items():	# look over pairs from old dictionary
						if worker.is_alive():				# if the thread that serves this client - is alive / works
							active_clients[sock] = worker	# add this pair to new dictionary

					clients = active_clients		# assign a new dictionary to the variable clients

					worker = threading.Thread(target=self.handle_client, args=(client_socket, client_address))
					logging.info(f"[SERVER] - starting thread for client {client_address}")

					# send EVENT to Server_gui to display it in "Receive" text field
					self.gui_events.put(("RECEIVED_EVENT",  "connected" + str(client_address)))

					try:
						worker.start()
					except RuntimeError:
						client_socket.close()
						raise

					clients[client_socket] = worker

		except (OSError, RuntimeError) as error:

			# send EVENT to Server_gui to display it in "Receive" text field
			self.gui_events.put(("ERROR_EVENT", str(error)))

			logging.exception("[SERVER] - Server error")

		finally:

			# Upon exiting the loop, the server closes the listening socket, calls shutdown() for client connections,
			for client_socket in clients:
				try:
					client_socket.shutdown(socket.SHUT_RDWR)
				except OSError:
					# The client handler may already have closed the socket.
					pass

			# and waits for the handlers to finish via join().
			for worker in clients.values():
				worker.join()

			logging.info(f"[SERVER] - server thread finished")

	def stop_server(self):
		self.stop_requested.set()
		logging.info(f"[SERVER] - stop requested set")


	def handle_client(self, client_socket, client_address):
		with client_socket:
			self.handle_client_loop(client_socket, client_address)


	def handle_client_loop(self, client_socket, client_address):
		try:
			# as long as the client wishes to continue communication
			while not self.stop_requested.is_set():

				# read the header
				header = protocol27.recv_exact(client_socket, protocol27.HEADER_SIZE)
				if not header:
					break

				# read request itself
				length = int(header.decode("utf-8"))
				data = protocol27.recv_exact(client_socket, length).decode("utf-8")
				logging.info(f"[SERVER] - message {data} received from client {client_address}")

				# send EVENT to Server_gui to display it in "Receive" text field
				self.gui_events.put(("RECEIVED_EVENT", str(client_address) + " - " + data))

				# create response
				response = protocol27.create_response(data)

				# send response
				client_socket.sendall(response.encode("utf-8"))
				logging.info(f"[SERVER] - response {response} sent to client {client_address}")

		except (ConnectionResetError, ConnectionAbortedError):
			# exceptions that happen when the client closes the connection (for example Ctrl+C)
			logging.exception(f"[SERVER] - client {client_address} disconnected unexpectedly")
		except Exception as e:
			logging.exception(f"[SERVER] - Exception: {e}")
		finally:
			logging.info(f"[SERVER] - Connection closed for client {client_address}")