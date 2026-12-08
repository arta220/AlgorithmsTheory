
import tkinter as tk
from tkinter import ttk, messagebox
import re
from services import CredentialsService, ActivityService
from exceptions import DesktopBaseException
from ui.chart_widget import ChartWidget
from ui.help_dialog import HelpDialog


class MainWindow:
    def __init__(self, parent, on_close=None):
        self.window = tk.Toplevel(parent)
        self.window.title('менеджер учётных данных')
        self.window.geometry('900x650')
        self.window.minsize(750, 600)
        self.window.protocol('WM_DELETE_WINDOW', self._on_close)
        self.on_close = on_close

        self.selected_id = None
        self._build_menu()
        self._build_ui()
        self._refresh()

    def _build_menu(self):
        menubar = tk.Menu(self.window)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label='выход', command=self._on_close)
        menubar.add_cascade(label='файл', menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label='о программе', command=self._show_help)
        menubar.add_cascade(label='справка', menu=help_menu)

        self.window.config(menu=menubar)

    def _build_ui(self):
        # настройка сетки главного окна
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=3)
        self.window.rowconfigure(2, weight=2)

        # таблица записей
        columns = ('id', 'website', 'login', 'password')
        self.tree = ttk.Treeview(
            self.window, columns=columns, show='headings', height=10
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor='center')

        self.tree.grid(
            row=0, column=0,
            padx=10, pady=10, sticky='nsew'
        )
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

        # форма ввода данных
        form = tk.LabelFrame(self.window, text='данные учётной записи')
        form.grid(
            row=1, column=0,
            padx=10, pady=5, sticky='ew'
        )

        # настройка растягивания полей ввода
        for col in (1, 3, 5):
            form.columnconfigure(col, weight=1)

        # поле ресурса
        tk.Label(form, text='ресурс:').grid(
            row=0, column=0, padx=5, pady=8, sticky='e'
        )
        self.website_var = tk.StringVar()
        tk.Entry(form, textvariable=self.website_var).grid(
            row=0, column=1, padx=5, pady=8, sticky='ew'
        )

        # поле логина
        tk.Label(form, text='login:').grid(
            row=0, column=2, padx=5, pady=8, sticky='e'
        )
        self.login_var = tk.StringVar()
        tk.Entry(form, textvariable=self.login_var).grid(
            row=0, column=3, padx=5, pady=8, sticky='ew'
        )

        # поле пароля
        tk.Label(form, text='password:').grid(
            row=0, column=4, padx=5, pady=8, sticky='e'
        )
        self.password_var = tk.StringVar()
        tk.Entry(form, textvariable=self.password_var).grid(
            row=0, column=5, padx=5, pady=8, sticky='ew'
        )

        # кнопки управления записями
        buttons_frame = tk.Frame(form)
        buttons_frame.grid(
            row=1, column=0, columnspan=6,
            pady=8
        )

        tk.Button(
            buttons_frame, text='добавить',
            width=12, command=self._add
        ).pack(side='left', padx=5)

        tk.Button(
            buttons_frame, text='обновить',
            width=12, command=self._update
        ).pack(side='left', padx=5)

        tk.Button(
            buttons_frame, text='удалить',
            width=12, command=self._delete
        ).pack(side='left', padx=5)

        # график активности
        self.chart = ChartWidget(self.window)
        self.chart.grid(
            row=2, column=0,
            padx=10, pady=10, sticky='nsew'
        )

        # лог активности
        log_frame = tk.LabelFrame(
            self.window, text='лог активности'
        )
        log_frame.grid(
            row=3, column=0,
            padx=10, pady=10, sticky='nsew'
        )

        self.window.rowconfigure(3, weight=1)

        self.log_text = tk.Text(
            log_frame, height=8, state='disabled'
        )
        self.log_text.pack(
            fill='both', expand=True, padx=5, pady=5
        )

    def _show_help(self):
        HelpDialog(self.window)

    def _on_select(self, event):
        # получение выбранной записи из таблицы
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], 'values')
        self.selected_id = int(values[0])
        self.website_var.set(values[1])
        self.login_var.set(values[2])
        self.password_var.set(values[3])

    def _refresh(self):
        # обновление таблицы записей
        for item in self.tree.get_children():
            self.tree.delete(item)

        for r in CredentialsService.get_all():
            self.tree.insert(
                '', 'end',
                values=(r.id, r.website, r.login, r.password)
            )

        # обновление лога активности
        self.log_text.config(state='normal')
        self.log_text.delete('1.0', 'end')

        for log in ActivityService.get_logs():
            time_str = log.time.strftime('%H:%M:%S')
            self.log_text.insert(
                'end',
                f'{time_str}  {log.action}  id={log.record_id}\n'
            )

        self.log_text.config(state='disabled')

        # обновление графика статистики
        self.chart.update(ActivityService.get_statistics())

    def _clear_form(self):
        # очистка полей ввода
        self.website_var.set('')
        self.login_var.set('')
        self.password_var.set('')
        self.selected_id = None

        # снятие выделения с таблицы
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def _validate_url(self):
        # проверка соответствия ресурса формату URL
        url = self.website_var.get().strip()

        # разрешение пустого поля
        if not url:
            return True

        pattern = (
            r'^https?://'
            r'(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}'
            r'(?::[0-9]{1,5})?'
            r'(?:/[^\s]*)?$'
        )

        if not re.fullmatch(pattern, url):
            messagebox.showwarning(
                'неверный URL',
                'введите корректный адрес ресурса, '
                'начинающийся с http:// или https://'
            )
            return False

        return True

    def _add(self):
        # проверка URL перед добавлением записи
        if not self._validate_url():
            return

        try:
            # добавление новой записи
            record_id = CredentialsService.add(
                self.website_var.get().strip(),
                self.login_var.get(),
                self.password_var.get()
            )

            ActivityService.log('ADD', record_id)
            self._clear_form()
            self._refresh()

        except DesktopBaseException as e:
            messagebox.showerror('ошибка', str(e))
        except Exception as e:
            messagebox.showerror(
                'ошибка', f'непредвиденная ошибка: {e}'
            )

    def _update(self):
        # проверка выбора записи
        if self.selected_id is None:
            messagebox.showwarning(
                'внимание', 'выберите запись в таблице'
            )
            return

        # проверка URL перед обновлением записи
        if not self._validate_url():
            return

        try:
            # обновление выбранной записи
            CredentialsService.update(
                self.selected_id,
                self.website_var.get().strip(),
                self.login_var.get(),
                self.password_var.get()
            )

            ActivityService.log('UPDATE', self.selected_id)
            self._refresh()

        except DesktopBaseException as e:
            messagebox.showerror('ошибка', str(e))
        except Exception as e:
            messagebox.showerror(
                'ошибка', f'непредвиденная ошибка: {e}'
            )

    def _delete(self):
        # проверка выбора записи
        if self.selected_id is None:
            messagebox.showwarning(
                'внимание', 'выберите запись в таблице'
            )
            return

        try:
            # удаление выбранной записи
            CredentialsService.delete(self.selected_id)
            ActivityService.log('DELETE', self.selected_id)
            self._clear_form()
            self._refresh()

        except DesktopBaseException as e:
            messagebox.showerror('ошибка', str(e))
        except Exception as e:
            messagebox.showerror(
                'ошибка', f'непредвиденная ошибка: {e}'
            )

    def _on_close(self):
        # закрытие окна
        self.window.destroy()

        if self.on_close:
            self.on_close()
