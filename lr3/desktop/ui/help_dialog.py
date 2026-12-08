import tkinter as tk


HELP_TEXT = (
    "менеджер учётных данных\n\n"
    "crud-операции с записями (website, login, password).\n"
    "логирование действий и график активности.\n"
    "веб-версия на django, десктоп — на tkinter.\n"
    "обе версии работают с общей postgresql бд."
)


class HelpDialog:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title('о программе')
        self.win.geometry('420x220')
        self.win.resizable(False, False)

        tk.Label(
            self.win,
            text=HELP_TEXT,
            justify='left',
            padx=15,
            pady=15,
            anchor='w'
        ).pack(fill='both', expand=True)

        tk.Button(
            self.win,
            text='закрыть',
            command=self.win.destroy,
            width=12
        ).pack(pady=(0, 10))