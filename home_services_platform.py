import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "home_services.db"


def connect():
    return sqlite3.connect(DB_NAME)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS specialists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                phone TEXT NOT NULL,
                price INTEGER NOT NULL,
                rating REAL NOT NULL DEFAULT 5.0,
                description TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                specialist_id INTEGER NOT NULL,
                service_date TEXT NOT NULL,
                service_time TEXT NOT NULL,
                address TEXT NOT NULL,
                comment TEXT,
                status TEXT NOT NULL DEFAULT 'Новая',
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(specialist_id) REFERENCES specialists(id)
            )
        """)

        admin = db.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not admin:
            db.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                ("admin", hash_password("admin123"), "admin")
            )

        count = db.execute("SELECT COUNT(*) FROM specialists").fetchone()[0]
        if count == 0:
            specialists = [
                ("Александр Иванов", "Сантехник", "+7 700 111 22 33", 5000, 4.9,
                 "Установка смесителей, устранение протечек и ремонт труб."),
                ("Данияр Садыков", "Электрик", "+7 701 222 33 44", 6000, 4.8,
                 "Монтаж розеток, освещения и диагностика электропроводки."),
                ("Мария Петрова", "Уборка", "+7 702 333 44 55", 7000, 5.0,
                 "Генеральная и поддерживающая уборка квартир и домов."),
                ("Нурлан Ахметов", "Ремонт", "+7 705 444 55 66", 8000, 4.7,
                 "Мелкий бытовой ремонт, отделочные работы."),
                ("Ержан Ким", "Сборка мебели", "+7 707 555 66 77", 5500, 4.9,
                 "Сборка шкафов, кроватей, столов и другой мебели."),
                ("Алина Серикова", "Репетиторство", "+7 708 666 77 88", 4500, 5.0,
                 "Помощь школьникам по математике и английскому языку.")
            ]
            db.executemany("""
                INSERT INTO specialists(name,category,phone,price,rating,description)
                VALUES(?,?,?,?,?,?)
            """, specialists)


class HomeServicesApp:
    BG = "#f3f6fb"
    PRIMARY = "#2563eb"
    DARK = "#172554"

    def __init__(self, root):
        self.root = root
        self.root.title("Удобный мастер — бытовые услуги")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg=self.BG)
        self.user = None
        self.selected_specialist = None
        self.setup_style()
        self.show_login()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=30, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("TCombobox", padding=6)

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, font=("Arial", 23, "bold"),
                 bg=self.BG, fg=self.DARK).pack(anchor="w", pady=(0, 5))
        if subtitle:
            tk.Label(parent, text=subtitle, font=("Arial", 10),
                     bg=self.BG, fg="#64748b").pack(anchor="w", pady=(0, 18))

    def make_button(self, parent, text, command, color=None):
        return tk.Button(parent, text=text, command=command,
                         bg=color or self.PRIMARY, fg="white",
                         activebackground="#1d4ed8", activeforeground="white",
                         relief="flat", cursor="hand2", font=("Arial", 10, "bold"),
                         padx=13, pady=8)

    def show_login(self):
        self.clear()
        wrapper = tk.Frame(self.root, bg=self.BG)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(wrapper, text="УДОБНЫЙ МАСТЕР", font=("Arial", 25, "bold"),
                 fg=self.PRIMARY, bg=self.BG).pack(pady=(0, 5))
        tk.Label(wrapper, text="Найдите специалиста для любых бытовых задач",
                 font=("Arial", 11), fg="#64748b", bg=self.BG).pack(pady=(0, 20))

        card = tk.Frame(wrapper, bg="white", padx=30, pady=25,
                        highlightbackground="#dbe3ef", highlightthickness=1)
        card.pack()
        tk.Label(card, text="Вход в систему", font=("Arial", 17, "bold"),
                 bg="white", fg=self.DARK).pack(anchor="w", pady=(0, 15))

        tk.Label(card, text="Логин", bg="white").pack(anchor="w")
        username = tk.Entry(card, width=36, font=("Arial", 11))
        username.pack(pady=(4, 12), ipady=6)
        tk.Label(card, text="Пароль", bg="white").pack(anchor="w")
        password = tk.Entry(card, width=36, show="*", font=("Arial", 11))
        password.pack(pady=(4, 16), ipady=6)

        def login():
            name = username.get().strip()
            pwd = password.get()
            if not name or not pwd:
                messagebox.showwarning("Проверка", "Заполните логин и пароль.")
                return
            with connect() as db:
                row = db.execute(
                    "SELECT id,username,role FROM users WHERE username=? AND password=?",
                    (name, hash_password(pwd))
                ).fetchone()
            if row:
                self.user = {"id": row[0], "username": row[1], "role": row[2]}
                self.show_main()
            else:
                messagebox.showerror("Ошибка входа", "Неверный логин или пароль.")

        self.make_button(card, "Войти", login).pack(fill="x")
        tk.Button(card, text="Создать аккаунт", command=self.show_register,
                  bg="white", fg=self.PRIMARY, relief="flat",
                  cursor="hand2").pack(pady=(10, 0))
        tk.Label(wrapper, text="Демо-администратор: admin / admin123",
                 bg=self.BG, fg="#64748b", font=("Arial", 9)).pack(pady=15)

        password.bind("<Return>", lambda event: login())
        username.focus_set()

    def show_register(self):
        self.clear()
        wrapper = tk.Frame(self.root, bg=self.BG)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")
        card = tk.Frame(wrapper, bg="white", padx=30, pady=25)
        card.pack()
        tk.Label(card, text="Регистрация", font=("Arial", 21, "bold"),
                 bg="white", fg=self.DARK).pack(pady=(0, 15))

        entries = {}
        for label, key, secret in [
            ("Придумайте логин", "username", False),
            ("Придумайте пароль", "password", True),
            ("Повторите пароль", "confirm", True)
        ]:
            tk.Label(card, text=label, bg="white").pack(anchor="w")
            entry = tk.Entry(card, width=35, show="*" if secret else "")
            entry.pack(pady=(4, 12), ipady=5)
            entries[key] = entry

        def register():
            name = entries["username"].get().strip()
            pwd = entries["password"].get()
            confirm = entries["confirm"].get()
            if not name or not pwd or not confirm:
                messagebox.showwarning("Проверка", "Заполните все поля.")
                return
            if len(pwd) < 4:
                messagebox.showwarning("Пароль", "Пароль должен содержать минимум 4 символа.")
                return
            if pwd != confirm:
                messagebox.showerror("Ошибка", "Пароли не совпадают.")
                return
            try:
                with connect() as db:
                    db.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",
                               (name, hash_password(pwd), "user"))
                messagebox.showinfo("Готово", "Аккаунт успешно создан.")
                self.show_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("Ошибка", "Такой логин уже существует.")

        self.make_button(card, "Зарегистрироваться", register).pack(fill="x")
        tk.Button(card, text="Назад ко входу", command=self.show_login,
                  bg="white", fg=self.PRIMARY, relief="flat").pack(pady=(10, 0))

    def show_main(self):
        self.clear()
        top = tk.Frame(self.root, bg=self.DARK, padx=18, pady=13)
        top.pack(fill="x")
        tk.Label(top, text="УДОБНЫЙ МАСТЕР", bg=self.DARK, fg="white",
                 font=("Arial", 17, "bold")).pack(side="left")
        tk.Label(top, text=f"Пользователь: {self.user['username']}",
                 bg=self.DARK, fg="#dbeafe", font=("Arial", 10)).pack(side="right", padx=12)
        self.make_button(top, "Выйти", self.logout, "#475569").pack(side="right")

        nav = tk.Frame(self.root, bg="white", padx=12, pady=10)
        nav.pack(fill="x")
        self.make_button(nav, "Каталог специалистов", self.show_catalog).pack(side="left", padx=4)
        self.make_button(nav, "Мои заказы", self.show_my_orders, "#0f766e").pack(side="left", padx=4)
        if self.user["role"] == "admin":
            self.make_button(nav, "Панель администратора", self.show_admin, "#7c3aed").pack(side="left", padx=4)

        self.content = tk.Frame(self.root, bg=self.BG, padx=25, pady=22)
        self.content.pack(fill="both", expand=True)
        self.show_catalog()

    def logout(self):
        self.user = None
        self.show_login()

    def show_catalog(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        self.heading(self.content, "Каталог специалистов",
                     "Выберите подходящего мастера и оформите заявку на услугу.")

        search_frame = tk.Frame(self.content, bg=self.BG)
        search_frame.pack(fill="x", pady=(0, 12))
        search_var = tk.StringVar()
        tk.Label(search_frame, text="Поиск:", bg=self.BG).pack(side="left")
        search_entry = tk.Entry(search_frame, textvariable=search_var, width=32,
                                font=("Arial", 10))
        search_entry.pack(side="left", padx=8, ipady=5)
        category_var = tk.StringVar(value="Все категории")
        categories = ["Все категории", "Сантехник", "Электрик", "Уборка",
                      "Ремонт", "Сборка мебели", "Репетиторство"]
        ttk.Combobox(search_frame, textvariable=category_var, values=categories,
                     state="readonly", width=20).pack(side="left", padx=5)

        columns = ("id", "name", "category", "phone", "price", "rating")
        tree = ttk.Treeview(self.content, columns=columns, show="headings", height=11)
        headers = [("id", "№", 45), ("name", "Специалист", 190),
                   ("category", "Услуга", 150), ("phone", "Телефон", 155),
                   ("price", "Цена от (тг)", 110), ("rating", "Рейтинг", 85)]
        for col, title, width in headers:
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="center" if col in ("id", "price", "rating") else "w")
        tree.pack(fill="both", expand=True)

        description = tk.Label(self.content, text="Выберите специалиста, чтобы увидеть описание.",
                               bg=self.BG, fg="#475569", anchor="w", justify="left",
                               wraplength=900)
        description.pack(fill="x", pady=10)

        def load():
            tree.delete(*tree.get_children())
            term = search_var.get().strip().lower()
            category = category_var.get()
            with connect() as db:
                rows = db.execute("SELECT id,name,category,phone,price,rating,description FROM specialists ORDER BY rating DESC").fetchall()
            for row in rows:
                if category != "Все категории" and row[2] != category:
                    continue
                if term and term not in " ".join(map(str, row[:3])).lower():
                    continue
                tree.insert("", "end", values=row[:6], tags=(str(row[0]),))
            self._catalog_rows = {row[0]: row for row in rows}

        def selected(event=None):
            choice = tree.selection()
            if not choice:
                return
            values = tree.item(choice[0], "values")
            row = self._catalog_rows.get(int(values[0]))
            if row:
                description.config(text=f"{row[1]} — {row[2]}\n{row[6]}\nТелефон: {row[3]} | Стоимость: от {row[4]} тг | Рейтинг: {row[5]}")

        def order():
            choice = tree.selection()
            if not choice:
                messagebox.showwarning("Выбор", "Сначала выберите специалиста.")
                return
            specialist_id = int(tree.item(choice[0], "values")[0])
            self.show_order_form(specialist_id)

        tree.bind("<<TreeviewSelect>>", selected)
        self.make_button(search_frame, "Найти", load).pack(side="left", padx=8)
        self.make_button(self.content, "Заказать услугу", order).pack(anchor="e", pady=5)
        load()

    def show_order_form(self, specialist_id):
        with connect() as db:
            specialist = db.execute(
                "SELECT name,category,price FROM specialists WHERE id=?", (specialist_id,)
            ).fetchone()
        if not specialist:
            messagebox.showerror("Ошибка", "Специалист не найден.")
            return

        win = tk.Toplevel(self.root)
        win.title("Оформление заказа")
        win.geometry("440x500")
        win.configure(bg="white")
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="Оформление заказа", font=("Arial", 19, "bold"),
                 bg="white", fg=self.DARK).pack(pady=(20, 12))
        tk.Label(win, text=f"{specialist[0]}\n{specialist[1]} • от {specialist[2]} тг",
                 bg="white", fg="#475569", justify="center").pack(pady=(0, 15))

        fields = {}
        for label, key, default in [
            ("Дата (ГГГГ-ММ-ДД)", "date", datetime.now().strftime("%Y-%m-%d")),
            ("Время (например, 14:30)", "time", "10:00"),
            ("Адрес", "address", ""),
            ("Комментарий к заказу", "comment", "")
        ]:
            tk.Label(win, text=label, bg="white").pack(anchor="w", padx=30)
            entry = tk.Entry(win, width=43)
            entry.insert(0, default)
            entry.pack(padx=30, pady=(3, 10), ipady=5)
            fields[key] = entry

        def submit():
            date = fields["date"].get().strip()
            time = fields["time"].get().strip()
            address = fields["address"].get().strip()
            comment = fields["comment"].get().strip()
            try:
                service_date = datetime.strptime(date, "%Y-%m-%d").date()
                datetime.strptime(time, "%H:%M")
                if service_date < datetime.now().date():
                    raise ValueError
            except ValueError:
                messagebox.showerror("Проверка данных", "Введите корректные дату и время. Дата не должна быть в прошлом.")
                return
            if not address:
                messagebox.showwarning("Адрес", "Укажите адрес оказания услуги.")
                return
            with connect() as db:
                db.execute("""
                    INSERT INTO orders(user_id,specialist_id,service_date,service_time,address,comment,status,created_at)
                    VALUES(?,?,?,?,?,?,?,?)
                """, (self.user["id"], specialist_id, date, time, address, comment,
                      "Новая", datetime.now().strftime("%Y-%m-%d %H:%M")))
            messagebox.showinfo("Заказ создан", "Ваша заявка успешно отправлена.")
            win.destroy()
            self.show_my_orders()

        self.make_button(win, "Подтвердить заказ", submit).pack(fill="x", padx=30, pady=15)

    def show_my_orders(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        self.heading(self.content, "Мои заказы", "Здесь отображаются ваши заявки и их текущие статусы.")
        columns = ("id", "specialist", "category", "date", "time", "address", "status")
        tree = ttk.Treeview(self.content, columns=columns, show="headings", height=14)
        headers = [("id", "№", 45), ("specialist", "Специалист", 160),
                   ("category", "Услуга", 130), ("date", "Дата", 100),
                   ("time", "Время", 75), ("address", "Адрес", 210),
                   ("status", "Статус", 110)]
        for col, title, width in headers:
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="center" if col in ("id", "date", "time", "status") else "w")
        tree.pack(fill="both", expand=True)

        with connect() as db:
            rows = db.execute("""
                SELECT o.id,s.name,s.category,o.service_date,o.service_time,o.address,o.status
                FROM orders o JOIN specialists s ON s.id=o.specialist_id
                WHERE o.user_id=? ORDER BY o.id DESC
            """, (self.user["id"],)).fetchall()
        for row in rows:
            tree.insert("", "end", values=row)

        def cancel():
            choice = tree.selection()
            if not choice:
                messagebox.showwarning("Выбор", "Выберите заказ для отмены.")
                return
            order_id = int(tree.item(choice[0], "values")[0])
            status = tree.item(choice[0], "values")[6]
            if status in ("Отменена", "Выполнена"):
                messagebox.showinfo("Отмена", "Этот заказ нельзя отменить.")
                return
            if messagebox.askyesno("Подтверждение", "Отменить выбранный заказ?"):
                with connect() as db:
                    db.execute("UPDATE orders SET status='Отменена' WHERE id=? AND user_id=?",
                               (order_id, self.user["id"]))
                self.show_my_orders()

        self.make_button(self.content, "Отменить выбранный заказ", cancel, "#dc2626").pack(anchor="e", pady=12)

    def show_admin(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        self.heading(self.content, "Панель администратора",
                     "Управление специалистами и контроль заказов пользователей.")

        tabs = ttk.Notebook(self.content)
        specialists_tab = tk.Frame(tabs, bg=self.BG, padx=10, pady=10)
        orders_tab = tk.Frame(tabs, bg=self.BG, padx=10, pady=10)
        tabs.add(specialists_tab, text="Специалисты")
        tabs.add(orders_tab, text="Все заказы")
        tabs.pack(fill="both", expand=True)

        cols = ("id", "name", "category", "phone", "price", "rating")
        stree = ttk.Treeview(specialists_tab, columns=cols, show="headings", height=10)
        for col, title, width in [
            ("id", "№", 40), ("name", "Имя", 180), ("category", "Категория", 140),
            ("phone", "Телефон", 150), ("price", "Цена", 90), ("rating", "Рейтинг", 80)
        ]:
            stree.heading(col, text=title)
            stree.column(col, width=width)
        stree.pack(fill="both", expand=True)

        def refresh_specialists():
            stree.delete(*stree.get_children())
            with connect() as db:
                rows = db.execute("SELECT id,name,category,phone,price,rating FROM specialists").fetchall()
            for row in rows:
                stree.insert("", "end", values=row)

        def add_specialist():
            dialog = tk.Toplevel(self.root)
            dialog.title("Добавить специалиста")
            dialog.geometry("380x440")
            dialog.configure(bg="white")
            fields = {}
            for label, key in [("ФИО", "name"), ("Категория услуги", "category"),
                               ("Телефон", "phone"), ("Цена (тг)", "price"),
                               ("Рейтинг (0–5)", "rating"), ("Описание", "description")]:
                tk.Label(dialog, text=label, bg="white").pack(anchor="w", padx=22, pady=(8, 0))
                entry = tk.Entry(dialog, width=40)
                entry.pack(padx=22, pady=3, ipady=4)
                fields[key] = entry

            def save():
                try:
                    name = fields["name"].get().strip()
                    category = fields["category"].get().strip()
                    phone = fields["phone"].get().strip()
                    price = int(fields["price"].get())
                    rating = float(fields["rating"].get())
                    description = fields["description"].get().strip()
                    if not all([name, category, phone, description]) or price <= 0 or not 0 <= rating <= 5:
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Ошибка", "Проверьте заполнение полей, цену и рейтинг.")
                    return
                with connect() as db:
                    db.execute("""
                        INSERT INTO specialists(name,category,phone,price,rating,description)
                        VALUES(?,?,?,?,?,?)
                    """, (name, category, phone, price, rating, description))
                dialog.destroy()
                refresh_specialists()

            self.make_button(dialog, "Сохранить", save).pack(fill="x", padx=22, pady=15)

        def delete_specialist():
            choice = stree.selection()
            if not choice:
                messagebox.showwarning("Выбор", "Выберите специалиста.")
                return
            specialist_id = int(stree.item(choice[0], "values")[0])
            with connect() as db:
                used = db.execute("SELECT COUNT(*) FROM orders WHERE specialist_id=?",
                                  (specialist_id,)).fetchone()[0]
                if used:
                    messagebox.showwarning("Нельзя удалить", "У специалиста есть история заказов. Удаление невозможно.")
                    return
                if messagebox.askyesno("Подтверждение", "Удалить специалиста?"):
                    db.execute("DELETE FROM specialists WHERE id=?", (specialist_id,))
            refresh_specialists()

        controls = tk.Frame(specialists_tab, bg=self.BG)
        controls.pack(fill="x", pady=10)
        self.make_button(controls, "Добавить специалиста", add_specialist).pack(side="left", padx=4)
        self.make_button(controls, "Удалить выбранного", delete_specialist, "#dc2626").pack(side="left", padx=4)
        refresh_specialists()

        ocols = ("id", "user", "specialist", "category", "date", "time", "address", "status")
        otree = ttk.Treeview(orders_tab, columns=ocols, show="headings", height=12)
        for col, title, width in [
            ("id", "№", 35), ("user", "Клиент", 100), ("specialist", "Специалист", 130),
            ("category", "Услуга", 100), ("date", "Дата", 90), ("time", "Время", 65),
            ("address", "Адрес", 160), ("status", "Статус", 95)
        ]:
            otree.heading(col, text=title)
            otree.column(col, width=width)
        otree.pack(fill="both", expand=True)

        def refresh_orders():
            otree.delete(*otree.get_children())
            with connect() as db:
                rows = db.execute("""
                    SELECT o.id,u.username,s.name,s.category,o.service_date,o.service_time,o.address,o.status
                    FROM orders o JOIN users u ON u.id=o.user_id
                    JOIN specialists s ON s.id=o.specialist_id ORDER BY o.id DESC
                """).fetchall()
            for row in rows:
                otree.insert("", "end", values=row)

        def change_status():
            choice = otree.selection()
            if not choice:
                messagebox.showwarning("Выбор", "Выберите заказ.")
                return
            order_id = int(otree.item(choice[0], "values")[0])
            dialog = tk.Toplevel(self.root)
            dialog.title("Изменить статус")
            dialog.geometry("300x170")
            dialog.configure(bg="white")
            tk.Label(dialog, text="Новый статус:", bg="white").pack(pady=(20, 8))
            status_var = tk.StringVar(value="В работе")
            ttk.Combobox(dialog, textvariable=status_var,
                         values=["Новая", "В работе", "Выполнена", "Отменена"],
                         state="readonly", width=22).pack()

            def save_status():
                with connect() as db:
                    db.execute("UPDATE orders SET status=? WHERE id=?",
                               (status_var.get(), order_id))
                dialog.destroy()
                refresh_orders()

            self.make_button(dialog, "Сохранить", save_status).pack(pady=15)

        self.make_button(orders_tab, "Изменить статус выбранного заказа",
                         change_status, "#0f766e").pack(anchor="e", pady=10)
        refresh_orders()


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = HomeServicesApp(root)
    root.mainloop()
