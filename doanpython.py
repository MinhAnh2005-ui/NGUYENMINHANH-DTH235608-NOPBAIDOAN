import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ------------------- KẾT NỐI DATABASE -------------------

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="19092005",   
        database="book_manager"
    )

# ------------------- MẪU XỬ LÝ DỮ LIỆU -------------------

def fetch_books(where_clause='', params=(), order_clause=''):
    try:
        db = connect_db()
        cursor = db.cursor()
        query = "SELECT id, name, author, year FROM books"
        if where_clause:
            query += " WHERE " + where_clause
        if order_clause:
            query += " ORDER BY " + order_clause
        cursor.execute(query, params)
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return rows
    except Exception as e:
        messagebox.showerror("Lỗi DB", f"Không thể truy vấn: {e}")
        return []

# ------------------- ỨNG DỤNG -------------------
class BookManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản Lý Sách")
        self.root.geometry("900x560")

        # ---- Search / Filter frame ----
        frm = ttk.Frame(root)
        frm.pack(padx=10, pady=8, anchor='nw', fill='x')

        ttk.Label(frm, text="Tìm: ").grid(row=0, column=0, sticky='w')
        self.search_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.search_var, width=30).grid(row=0, column=1, padx=4)

        ttk.Label(frm, text="(Tên hoặc tác giả)").grid(row=0, column=2, sticky='w')
        ttk.Button(frm, text="Tìm", command=self.search_books).grid(row=0, column=3, padx=6)

        # Year filter
        ttk.Label(frm, text="Năm từ:").grid(row=0, column=4, padx=(12,2))
        self.year_min = tk.StringVar()
        ttk.Entry(frm, textvariable=self.year_min, width=8).grid(row=0, column=5)
        ttk.Label(frm, text="đến:").grid(row=0, column=6)
        self.year_max = tk.StringVar()
        ttk.Entry(frm, textvariable=self.year_max, width=8).grid(row=0, column=7)
        ttk.Button(frm, text="Lọc Năm", command=self.filter_year).grid(row=0, column=8, padx=6)

        # Sort buttons
        ttk.Button(frm, text="Sắp xếp Tên ↑", command=lambda: self.load_data(order='name ASC')).grid(row=1, column=1, pady=6)
        ttk.Button(frm, text="Sắp xếp Tên ↓", command=lambda: self.load_data(order='name DESC')).grid(row=1, column=2)
        ttk.Button(frm, text="Sắp xếp Năm ↑", command=lambda: self.load_data(order='year ASC')).grid(row=1, column=3)
        ttk.Button(frm, text="Sắp xếp Năm ↓", command=lambda: self.load_data(order='year DESC')).grid(row=1, column=4)

        # ---- Input fields ----
        f2 = ttk.Frame(root)
        f2.pack(padx=10, anchor='nw', fill='x')

        ttk.Label(f2, text="Tên sách:").grid(row=0, column=0, pady=6, sticky='w')
        ttk.Label(f2, text="Tác giả:").grid(row=1, column=0, pady=6, sticky='w')
        ttk.Label(f2, text="Năm XB:").grid(row=2, column=0, pady=6, sticky='w')

        self.name_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.year_var = tk.StringVar()

        ttk.Entry(f2, textvariable=self.name_var, width=40).grid(row=0, column=1, padx=6)
        ttk.Entry(f2, textvariable=self.author_var, width=40).grid(row=1, column=1, padx=6)
        ttk.Entry(f2, textvariable=self.year_var, width=15).grid(row=2, column=1, padx=6, sticky='w')

        # Buttons CRUD
        ttk.Button(f2, text="Thêm", command=self.add_book).grid(row=0, column=2, padx=8)
        ttk.Button(f2, text="Cập nhật", command=self.update_book).grid(row=1, column=2, padx=8)
        ttk.Button(f2, text="Xóa", command=self.delete_book).grid(row=2, column=2, padx=8)
        ttk.Button(f2, text="Làm mới", command=lambda: self.load_data()).grid(row=2, column=3, padx=8)

        # ---- Table ----
        cols = ("id", "name", "author", "year")
        self.table = ttk.Treeview(root, columns=cols, show='headings')
        self.table.heading('id', text='ID')
        self.table.heading('name', text='Tên sách')
        self.table.heading('author', text='Tác giả')
        self.table.heading('year', text='Năm XB')

        self.table.column('id', width=60)
        self.table.column('name', width=360)
        self.table.column('author', width=200)
        self.table.column('year', width=100)

        self.table.pack(padx=10, pady=10, fill='both', expand=True)
        self.table.bind('<<TreeviewSelect>>', self.on_select)

        # Status
        self.status_var = tk.StringVar()
        ttk.Label(root, textvariable=self.status_var).pack(side='bottom', fill='x')

        # state
        self.selected_id = None

        # load initial
        self.load_data()

    # ------------------- Core functions -------------------
    def load_data(self, where_clause='', params=(), order=''):
        # Clear
        for r in self.table.get_children():
            self.table.delete(r)

        order_clause = order
        rows = fetch_books(where_clause, params, order_clause)
        for row in rows:
            self.table.insert('', tk.END, values=row)
            self.status_var.set(f'Đã tải {len(rows)} bản ghi')

    def search_books(self):
        q = self.search_var.get().strip()
        if not q:
            self.load_data()
            return
        # tìm theo tên hoặc tác giả (LIKE)
        where = "(name LIKE %s OR author LIKE %s)"
        val = ('%'+q+'%', '%'+q+'%')
        self.load_data(where_clause=where, params=val)

    def filter_year(self):
        y1 = self.year_min.get().strip()
        y2 = self.year_max.get().strip()
        conds = []
        params = []
        if y1:
            try:
                int(y1)
                conds.append('year >= %s')
                params.append(y1)
            except ValueError:
                messagebox.showwarning('Lỗi', 'Năm từ không hợp lệ')
                return
        if y2:
            try:
                int(y2)
                conds.append('year <= %s')
                params.append(y2)
            except ValueError:
                messagebox.showwarning('Lỗi', 'Năm đến không hợp lệ')
                return
        if not conds:
            self.load_data()
            return
        where = ' AND '.join(conds)
        self.load_data(where_clause=where, params=tuple(params))

    def add_book(self):
        name = self.name_var.get().strip()
        author = self.author_var.get().strip()
        year = self.year_var.get().strip()
        if not name or not author or not year:
            messagebox.showwarning('Thiếu dữ liệu', 'Vui lòng nhập đầy đủ thông tin')
            return
        try:
            year_int = int(year)
        except ValueError:
            messagebox.showwarning('Lỗi', 'Năm phải là số nguyên')
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute('INSERT INTO books (name, author, year) VALUES (%s, %s, %s)', (name, author, year_int))
            db.commit()
            cursor.close()
            db.close()
            self.load_data()
            self.clear_inputs()
            self.status_var.set('Đã thêm sách')
        except Exception as e:
            messagebox.showerror('Lỗi DB', f'Không thể thêm: {e}')

    def on_select(self, event):
        sel = self.table.focus()
        data = self.table.item(sel, 'values')
        if data:
            self.selected_id = data[0]
            self.name_var.set(data[1])
            self.author_var.set(data[2])
            self.year_var.set(data[3])

    def update_book(self):
        if not self.selected_id:
            messagebox.showwarning('Chưa chọn', 'Vui lòng chọn sách cần cập nhật')
            return
        name = self.name_var.get().strip()
        author = self.author_var.get().strip()
        year = self.year_var.get().strip()
        if not name or not author or not year:
            messagebox.showwarning('Thiếu dữ liệu', 'Vui lòng nhập đầy đủ thông tin')
            return
        try:
            year_int = int(year)
        except ValueError:
            messagebox.showwarning('Lỗi', 'Năm phải là số nguyên')
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute('UPDATE books SET name=%s, author=%s, year=%s WHERE id=%s', (name, author, year_int, self.selected_id))
            db.commit()
            cursor.close()
            db.close()
            self.load_data()
            self.clear_inputs()
            self.status_var.set('Đã cập nhật')
        except Exception as e:
            messagebox.showerror('Lỗi DB', f'Không thể cập nhật: {e}')

    def delete_book(self):
        if not self.selected_id:
            messagebox.showwarning('Chưa chọn', 'Vui lòng chọn sách cần xóa')
            return
        if not messagebox.askyesno('Xác nhận', 'Bạn có chắc muốn xóa sách này?'):
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute('DELETE FROM books WHERE id=%s', (self.selected_id,))
            db.commit()
            cursor.close()
            db.close()
            self.load_data()
            self.clear_inputs()
            self.status_var.set('Đã xóa')
        except Exception as e:
            messagebox.showerror('Lỗi DB', f'Không thể xóa: {e}')
    def clear_inputs(self):
            self.name_var.set('')
            self.author_var.set('')
            self.year_var.set('')
            self.selected_id = None


