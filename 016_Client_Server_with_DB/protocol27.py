# protocol for the task 2.7
import os
import glob
import shutil
import subprocess
import shlex
from PIL import ImageGrab
import socket
import Db_manager

HEADER_SIZE = 4
# the header has only HEADER_SIZE digits, so a message can be at most 9999 bytes
MAX_MESSAGE_LENGTH = 10 ** HEADER_SIZE - 1

VALID_COMMANDS = ["DIR", "DELETE", "COPY", "EXECUTE", "TAKE_SCREENSHOT", "SEND_PHOTO",
                  "LOGIN", "REGISTER"]
# DIR           PARAM1
# DELETE        PARAM1
# COPY          PARAM1 PARAM2
# EXECUTE       PARAM1
# TAKE_SCREENSHOT
# SEND_PHOTO

# number of parameters each command needs (after the command name)
COMMAND_PARAMS = {"DIR": 1, "DELETE": 1, "COPY": 2, "EXECUTE": 1,
                  "TAKE_SCREENSHOT": 0, "SEND_PHOTO": 0, "LOGIN": 2, "REGISTER": 2}

def check_cmd(data):
    """Check if the command is defined in the protocol (e.g RAND, NAME, TIME, EXIT)"""
    if data.upper() in VALID_COMMANDS:
        return True
    else:
        return False

def create_request(data):
    """Create a valid protocol message, with length field"""
    message = "0005ERROR"
    # length in BYTES (UTF-8), not characters: Hebrew/Russian letters take 2 bytes each
    length = str(len(data.encode("utf-8")))
    if int(length) > MAX_MESSAGE_LENGTH:
        raise ValueError(f"Message is too long (max {MAX_MESSAGE_LENGTH} bytes)")
    zfill_length = length.zfill(HEADER_SIZE)
    message = zfill_length + data
    return message

# Paths with spaces must be written in double quotes, for example:
#   COPY "C:\My Files\a.txt" "D:\Backup\a.txt"
# shlex splits by spaces but keeps a quoted text as one parameter.
# escape = "" keeps the Windows backslashes "\" as they are.
def parse_command(buffer: str):
    """Split a command into its components"""
    lexer = shlex.shlex(buffer, posix=True)
    lexer.whitespace_split = True
    lexer.escape = ""
    try:
        data = list(lexer)
    except ValueError:
        # a quote was opened but not closed - split by spaces as before
        data = buffer.split()
    if not data:
        data = [""]
    return data

# Why recv_exact():
# sock.recv(n) returns UP TO n bytes - only what has already arrived, not necessarily n.
# TCP is a byte stream, not a sequence of messages: over a real network data travels
# in packets of about 1460 bytes, so one reply (e.g. a long DIR result) can arrive in several parts.
# On localhost the whole message usually arrives at once, so the problem stays hidden.
# Therefore we call recv() in a loop until exactly n bytes have been read.
def recv_exact(sock, n):
    """Read exactly n bytes from the socket. Return b'' if the connection was closed."""
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            return b""
        data += chunk
    return data

