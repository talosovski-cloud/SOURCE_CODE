import tkinter as tk
from tkinter import *
from tkinter import messagebox

BTN_IMAGE = "Images/GUI_button.png"
BG_IMAGE = "Images/GUI_BG.png"
FONT = "Calibri"
FONT_BUTTON = (FONT,14)

class Login_gui:

    def __init__(self, parent_wnd, callback_fn_login, callback_fn_reg):

        # set parent window
        self._parent_wnd = parent_wnd
        self._this_wnd = tk.Toplevel(parent_wnd)
        self._this_wnd.title("Login")

        self._canvas = None
        self._img_bg = None
        self._img_btn = None

        self._entry_login = None
        self._entry_pw = None

        self._btn_register = None
        self._btn_login = None

        # data for the registration
        self._login = ''
        self._pw = ''

        self.callback_login = callback_fn_login
        self.callback_register = callback_fn_reg

        self.create_ui()

    def create_ui(self):
        # Load bg image
        self._img_bg = PhotoImage(file=BG_IMAGE)
        img_width = self._img_bg.width()
        img_height = self._img_bg.height()

        # Set size of the application window = image size
        self._this_wnd.geometry(f'{int(img_width*0.6)}x{int(img_height*0.6)}')
        self._this_wnd.resizable(False, False)

        # Create a canvas to cover the entire window
        self._canvas = tk.Canvas(self._this_wnd, width=img_width, height=img_height)
        self._canvas.pack(fill='both', expand=True)
        self._canvas.create_image(0, 0, anchor="nw", image=self._img_bg)

        self._canvas.create_text(30, 40, text='Login:', font=FONT_BUTTON, fill='#000000', anchor='w')
        self._canvas.create_text(30, 120, text='Password:', font=FONT_BUTTON, fill='#000000', anchor='w')

        # Create Entry boxes
        self._entry_login = tk.Entry(self._canvas, font=FONT_BUTTON, fg='#808080')
        self._entry_login.insert(0,'')
        self._entry_login.place(x=30,y=60)

        self._entry_pw = tk.Entry(self._canvas, font=FONT_BUTTON, fg='#808080')
        self._entry_pw.insert(0, '')
        self._entry_pw.place(x=30, y=140)

        # Load button image
        self._img_btn = PhotoImage(file=BTN_IMAGE)
        img_btn_w = self._img_btn.width()
        img_btn_h = self._img_btn.height()

        # Create button Register
        self._btn_register = tk.Button(self._canvas, text="Register", font=FONT_BUTTON, fg="#c0c0c0", compound="center",
                                       width=img_btn_w, height=img_btn_h, image=self._img_btn, bd=0,
                                       command=self.on_click_register)
        self._btn_register.place(x=330,y=30)

        # Create button Login
        self._btn_login = tk.Button(self._canvas, text="Login", font=FONT_BUTTON, fg="#c0c0c0", compound="center",
                                       width=img_btn_w, height=img_btn_h, image=self._img_btn, bd=0,
                                       command=self.on_click_login)
        self._btn_login.place(x=330, y=100)

    def run(self):
        self._this_wnd.mainloop()

    def check_input(self):
        """Return True if login and password are not empty and have no spaces"""
        if self._login == "" or self._pw == "" or " " in self._login or " " in self._pw:
            messagebox.showwarning("Wrong input",
                                   "Login and password must not be empty and must not contain spaces.",
                                   parent=self._this_wnd)
            return False
        return True

    def on_click_register(self):
        self._login = self._entry_login.get()
        self._pw = self._entry_pw.get()
        if not self.check_input():
            return
        data = "REGISTER " + self._login + " " + self._pw

        if self.callback_register:
            self.callback_register(data)

    def on_click_login(self):
        self._login = self._entry_login.get()
        self._pw = self._entry_pw.get()
        if not self.check_input():
            return
        data = "LOGIN " +self._login + " " + self._pw

        if self.callback_login:
            self.callback_login(data)


def main():
    # Create new window
    new_window = Tk()

    # Disable Resize
    new_window.resizable(False, False)

    wnd = Login_gui(None,None, None)
    wnd.run()


if __name__ == "__main__":
    main()



