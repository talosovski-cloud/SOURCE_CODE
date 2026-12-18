import socket
import logging
import threading
import protocol27

logging.basicConfig(level=logging.INFO, filename='Serverlog.txt', format='%(asctime)s - %(levelname)s - %(message)s')

IP= '0.0.0.0'
PORT = 8820

def handle_client(client_socket, client_address):
	try:
		while True:
			length = int(client_socket.recv(protocol27.HEADER_SIZE).decode())
			data = client_socket.recv(length).decode()
			logging.info(f"[SERVER] - message received from client {data}")

			if not data:
				# if data is empty: if data == b''
				logging.info(f"[SERVER] - Client disconnected")
				break

			if data == "EXIT":
				logging.info(f"[SERVER] - Closing connection")
				client_socket.sendall("0003Bye".encode("utf-8"))
				logging.info(f"[SERVER] - Sent to client - Bye")
				break

			# create response
			response = protocol27.create_response(data)

			client_socket.sendall(response.encode("utf-8"))
			logging.info(f"[SERVER] - message sent to client {response}")

		client_socket.close()
		logging.info(f"[SERVER] - client socket is closed")

	except (ConnectionResetError, ConnectionAbortedError):
		# exceptions that happen when the client closes the connection (for example Ctrl+C)
		logging.exception(f"[SERVER] - client disconnected unexpectedly")
	except Exception as e:
		logging.exception(f"[SERVER] - Exception: {e}")
	finally:
		logging.info(f"[SERVER] - Connection closed")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
	logging.info(f"[SERVER] - socket is created")
	try:
		server_address = (IP, PORT)
		server_socket.bind(server_address)
		logging.info(f"[SERVER] - socket is bound to {IP}:{PORT}")
		server_socket.listen(5)
		logging.info(f"[SERVER] - Server is up and running")
		print('Server is up and running')

		while True:
			(client_socket, client_address) = server_socket.accept()
			logging.info(f"[SERVER] - client connected from {client_address}")
			threading.Thread(target=handle_client, args=(client_socket, client_address), daemon=True).start()

	except (ConnectionResetError, ConnectionAbortedError):
		# exceptions that happen when the client closes the connection (for example Ctrl+C)
		logging.exception(f"[SERVER] - client disconnected unexpectedly")
	except Exception as e:
		logging.exception(f"[SERVER] - Exception: {e}")
	finally:
		logging.info(f"[SERVER] - Connection closed")


