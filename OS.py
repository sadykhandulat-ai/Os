import json
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog


THEMES = {
    "Фиолетовый": "#10182d",
    "Океан": "#123548",
    "Закат": "#3d2438",
    "Лес": "#17352e",
    "Ночь": "#111527",
}


class SaDu:
    def __init__(self, root):
        self.root = root
        self.root.title("SaDu")
        self.root.geometry("1180x760")
        self.root.minsize(820, 560)
        self.root.configure(bg="#10182d")

        self.canvas = tk.Canvas(root, bg="#10182d", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.redraw)
        self.root.bind_all("<Super_L>", self.toggle_start)
        self.root.bind_all("<Escape>", self.close_start_menu)

        self.widgets = []
        self.windows = []
        self.wallpaper_name = "Фиолетовый"
        self.wallpaper_path = None
        self.start_open = False
        self.drag_state = None
        self.wallpaper_image = None
        self.wallpaper_image_path = None
        self.state_dir = os.path.join(os.path.expanduser("~"), "Documents", "SaDu")
        os.makedirs(self.state_dir, exist_ok=True)
        self.state_file = os.path.join(self.state_dir, "data.json")
        self.load_state()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.redraw()
        self.update_clock()

    def load_state(self):
        if not os.path.isfile(self.state_file):
            return
        try:
            with open(self.state_file, "r", encoding="utf-8") as file:
                state = json.load(file)
            self.widgets = state.get("widgets", [])
            self.wallpaper_name = state.get("wallpaper_name", "Фиолетовый")
            path = state.get("wallpaper_path")
            if path and os.path.isfile(path):
                self.wallpaper_path = path
        except (OSError, json.JSONDecodeError):
            pass

    def save_state(self):
        state = {
            "widgets": self.widgets,
            "wallpaper_name": self.wallpaper_name,
            "wallpaper_path": self.wallpaper_path,
        }
        try:
            with open(self.state_file, "w", encoding="utf-8") as file:
                json.dump(state, file, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror("SaDu", f"Не удалось сохранить данные:\n{error}", parent=self.root)

    def close(self):
        self.save_state()
        for window in list(self.windows):
            window.destroy()
        self.root.destroy()

    def redraw(self, _event=None):
        self.canvas.delete("all")
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())

        background = THEMES.get(self.wallpaper_name, THEMES["Фиолетовый"])
        if self.wallpaper_path:
            try:
                if self.wallpaper_image is None or self.wallpaper_image_path != self.wallpaper_path:
                    image = tk.PhotoImage(file=self.wallpaper_path)
                    while image.width() > width * 2 or image.height() > height * 2:
                        image = image.subsample(2, 2)
                    self.wallpaper_image = image
                    self.wallpaper_image_path = self.wallpaper_path
                image = self.wallpaper_image
                for y in range(-height, height * 2, height):
                    for x in range(-width, width * 2, width):
                        self.canvas.create_image(x, y, image=image, anchor="nw")
            except tk.TclError:
                self.wallpaper_path = None
                self.wallpaper_image = None
                self.wallpaper_image_path = None
                self.canvas.configure(bg=background)
        else:
            self.canvas.configure(bg=background)

        self.draw_bar(width)
        self.draw_desktop_icons()
        self.draw_widgets()
        self.draw_dock(width, height)
        if self.start_open:
            self.draw_start_menu(width, height)

    def draw_bar(self, width):
        self.canvas.create_rectangle(10, 8, width - 10, 44, fill="#151d32", outline="#303a56")
        self.canvas.create_text(28, 26, text="●", fill="#8e7cf5", font=("Segoe UI", 10))
        self.canvas.create_text(56, 26, text="SaDu", fill="#ffffff", anchor="w", font=("Segoe UI", 12, "bold"))

        labels = ("Приложения", "Файлы", "Настройки")
        for index, label in enumerate(labels):
            item = self.canvas.create_text(
                150 + index * 100, 26, text=label, fill="#bcc8df",
                anchor="w", font=("Segoe UI", 9),
            )
            if index == 0:
                self.canvas.tag_bind(item, "<Button-1>", lambda _e: self.toggle_apps())
            elif index == 1:
                self.canvas.tag_bind(item, "<Button-1>", lambda _e: self.open_files())
            else:
                self.canvas.tag_bind(item, "<Button-1>", lambda _e: self.open_settings())

        self.canvas.create_text(
            width - 24, 26, text=time.strftime("%d %b  •  %H:%M"),
            fill="#f1f5f9", anchor="e", font=("Segoe UI", 9),
            tags=("top-clock",),
        )

    def draw_desktop_icons(self):
        apps = (
            ("▦", "Проводник", "#5188f7", "Файлы"),
            ("✉", "Почта", "#ef7187", "Почта"),
            ("♫", "Музыка", "#efaa50", "Музыка"),
            ("⚙", "Настройки", "#718198", "Настройки"),
        )
        for index, (glyph, label, color, app) in enumerate(apps):
            x = 42
            y = 78 + index * 92
            tag = f"desktop-{index}"
            self.canvas.create_oval(x - 5, y - 5, x + 51, y + 51, fill=color, outline="", tags=(tag,))
            icon = self.canvas.create_text(
                x + 23, y + 23, text=glyph, fill="white",
                font=("Segoe UI Symbol", 20, "bold"), tags=(tag,),
            )
            name = self.canvas.create_text(
                x + 23, y + 63, text=label, fill="#ffffff",
                font=("Segoe UI", 9, "bold"), tags=(f"name-{index}",),
            )
            self.canvas.tag_bind(tag, "<Enter>", lambda _e, i=index, n=label: self.desktop_hover(i, n, True))
            self.canvas.tag_bind(tag, "<Leave>", lambda _e, i=index, n=label: self.desktop_hover(i, n, False))
            self.canvas.tag_bind(tag, "<Button-1>", lambda _e, name=app: self.launch(name))
            self.canvas.tag_bind(icon, "<Enter>", lambda _e, i=index, n=label: self.desktop_hover(i, n, True))
            self.canvas.tag_bind(icon, "<Leave>", lambda _e, i=index, n=label: self.desktop_hover(i, n, False))
            self.canvas.tag_bind(name, "<Enter>", lambda _e, i=index, n=label: self.desktop_hover(i, n, True))
            self.canvas.tag_bind(name, "<Leave>", lambda _e, i=index, n=label: self.desktop_hover(i, n, False))

    def desktop_hover(self, index, name, active):
        icon = self.canvas.find_withtag(f"desktop-{index}")
        if icon:
            glyph_items = [
                item for item in icon
                if self.canvas.type(item) == "text"
            ]
            if glyph_items:
                self.canvas.itemconfigure(glyph_items[0], font=("Segoe UI Symbol", 24 if active else 20, "bold"))

        self.canvas.delete("desktop-tooltip")
        if active:
            y = 78 + index * 92
            self.canvas.create_rectangle(88, y - 18, 188, y + 10, fill="#151d32", outline="#44506b", tags=("desktop-tooltip",))
            self.canvas.create_text(138, y - 4, text=name, fill="#ffffff", font=("Segoe UI", 9, "bold"), tags=("desktop-tooltip",))

    def draw_dock(self, width, height):
        apps = (
            ("◉", "Обзор", "#776af0"),
            ("▦", "Файлы", "#438af4"),
            ("✉", "Почта", "#ef7187"),
            ("♫", "Музыка", "#efaa50"),
            ("⚙", "Настройки", "#718198"),
        )
        y0 = height - 48
        self.canvas.create_rectangle(0, y0, width, height, fill="#11182c", outline="#303a56")
        self.canvas.create_rectangle(12, y0 + 7, 85, height - 7, fill="#263250", outline="")
        start = self.canvas.create_text(
            48, y0 + 24, text="⊞  Пуск", fill="white",
            font=("Segoe UI", 10, "bold"), tags=("start-button",),
        )
        self.canvas.tag_bind(start, "<Button-1>", self.toggle_start)
        self.canvas.tag_bind(start, "<Enter>", lambda _e: self.canvas.itemconfigure(start, fill="#b9c9ff"))
        self.canvas.tag_bind(start, "<Leave>", lambda _e: self.canvas.itemconfigure(start, fill="white"))

        search_x = 98
        self.canvas.create_rectangle(search_x, y0 + 7, search_x + 175, height - 7, fill="#202a42", outline="")
        search = self.canvas.create_text(
            search_x + 12, y0 + 24, text="⌕  Поиск", fill="#b7c1d5",
            anchor="w", font=("Segoe UI", 9), tags=("taskbar-search",),
        )
        self.canvas.tag_bind(search, "<Button-1>", lambda _e: self.show_search())

        dock_width = len(apps) * 62
        x0 = max(search_x + 190, (width - dock_width) / 2)
        for index, (glyph, name, color) in enumerate(apps):
            x = x0 + 28 + index * 62
            y = y0 + 24
            tag = f"dock-{index}"
            self.canvas.create_oval(x - 18, y - 18, x + 18, y + 18, fill=color, outline="")
            item = self.canvas.create_text(
                x, y, text=glyph, fill="white",
                font=("Segoe UI Symbol", 16, "bold"), tags=(tag,),
            )
            self.canvas.tag_bind(tag, "<Enter>", lambda _e, i=index, n=name: self.dock_hover(i, n, True))
            self.canvas.tag_bind(tag, "<Leave>", lambda _e, i=index, n=name: self.dock_hover(i, n, False))
            self.canvas.tag_bind(tag, "<Button-1>", lambda _e, app=name: self.launch(app))

        for index, window in enumerate(self.windows):
            if not window.winfo_exists():
                continue
            label = window.title()
            x = x0 + 28 + len(apps) * 62 + index * 118
            if x + 110 > width - 95:
                break
            tag = f"task-window-{index}"
            item = self.canvas.create_text(
                x, y0 + 24, text=label[:14], fill="#dce5f7",
                anchor="w", font=("Segoe UI", 9), tags=(tag,),
            )
            self.canvas.tag_bind(item, "<Button-1>", lambda _e, win=window: self.focus_window(win))

        self.canvas.create_text(
            width - 20, y0 + 24, text=time.strftime("%H:%M"),
            fill="#f1f5f9", anchor="e", font=("Segoe UI", 9),
        )

    def dock_hover(self, index, name, active):
        item = self.canvas.find_withtag(f"dock-{index}")
        if item:
            text_items = [value for value in item if self.canvas.type(value) == "text"]
            if text_items:
                self.canvas.itemconfigure(text_items[0], font=("Segoe UI Symbol", 20 if active else 16, "bold"))

        self.canvas.delete("dock-tooltip")
        if active:
            width = max(1, self.canvas.winfo_width())
            dock_width = 5 * 62
            x = max(98 + 190, (width - dock_width) / 2) + 28 + index * 62
            y = self.canvas.winfo_height() - 70
            self.canvas.create_rectangle(x - 42, y - 14, x + 42, y + 14, fill="#151d32", outline="#44506b", tags=("dock-tooltip",))
            self.canvas.create_text(x, y, text=name, fill="#ffffff", font=("Segoe UI", 9, "bold"), tags=("dock-tooltip",))

    def toggle_apps(self):
        self.toggle_start()

    def toggle_start(self, _event=None):
        self.start_open = not self.start_open
        self.redraw()
        return "break"

    def close_start_menu(self, _event=None):
        if self.start_open:
            self.start_open = False
            self.redraw()
            return "break"

    def draw_start_menu(self, width, height):
        menu_width = 330
        menu_height = 350
        x1 = 12
        y1 = max(54, height - menu_height - 58)
        self.canvas.create_rectangle(
            x1, y1, x1 + menu_width, y1 + menu_height,
            fill="#182239", outline="#45516d", width=1, tags=("start-menu",),
        )
        self.canvas.create_text(
            x1 + 20, y1 + 25, text="SaDu", fill="#ffffff",
            anchor="w", font=("Segoe UI", 16, "bold"), tags=("start-menu",),
        )
        self.canvas.create_text(
            x1 + 20, y1 + 57, text="Закреплённые приложения",
            fill="#aebbd2", anchor="w", font=("Segoe UI", 9, "bold"), tags=("start-menu",),
        )

        apps = (
            ("▦", "Проводник", "Файлы", "#5188f7"),
            ("✉", "Почта", "Почта", "#ef7187"),
            ("♫", "Музыка", "Музыка", "#efaa50"),
            ("⚙", "Настройки", "Настройки", "#718198"),
        )
        for index, (glyph, label, app, color) in enumerate(apps):
            x = x1 + 30 + (index % 2) * 145
            y = y1 + 112 + (index // 2) * 72
            self.canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=color, outline="", tags=("start-menu",))
            self.canvas.create_text(x, y, text=glyph, fill="white", font=("Segoe UI Symbol", 13, "bold"), tags=("start-menu",))
            item = self.canvas.create_text(
                x + 25, y, text=label, fill="#ffffff", anchor="w",
                font=("Segoe UI", 9), tags=("start-menu",),
            )
            self.canvas.tag_bind(item, "<Button-1>", lambda _e, name=app: self.launch_from_start(name))

        search = self.canvas.create_text(
            x1 + 20, y1 + 270, text="⌕  Поиск приложений",
            fill="#c7d2e7", anchor="w", font=("Segoe UI", 9), tags=("start-menu",),
        )
        self.canvas.tag_bind(search, "<Button-1>", lambda _e: self.show_search())
        power = self.canvas.create_text(
            x1 + 20, y1 + 320, text="⏻  Завершить работу",
            fill="#e6ebf4", anchor="w", font=("Segoe UI", 9), tags=("start-menu",),
        )
        self.canvas.tag_bind(power, "<Button-1>", lambda _e: self.close())

    def launch_from_start(self, name):
        self.start_open = False
        self.redraw()
        self.launch(name)

    def show_search(self):
        query = simpledialog.askstring("Поиск SaDu", "Найти приложение:", parent=self.root)
        if not query:
            return
        apps = {
            "проводник": "Файлы",
            "файлы": "Файлы",
            "почта": "Почта",
            "музыка": "Музыка",
            "настройки": "Настройки",
            "обзор": "Обзор",
        }
        name = apps.get(query.strip().casefold())
        if name:
            self.launch(name)
        else:
            messagebox.showinfo("Поиск SaDu", f"Приложение «{query}» не найдено.", parent=self.root)

    def draw_widgets(self):
        for widget in self.widgets:
            x = widget["x"]
            y = widget["y"]
            width = widget.get("w", 220)
            height = widget.get("h", 140)
            tag = f"widget-{widget['id']}"
            self.canvas.create_rectangle(
                x, y, x + width, y + height,
                fill="#f7f9ff", outline="#ffffff", tags=(tag,),
            )
            self.canvas.create_text(
                x + 18, y + 20, text=widget["title"], fill="#71809a",
                anchor="w", font=("Segoe UI", 8, "bold"), tags=(tag,),
            )

            if widget["type"] == "clock":
                self.canvas.create_text(
                    x + width / 2, y + 82, text=time.strftime("%H:%M:%S"),
                    fill="#17233c", font=("Segoe UI", 28, "bold"),
                    tags=(tag, f"clock-time-{widget['id']}"),
                )
                self.canvas.create_text(
                    x + width / 2, y + 118, text=time.strftime("%A, %d %B"),
                    fill="#71809a", font=("Segoe UI", 9),
                    tags=(tag, f"clock-date-{widget['id']}"),
                )
            elif widget["type"] == "weather":
                self.canvas.create_text(x + 30, y + 78, text="☀", fill="#f1a83a", font=("Segoe UI Symbol", 31), tags=(tag,))
                self.canvas.create_text(x + 78, y + 72, text="22°", fill="#17233c", anchor="w", font=("Segoe UI", 26, "bold"), tags=(tag,))
                self.canvas.create_text(x + 18, y + 118, text="Ясно  •  Прекрасный день", fill="#71809a", anchor="w", font=("Segoe UI", 9), tags=(tag,))
            elif widget["type"] == "note":
                self.canvas.create_text(
                    x + 18, y + 52, text=widget.get("text", "Дважды щёлкните,\nчтобы написать"),
                    fill="#334155", anchor="nw", width=width - 36,
                    font=("Segoe UI", 10), tags=(tag,),
                )
                self.canvas.tag_bind(tag, "<Double-Button-1>", lambda _e, item=widget: self.edit_note(item))

            self.canvas.tag_bind(tag, "<ButtonPress-1>", lambda event, item=widget: self.begin_widget_drag(event, item))
            self.canvas.tag_bind(tag, "<B1-Motion>", lambda event, item=widget: self.drag_widget(event, item))
            self.canvas.tag_bind(tag, "<ButtonRelease-1>", lambda _event, item=widget: self.end_widget_drag(item))
            self.canvas.tag_bind(tag, "<Button-3>", lambda event, item=widget: self.show_widget_menu(event, item))

    def show_widget_menu(self, event, widget):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Удалить виджет", command=lambda: self.remove_widget(widget))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    def remove_widget(self, widget):
        if widget not in self.widgets:
            return
        self.widgets.remove(widget)
        for index, item in enumerate(self.widgets):
            item["id"] = index
        self.drag_state = None
        self.save_state()
        self.redraw()

    def begin_widget_drag(self, event, widget):
        self.drag_state = {
            "id": widget["id"],
            "mouse_x": self.canvas.canvasx(event.x),
            "mouse_y": self.canvas.canvasy(event.y),
            "widget_x": widget["x"],
            "widget_y": widget["y"],
        }
        self.canvas.tag_raise(f"widget-{widget['id']}")

    def drag_widget(self, event, widget):
        if not self.drag_state or self.drag_state["id"] != widget["id"]:
            return
        pointer_x = self.canvas.canvasx(event.x)
        pointer_y = self.canvas.canvasy(event.y)
        width = widget.get("w", 220)
        height = widget.get("h", 140)
        canvas_width = max(1, self.canvas.winfo_width())
        canvas_height = max(1, self.canvas.winfo_height())
        new_x = self.drag_state["widget_x"] + pointer_x - self.drag_state["mouse_x"]
        new_y = self.drag_state["widget_y"] + pointer_y - self.drag_state["mouse_y"]
        new_x = min(max(4, new_x), max(4, canvas_width - width - 4))
        new_y = min(max(54, new_y), max(54, canvas_height - 54 - height))
        dx = new_x - widget["x"]
        dy = new_y - widget["y"]
        if dx or dy:
            self.canvas.move(f"widget-{widget['id']}", dx, dy)
            widget["x"] = new_x
            widget["y"] = new_y

    def end_widget_drag(self, widget):
        if self.drag_state and self.drag_state["id"] == widget["id"]:
            self.drag_state = None
            self.save_state()

    def launch(self, name):
        if name == "Файлы":
            self.open_files()
        elif name == "Настройки":
            self.open_settings()
        else:
            messages = {
                "Обзор": ("Добро пожаловать в SaDu", "Рабочая среда готова."),
                "Почта": ("Почта", "Новых сообщений нет."),
                "Музыка": ("Музыка", "Музыкальная библиотека пуста."),
            }
            title, message = messages.get(name, (name, ""))
            self.open_window(title, message)

    def open_window(self, title, message):
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry("460x280")
        window.configure(bg="#f7f9ff")
        window.transient(self.root)

        header = tk.Frame(window, bg="#edf1f9", height=42)
        header.pack(fill="x")
        tk.Label(header, text="  ●  ●  ●", bg="#edf1f9", fg="#e07a81", font=("Segoe UI", 9)).pack(side="left", padx=10)
        close = tk.Label(header, text="Закрыть", bg="#edf1f9", fg="#64748b", cursor="hand2", font=("Segoe UI", 9))
        close.pack(side="right", padx=12)
        close.bind("<Button-1>", lambda _e: self.close_window(window))

        tk.Label(window, text=title, bg="#f7f9ff", fg="#18243e", font=("Segoe UI", 20, "bold")).pack(pady=(38, 10))
        tk.Label(window, text=message, bg="#f7f9ff", fg="#64748b").pack(padx=24)
        self.windows.append(window)
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(window))
        window.bind("<FocusIn>", lambda _event: self.redraw(), add="+")
        self.redraw()

    def close_window(self, window):
        if window in self.windows:
            self.windows.remove(window)
        window.destroy()
        self.redraw()

    def focus_window(self, window):
        if not window.winfo_exists():
            return
        window.deiconify()
        window.lift()
        window.focus_set()

    def open_files(self):
        path = filedialog.askopenfilename(title="Проводник SaDu", parent=self.root)
        if path:
            messagebox.showinfo("SaDu", f"Выбран файл:\n{path}", parent=self.root)

    def open_settings(self):
        window = tk.Toplevel(self.root)
        window.title("Настройки SaDu")
        window.geometry("520x390")
        window.configure(bg="#f4f6fb")
        window.transient(self.root)

        tk.Label(window, text="ОБОИ", bg="#f4f6fb", fg="#71809a", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=18, pady=(18, 8))
        themes = tk.Frame(window, bg="#f4f6fb")
        themes.pack(fill="x", padx=18)
        for name in THEMES:
            tk.Button(
                themes, text=name, command=lambda theme=name: self.apply_theme(theme),
                bg=THEMES[name], fg="white", activeforeground="white",
                relief="flat", padx=8, pady=7, cursor="hand2",
            ).pack(side="left", padx=(0, 7), pady=4)

        tk.Button(window, text="Загрузить обои...", command=self.choose_wallpaper, bg="#ffffff", fg="#334155", relief="flat", padx=12, pady=8).pack(anchor="w", padx=18, pady=12)

        tk.Label(window, text="ДАННЫЕ", bg="#f4f6fb", fg="#71809a", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=18, pady=(8, 8))
        actions = tk.Frame(window, bg="#f4f6fb")
        actions.pack(fill="x", padx=18)
        tk.Button(actions, text="Экспорт", command=self.export_data, bg="#5188f7", fg="white", relief="flat", padx=12, pady=8).pack(side="left", padx=(0, 8))
        tk.Button(actions, text="Импорт", command=self.import_data, bg="#ffffff", fg="#334155", relief="flat", padx=12, pady=8).pack(side="left")
        tk.Button(actions, text="Добавить виджет", command=self.show_widgets, bg="#ffffff", fg="#334155", relief="flat", padx=12, pady=8).pack(side="left", padx=8)

        tk.Label(window, text=f"Профиль: {self.state_file}", bg="#f4f6fb", fg="#94a3b8", font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(18, 0))
        self.windows.append(window)
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(window))
        window.bind("<FocusIn>", lambda _event: self.redraw(), add="+")
        self.redraw()

    def apply_theme(self, name):
        self.wallpaper_name = name
        self.wallpaper_path = None
        self.save_state()
        self.redraw()

    def choose_wallpaper(self):
        path = filedialog.askopenfilename(
            title="Выбрать обои",
            filetypes=[("Изображения", "*.png *.gif *.pgm *.ppm"), ("Все файлы", "*.*")],
            parent=self.root,
        )
        if not path:
            return
        try:
            test_image = tk.PhotoImage(file=path)
            self.wallpaper_path = path
            self.wallpaper_name = "Пользовательские"
            self.wallpaper_image = test_image
            self.wallpaper_image_path = path
            self.save_state()
            self.redraw()
        except tk.TclError:
            messagebox.showerror("SaDu", "Неподдерживаемый формат обоев.", parent=self.root)

    def show_widgets(self):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Часы", command=lambda: self.add_widget("clock"))
        menu.add_command(label="Погода", command=lambda: self.add_widget("weather"))
        menu.add_command(label="Заметка", command=lambda: self.add_widget("note"))
        menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())

    def add_widget(self, kind):
        index = len(self.widgets)
        names = {"clock": "Часы", "weather": "Погода", "note": "Заметки"}
        self.widgets.append({
            "type": kind,
            "title": names[kind],
            "x": 112 + (index % 3) * 235,
            "y": 255 + (index // 3) * 155,
            "id": index,
        })
        self.save_state()
        self.redraw()

    def edit_note(self, widget):
        text = simpledialog.askstring("Заметка", "Текст заметки:", initialvalue=widget.get("text", ""), parent=self.root)
        if text is not None:
            widget["text"] = text
            self.save_state()
            self.redraw()

    def export_data(self):
        path = filedialog.asksaveasfilename(
            title="Экспорт данных",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile="sadu-profile.json",
            parent=self.root,
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as file:
                    json.dump({"widgets": self.widgets, "wallpaper_name": self.wallpaper_name, "wallpaper_path": self.wallpaper_path}, file, ensure_ascii=False, indent=2)
                messagebox.showinfo("SaDu", "Данные экспортированы.", parent=self.root)
            except OSError as error:
                messagebox.showerror("SaDu", str(error), parent=self.root)

    def import_data(self):
        path = filedialog.askopenfilename(title="Импорт данных", filetypes=[("JSON", "*.json")], parent=self.root)
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as file:
                state = json.load(file)
            widgets = state.get("widgets")
            if not isinstance(widgets, list):
                raise ValueError("Неверный формат профиля")
            self.widgets = [
                widget for widget in widgets
                if isinstance(widget, dict) and widget.get("type") in ("clock", "weather", "note")
            ]
            for index, widget in enumerate(self.widgets):
                widget["id"] = index
                widget.setdefault("x", 112 + (index % 3) * 235)
                widget.setdefault("y", 255 + (index // 3) * 155)
            self.wallpaper_name = state.get("wallpaper_name", "Фиолетовый")
            imported_path = state.get("wallpaper_path")
            self.wallpaper_path = imported_path if imported_path and os.path.isfile(imported_path) else None
            self.wallpaper_image = None
            self.wallpaper_image_path = None
            self.save_state()
            self.redraw()
            messagebox.showinfo("SaDu", "Данные импортированы.", parent=self.root)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror("SaDu", f"Не удалось импортировать данные:\n{error}", parent=self.root)

    def update_clock(self):
        if not self.root.winfo_exists():
            return
        top_clock = self.canvas.find_withtag("top-clock")
        if top_clock:
            self.canvas.itemconfigure(top_clock[0], text=time.strftime("%d %b  •  %H:%M"))
        for widget in self.widgets:
            if widget["type"] == "clock":
                time_items = self.canvas.find_withtag(f"clock-time-{widget['id']}")
                date_items = self.canvas.find_withtag(f"clock-date-{widget['id']}")
                if time_items:
                    self.canvas.itemconfigure(time_items[0], text=time.strftime("%H:%M:%S"))
                if date_items:
                    self.canvas.itemconfigure(date_items[0], text=time.strftime("%A, %d %B"))
        self.root.after(1000, self.update_clock)


if __name__ == "__main__":
    root = tk.Tk()
    SaDu(root)
    root.mainloop()
