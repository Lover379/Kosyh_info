import sqlite3
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

class StoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учет магазина")
        self.root.geometry("1000x600")
        
        self.db_path = 'store.db'
        self.init_db()
        self.create_widgets()

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.executescript('''
            CREATE TABLE IF NOT EXISTS jobs_titles (id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE IF NOT EXISTS categories (id_category INTEGER PRIMARY KEY, name_category TEXT);
            CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT, surname TEXT, id_job_title INTEGER);
            CREATE TABLE IF NOT EXISTS products (id_product INTEGER PRIMARY KEY, name_of_product TEXT, price REAL, id_category INTEGER, quantity_at_storage REAL);
            CREATE TABLE IF NOT EXISTS receipts (id_check INTEGER PRIMARY KEY, created_at TEXT, id_cashier INTEGER);
            CREATE TABLE IF NOT EXISTS sale_items (id_sale INTEGER PRIMARY KEY, id_check INTEGER, id_product INTEGER, quantity REAL);
        ''')
        conn.commit()
        conn.close()

    def create_widgets(self):
        btn_frame = tk.Frame(self.root, pady=10)
        btn_frame.pack(side=tk.TOP, fill=tk.X)

        # Кнопка теперь просто вызывает диалог выбора
        tk.Button(btn_frame, text="📁 Выбрать и загрузить store.xlsx", command=self.import_excel, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="💰 Выручка", command=self.report_sales).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="📦 Склад", command=self.report_stock).pack(side=tk.LEFT, padx=5)

        self.tree = ttk.Treeview(self.root, show='headings')
        self.tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

    def import_excel(self):
        # Принудительно открываем окно выбора файла
        file_path = filedialog.askopenfilename(
            title="Выберите файл store.xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        
        if not file_path:
            return

        try:
            # Читаем данные
            excel_data = pd.read_excel(file_path, sheet_name=None, engine='openpyxl')
            conn = sqlite3.connect(self.db_path)
            
            for sheet, df in excel_data.items():
                # Названия листов в Excel должны быть: products, categories и т.д.
                df.to_sql(sheet, conn, if_exists='replace', index=False)
            
            conn.close()
            messagebox.showinfo("Готово", "Данные успешно всосались в базу!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Что-то пошло не так: {e}")

    def report_sales(self):
        query = '''
            SELECT r.created_at as 'Дата', p.name_of_product as 'Товар', 
            SUM(si.quantity) as 'Кол-во', SUM(si.quantity * p.price) as 'Выручка'
            FROM sale_items si
            JOIN receipts r ON si.id_check = r.id_check
            JOIN products p ON si.id_product = p.id_product
            GROUP BY r.created_at, p.id_product
        '''
        self.run_query(query)

    def report_stock(self):
        query = "SELECT name_of_product, quantity_at_storage FROM products"
        self.run_query(query)

    def run_query(self, sql):
        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(sql, conn)
            conn.close()
            
            self.tree.delete(*self.tree.get_children())
            self.tree["columns"] = list(df.columns)
            for col in df.columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, width=150)
            for _, row in df.iterrows():
                self.tree.insert("", tk.END, values=list(row))
        except:
            messagebox.showwarning("Пусто", "База пустая, загрузи сначала Excel!")

if __name__ == "__main__":
    root = tk.Tk()
    app = StoreApp(root)
    root.mainloop()