def create_response(data):
    """Create a valid response message, with length field"""
    response = "Error"

    # parse the command
    cmd = parse_command(data)
    cmd[0] = cmd[0].upper()

    # check that the command exists and has enough parameters
    if cmd[0] not in COMMAND_PARAMS:
        response = f"Error: unknown command {cmd[0]}"

    elif len(cmd) - 1 < COMMAND_PARAMS[cmd[0]]:
        response = f"Error: {cmd[0]} needs {COMMAND_PARAMS[cmd[0]]} parameter(s)"

    elif cmd[0] == "DIR":
        # set filter to display all files *.*
        current_dir: str = str(cmd[1]) + "\\" + "*.*"

        # get list of files
        file_list = glob.glob(current_dir)

        # concatenate all file names into one strinf
        response = str(', '.join(file_list))

    elif cmd[0] == "DELETE":
        file_path = str(cmd[1])

        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                response = f'File {file_path} was deleted.'
            except OSError as error:
                # e.g. PermissionError: the file is open in another program or protected
                response = f'Error: cannot delete {file_path}: {error}'

    elif cmd[0] == "COPY":
        file_path1 = str(cmd[1])
        file_path2 = str(cmd[2])

        if os.path.exists(file_path1):
            try:
                new_file = shutil.copy(file_path1, file_path2)
                response = f'File {file_path1} copied to {file_path2} was copied.'
            except OSError as error:
                # e.g. no permission, or the target folder does not exist
                response = f'Error: cannot copy {file_path1}: {error}'

    elif cmd[0] == "EXECUTE":
        file_path1 = str(cmd[1])

        if os.path.exists(file_path1):
            try:
                result = subprocess.Popen(file_path1)
                response = f'File {file_path1} executed successfully.'
            except OSError as error:
                # e.g. the file is not a program (a .txt file cannot be executed)
                response = f'Error: cannot execute {file_path1}: {error}'


    elif cmd[0] == "TAKE_SCREENSHOT":
        # add your code here
        pass

    elif cmd[0] == "SEND_PHOTO":
        response = "Not implemented"

    elif cmd[0] == "LOGIN":
        # check that a client with this login and password is registered in the DB
        dbmng = Db_manager.Db_manager()
        login = str(cmd[1])
        pw = str(cmd[2])
        if dbmng.check_login("clients", login, pw):
            response = "Login successful"
        else:
            response = "Error: wrong login or password"
        dbmng.commit_and_close()

    elif cmd[0] == "REGISTER":
        # Add client record to DB if he asked for registration ONLY !
        login = str(cmd[1])
        pw = str(cmd[2])

        # exactly 2 parameters: a login or password with a space would give more parts
        if len(cmd) != 3 or login == "" or pw == "":
            response = "Error: login and password must not be empty and must not contain spaces"
        else:
            dbmng = Db_manager.Db_manager()
            if dbmng.user_exists("clients", login):
                response = f"Error: user {login} already exists"
            else:
                dbmng.insert_record("clients", login, pw)
                response = "Client registered"
            dbmng.commit_and_close()

    else:
        pass

    # the response must fit into the header (e.g. DIR of a big folder)
    if len(response.encode("utf-8")) > MAX_MESSAGE_LENGTH:
        response = "Error: response is too long"

    # get length in BYTES (UTF-8), not characters
    length = str(len(response.encode("utf-8")))
    zfill_length = length.zfill(HEADER_SIZE)

    # create response with message length
    response = zfill_length + response
    return response

def create_screenshot(img_name="server-screenshot.png") -> bytes:
    """
    takes a screenshot, saves it to a file and returns the image bytes
    IN - param img_name: the image file name
    OUT - return: the image bytes
    """
    im = ImageGrab.grab()
    im.save(img_name)
    # Use with context manger to handle file open
    with open(img_name, 'rb') as img_file:
        img_data = img_file.read()

    return img_data

# 1.1.1.1 — a public IPv4 address for Cloudflare’s DNS service.
# The address was provided by APNIC. Cloudflare documentation:
# https://developers.cloudflare.com/1.1.1.1/privacy/public-dns-resolver/

# Windows has determined which local IP address it would use for a route to the destination 1.1.1.1.
# In this example, calling connect() on a UDP socket does not send a DNS request.
# getsockname()[0] returns the selected local IP address.

# For a client on the same computer, use 127.0.0.1.

# The choice/output depends on the Windows routing table.
# If the route to 1.1.1.1 goes through the VPN, the function may return the IP address of the VPN adapter.
# In this case, to connect from a local network, you need the IPv4 address of the Wi-Fi or Ethernet adapter.

def get_server_ipv4():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("1.1.1.1", 53))
            return sock.getsockname()[0]
    except OSError:
        return "IPv4 unavailable"