# ------------------- Login Window -------------------
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title('Đăng nhập')
        self.root.geometry('320x160')

        frm = ttk.Frame(root, padding=12)
        frm.pack(fill='both', expand=True)

        ttk.Label(frm, text='Username:').grid(row=0, column=0, sticky='w')
        ttk.Label(frm, text='Password:').grid(row=1, column=0, sticky='w')

        self.user_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        ttk.Entry(frm, textvariable=self.user_var).grid(row=0, column=1)
        ttk.Entry(frm, textvariable=self.pass_var, show='*').grid(row=1, column=1)

        ttk.Button(frm, text='Đăng nhập', command=self.try_login).grid(row=2, column=0, columnspan=2, pady=10)

    def try_login(self):
        u = self.user_var.get().strip()
        p = self.pass_var.get().strip()
        if not u or not p:
            messagebox.showwarning('Thiếu', 'Vui lòng nhập username và password')
            return
        try:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute('SELECT id FROM users WHERE username=%s AND password=%s', (u, p))
            row = cursor.fetchone()
            cursor.close()
            db.close()
            if row:
                # mở cửa sổ chính
                self.open_main()
            else:
                messagebox.showerror('Thất bại', 'Tên đăng nhập hoặc mật khẩu không đúng')
        except Exception as e:
            messagebox.showerror('Lỗi DB', f'Không thể kiểm tra đăng nhập: {e}')

    def open_main(self):
        # đóng cửa sổ login và mở app chính
        self.root.destroy()
        main = tk.Tk()
        app = BookManager(main)
        main.mainloop()


# ------------------- RUN -------------------
if __name__ == '__main__':
    # mở cửa sổ login
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()
