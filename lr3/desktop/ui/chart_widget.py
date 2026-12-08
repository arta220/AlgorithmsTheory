import tkinter as tk
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ChartWidget:
    def __init__(self, parent):
        self.frame = tk.Frame(parent)
        self.figure = Figure(figsize=(4, 3), dpi=80)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

    def update(self, stats):
        self.ax.clear()
        if stats:
            actions = list(stats.keys())
            counts = list(stats.values())
            self.ax.bar(actions, counts, color='skyblue')
            self.ax.set_title('активность')
            self.ax.set_ylabel('количество')
        else:
            self.ax.text(
                0.5, 0.5, 'нет данных',
                ha='center', va='center',
                transform=self.ax.transAxes
            )
        self.figure.tight_layout()
        self.canvas.draw()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def grid(self, **kwargs):
        self.frame.grid(**kwargs)