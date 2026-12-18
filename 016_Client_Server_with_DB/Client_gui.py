# Client_gui.py

from tkinter import *
import tkinter as tk
from tkinter import ttk

import json
from tkinter import messagebox

import protocol27
from Client_bl import Client_bl
from Login_gui import Login_gui

# Default IP and port numbers
DEFAULT_IP = "127.0.0.1"
DEFAULT_PORT = 8820

# Path to the images
BUTTON_IMAGE = "Images/GUI_button.png"
BACKGROUND_IMAGE = "Images/GUI_BG.png"

# Font and text colors
FONT = "Calibri"
FONT_TITLE = (FONT, 20)
FONT_BUTTON = (FONT, 14)
COLOR_BLACK = "#000000"
COLOR_DARK_GRAY = "#808080"
COLOR_LIGHT_GRAY = "#c0c0c0"


class Client_gui:
    def __init__(self, base):
        # Save the window root
        self.window = base

        self.client_bl = None
        self.login_gui = None   # the "Login" window (created by the Registration button)

        # Load both images that we will use
        self.background_image = PhotoImage(file=BACKGROUND_IMAGE)
        self.button_image = PhotoImage(file=BUTTON_IMAGE)

        # Save images sizes
        background_image_size = [self.background_image.width(), self.background_image.height()]
        button_image_size = [self.button_image.width(), self.button_image.height()]

        # Set window size
        self.window.geometry("{}x{}".format(background_image_size[0], background_image_size[1]))

        # Do Background
        self.bg_canvas = Canvas(self.window, width=background_image_size[0], height=background_image_size[1])
        self.bg_canvas.pack(fill='both', expand=True)
        self.bg_canvas.create_image(0, 0, anchor="nw", image=self.background_image)

        # In-Application title
        self.bg_canvas.create_text(20, 30, text="Client", font=FONT_TITLE,
                                   fill=COLOR_DARK_GRAY, anchor="nw")

        # Text Inputs
        # Ip
        self.bg_canvas.create_text(10, 180, text="IP:", font=FONT_BUTTON,
                                   fill=COLOR_BLACK, anchor="nw")
        self.ip_entry = ttk.Entry(self.bg_canvas, font=FONT_BUTTON)
        self.ip_entry.insert(0, DEFAULT_IP) # by default displayed localhost
        self.ip_entry.place(x=10 + 120, y=180)

        # Port
        self.bg_canvas.create_text(10, 180 + 40, text="Port:", font=FONT_BUTTON,
                                   fill=COLOR_BLACK, anchor="nw")
        self.port_entry = ttk.Entry(self.bg_canvas, font=FONT_BUTTON)
        self.port_entry.insert(0, str(DEFAULT_PORT))
        self.port_entry.place(x=10 + 120, y=180 + 40)

        # Send
        self.message_var = tk.StringVar()
        self.bg_canvas.create_text(10, 180 + 40 * 2, text="Sent:", font=FONT_BUTTON,
                                   fill=COLOR_BLACK, anchor="nw")
        self.sent_entry = ttk.Entry(self.bg_canvas, textvariable=self.message_var, font=FONT_BUTTON)
        self.sent_entry.place(x=10 + 120, y=180 + 40 * 2, width=690)

        # Receive
        self.response_var = tk.StringVar()
        self.bg_canvas.create_text(10, 180 + 40 * 3, text="Received:", font=FONT_BUTTON,
                                   fill=COLOR_BLACK, anchor="nw")
        self.received_entry = ttk.Entry(self.bg_canvas, textvariable=self.response_var,
                                        font=FONT_BUTTON, state="disabled")
        self.received_entry.place(x=10 + 120, y=180 + 40 * 3, width=690)

        # Buttons
        # Connect
        self.connect_button = Button(self.bg_canvas,
                                     text="Connect", font=FONT_BUTTON, command=self.on_click_connect,
                                     bd=0, image=self.button_image, borderwidth=0, compound="center",
                                     fg="#c0c0c0", width=button_image_size[0],
                                     height=button_image_size[1], highlightthickness=0)
        self.connect_button.place(x=background_image_size[0] - button_image_size[0] - 30, y=40)

        # Registration - opens the "Login" window
        self.registration_button = Button(self.bg_canvas,
                                          text="Registration", font=FONT_BUTTON,
                                          command=self.on_click_registration, bd=0,
                                          image=self.button_image, borderwidth=0,
                                          compound="center", fg="#c0c0c0", width=button_image_size[0],
                                          height=button_image_size[1], highlightthickness=0)
        self.registration_button.place(x=background_image_size[0] - button_image_size[0] - 30,
                                       y=40 + 46 + 30)

        # Send
        self.send_button = Button(self.bg_canvas,
                                  text="Send Data", font=FONT_BUTTON, command=self.on_click_send, bd=0,
                                  state="disabled", image=self.button_image, borderwidth=0,
                                  compound="center", fg="#c0c0c0", width=button_image_size[0],
                                  height=button_image_size[1], highlightthickness=0)
        self.send_button.place(x=background_image_size[0] - button_image_size[0] - 30,
                               y=40 + 46 * 2 + 30 * 2)

        # Window title displays local IPv4
        self.window.title("Client GUI - IP: " + protocol27.get_server_ipv4())

        # Draw gui
        self.window.mainloop()

    def on_click_connect(self):

        button_text = self.connect_button.cget("text")

        if button_text=="Connect":

            # take ip and port from text fields, and connect to the specified server host
            ip = self.ip_entry.get().strip()
            try:
                port = int(self.port_entry.get().strip())
            except ValueError:
                messagebox.showerror("Wrong port", "Port must be a number, for example 8820.")
                return

            self.client_bl = Client_bl(ip, port)
            try:
                self.client_bl.connect()
            except OSError as error:
                # e.g. ConnectionRefusedError: the server is not started
                messagebox.showerror("Connection error", f"Cannot connect to {ip}:{port}\n{error}")
                self.client_bl = None
                return

            self.ip_entry.config(state="disabled")
            self.port_entry.config(state="disabled")
            self.connect_button.config(text="Disconnect")
            self.send_button.config(state="normal")
        else:
            self.client_bl.disconnect()
            self.ip_entry.config(state="normal")
            self.port_entry.config(state="normal")
            self.connect_button.config(text="Connect")
            self.send_button.config(state="disabled")

    def on_click_send(self):

        txt = self.message_var.get()
        txt = self.send_and_receive(txt)
        if txt is None:
            return

        self.response_var.set(txt)

    def send_and_receive(self, data):
        """Send a request and return the server response, or None if an error happened"""
        try:
            self.client_bl.send_data(data)
            return self.client_bl.receive_data()
        except ValueError as error:
            # e.g. the message is longer than 9999 bytes (see protocol27.create_request)
            messagebox.showerror("Error", str(error))
        except OSError as error:
            # e.g. the server was stopped and closed the connection
            messagebox.showerror("Connection error", str(error))
        return None

    def on_click_registration(self):
        # Open the "Login" window (Toplevel) on top of the main client window.
        # Create object of type Login_gui. We call constructor with 3 parameters:
        # 1st parameter: ??? add comment here
        # 2nd parameter: ??? add comment here
        # 3d parameter: ??? add comment here
        self.login_gui = Login_gui(self.window, self.on_login, self.on_register)

    # Callback function called from "Login" window
    def on_login(self, data):
        self.send_login_or_reg_data(data)

        # ??? add comment here
        self.message_var.set(data)

    # Callback function called from "Login" window
    def on_register(self, data):
        self.send_login_or_reg_data(data)

        # ??? add comment here
        self.message_var.set(data)

    def send_login_or_reg_data(self, data):
        # ??? add comment here
        if self.client_bl is None or self.connect_button.cget("text") == "Connect":
            messagebox.showwarning("Not connected", "Connect to the server first.")
            return

        # ??? add comment here
        txt = self.send_and_receive(data)
        if txt is None:
            return

        # ??? add comment here
        self.response_var.set(txt)

# Main function
def main():
    # Create new window
    new_window = Tk()

    # Disable Resize
    new_window.resizable(False, False)

    # Set everything else
    Client_gui(new_window)


# Entry Point
if __name__ == "__main__":
    main()
