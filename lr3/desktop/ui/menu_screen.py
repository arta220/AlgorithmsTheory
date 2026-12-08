import os
import tkinter as tk
import webbrowser
from ui.main_window import MainWindow


WEB_URL = os.getenv('WEB_URL', 'http://localhost:8000')

class MenuScreen:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('менеджер учётных данных - меню')
        self.root.geometry('320x220')
        self.root.resizable(False, False)
        self._build()

    def _build(self):
        tk.Label(
            self.root,
            text='выберите версию приложения',
            font=('arial', 13, 'bold')
        ).pack(pady=15)

        tk.Button(
            self.root, text='веб-версия',
            width=22, command=self._open_web
        ).pack(pady=5)

        tk.Button(
            self.root, text='десктоп-версия',
            width=22, command=self._open_desktop
        ).pack(pady=5)

        tk.Button(
            self.root, text='выход',
            width=22, command=self.root.destroy
        ).pack(pady=5)

    def _open_web(self):
        # показываем окно со ссылкой
        win = tk.Toplevel(self.root)
        win.title('веб-версия')
        win.geometry('380x120')
        win.resizable(False, False)

        tk.Label(
            win,
            text='откройте веб-версию в браузере:',
            font=('arial', 11)
        ).pack(pady=10)

        link = tk.Label(
            win,
            text=WEB_URL,
            fg='blue',
            cursor='hand2',
            font=('arial', 11, 'underline')
        )
        link.pack()
        link.bind('<Button-1>', lambda e: webbrowser.open(WEB_URL))

        tk.Button(
            win, text='закрыть',
            command=win.destroy, width=10
        ).pack(pady=10)

    def _open_desktop(self):
        self.root.withdraw()
        MainWindow(self.root, on_close=self._on_main_close)

    def _on_main_close(self):
        self.root.deiconify()

    def run(self):
        self.root.mainloop()