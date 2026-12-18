# protocol for the task 2.7
import os
import glob
import shutil
import subprocess
from PIL import ImageGrab
import socket

HEADER_SIZE = 4

VALID_COMMANDS = ["DIR", "DELETE", "COPY", "EXECUTE", "TAKE_SCREENSHOT", "SEND_PHOTO"]
# DIR           PARAM1
# DELETE        PARAM1
# COPY          PARAM1 PARAM2
# EXECUTE       PARAM1
# TAKE_SCREENSHOT
# SEND_PHOTO

def check_cmd(data):
    """Check if the command is defined in the protocol (e.g DIR, COPY, DELETE etc)"""
    if data.upper() in VALID_COMMANDS:
        return True
    else:
        return False

def create_request(data):
    """Create a valid protocol message, with length field"""
    message = "0005ERROR"
    length = str(len(data))
    zfill_length = length.zfill(HEADER_SIZE)
    message = zfill_length + data
    return message.upper()

def parse_command(buffer: str):
    """Split a command into its components"""
    data = buffer.split(" ")
    return data

def create_response(data):
    """Create a valid response message, with length field"""
    response = "Error"

    # parse the command
    cmd = parse_command(data)
    cmd[0] = cmd[0].upper()

    if cmd[0] == "DIR":
        # set filter to display all files *.*
        current_dir: str = str(cmd[1]) + "\\" + "*.*"

        # get list of files
        file_list = glob.glob(current_dir)

        # concatenate all file names into one strinf
        response = str(', '.join(file_list))

    elif cmd[0] == "DELETE":
        file_path = str(cmd[1])

        if os.path.exists(file_path):
            os.remove(file_path)
            response = f'File {file_path} was deleted.'

    elif cmd[0] == "COPY":
        file_path1 = str(cmd[1])
        file_path2 = str(cmd[2])

        if os.path.exists(file_path1):
            new_file = shutil.copy(file_path1, file_path2)
            response = f'File {file_path1} copied to {file_path2} was copied.'

    elif cmd[0] == "EXECUTE":
        file_path1 = str(cmd[1])

        if os.path.exists(file_path1):
            result = subprocess.Popen(file_path1)
            response = f'File {file_path1} executed successfully.'


    elif cmd[0] == "TAKE_SCREENSHOT":
        # add your code here
        pass

    elif cmd[0] == "SEND_PHOTO":
        response = "Not implemented"

    else:
        pass

    # get string length
    length = str(len(response))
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