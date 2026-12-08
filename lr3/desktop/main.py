import tkinter as tk
from tkinter import messagebox
from services.db import wait_for_db
from exceptions import DesktopBaseException
from ui.menu_screen import MenuScreen


def main():
    try:
        wait_for_db()
    except DesktopBaseException as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror('ошибка', str(error))
        return
    MenuScreen().run()


if __name__ == '__main__':
    main()