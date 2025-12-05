import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from tkinter import font

class GadgetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Gadget Manager")
        self.root.geometry("1100x500")
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Custom Fonts
        self.title_font = font.Font(family="Helvetica", size=18, weight="bold")
        self.label_font = font.Font(family="Arial", size=12)
        self.button_font = font.Font(family="Verdana", size=12, slant="italic")
        
        # Database Setup
        self.db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="12345",
            database="db_gadget_inventory"
        )
        self.create_table()

        self.main_window()

    def create_table(self):
        cursor = self.db_connection.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS mydata (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                price FLOAT,
                quantity INT,
                total_price FLOAT
            )
        ''')
        self.db_connection.commit()

    def connect_db(self):
        return self.db_connection

    def calculate_total(self):
        try:
            p = float(self.price_entry.get())
            q = int(self.quantity_entry.get())
            total = p * q
            self.total_label.config(text=f"Total Price: RM{total:.2f}")
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid price and quantity.")

    def add_data(self):
        name = self.gadget_name_entry.get()
        try:
            price = float(self.price_entry.get())
            quantity = int(self.quantity_entry.get())
            total_price = price * quantity
        except ValueError:
            messagebox.showerror("Input Error", "Please fill valid price and quantity.")
            return

        if not name:
            messagebox.showerror("Input Error", "Please enter gadget name.")
            return

        try:
            mydb = self.connect_db()
            mycursor = mydb.cursor()
            sql = "INSERT INTO mydata (name, price, quantity, total_price) VALUES (%s, %s, %s, %s)"
            val = (name, price, quantity, total_price)
            mycursor.execute(sql, val)
            mydb.commit()
            messagebox.showinfo("Success", "Data added successfully!")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def open_view_delete(self):
        view_delete_window(self.connect_db())

    def open_update(self):
        update_select_window(self.connect_db())

    def main_window(self):
        title_label = tk.Label(self.root, text="Gadget Management System", font=self.title_font)
        title_label.place(x=400, y=20)

        tk.Label(self.root, text="Gadget Name", font=self.label_font).place(x=100, y=100)
        self.gadget_name_entry = tk.Entry(self.root)
        self.gadget_name_entry.place(x=250, y=100, width=200)

        tk.Label(self.root, text="Price", font=self.label_font).place(x=100, y=150)
        self.price_entry = tk.Entry(self.root)
        self.price_entry.place(x=250, y=150, width=200)

        tk.Label(self.root, text="Quantity", font=self.label_font).place(x=100, y=200)
        self.quantity_entry = tk.Entry(self.root)
        self.quantity_entry.place(x=250, y=200, width=200)

        self.total_label = tk.Label(self.root, text="Total Price: RM0.00", font=self.label_font)
        self.total_label.place(x=100, y=250)

        tk.Button(self.root, text="Calculate", font=self.button_font, command=self.calculate_total).place(x=100, y=320, width=120)
        tk.Button(self.root, text="Add", font=self.button_font, command=self.add_data).place(x=250, y=320, width=120)
        tk.Button(self.root, text="View/Delete", font=self.button_font, command=self.open_view_delete).place(x=400, y=320, width=120)
        tk.Button(self.root, text="Update", font=self.button_font, command=self.open_update).place(x=550, y=320, width=120)

#View and Delete Window
def view_delete_window(db_connection):
    def view_data():
        for widget in table_frame.winfo_children():
            widget.destroy()

        mycursor = db_connection.cursor()
        mycursor.execute("SELECT * FROM mydata")
        rows = mycursor.fetchall()

        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                e = tk.Entry(table_frame, width=15)
                e.place(x=80*j, y=30*i)
                e.insert(tk.END, value)

    def delete_data():
        name = name_entry.get()
        if not name:
            messagebox.showerror("Error", "Please enter a name to delete.")
            return

        mycursor = db_connection.cursor()
        sql = "DELETE FROM mydata WHERE name = %s"
        val = (name,)
        mycursor.execute(sql, val)
        db_connection.commit()

        messagebox.showinfo("Success", "Data deleted successfully.")
        view_data()

    view_win = tk.Toplevel()
    view_win.title("View and Delete Data")
    view_win.geometry("600x500")

    tk.Label(view_win, text="Select Name").place(x=50, y=20)
    name_entry = tk.Entry(view_win)
    name_entry.place(x=150, y=20, width=200)

    tk.Button(view_win, text="View", command=view_data).place(x=370, y=20, width=80)
    tk.Button(view_win, text="Delete", command=delete_data).place(x=470, y=20, width=80)

    table_frame = tk.Frame(view_win)
    table_frame.place(x=50, y=80, width=500, height=400)

#Update Window 
def update_select_window(db_connection):
    def fetch_data():
        name = select_name_entry.get()
        if not name:
            messagebox.showerror("Error", "Please enter name to update.")
            return

        mycursor = db_connection.cursor()
        sql = "SELECT name, price, quantity FROM mydata WHERE name = %s"
        val = (name,)
        mycursor.execute(sql, val)
        record = mycursor.fetchone()

        if record:
            update_window(record, name, db_connection)
        else:
            messagebox.showerror("Error", "Data not found.")

    update_win = tk.Toplevel()
    update_win.title("Select Name to Update")
    update_win.geometry("400x200")

    tk.Label(update_win, text="Enter Name to Update").place(x=50, y=50)
    select_name_entry = tk.Entry(update_win)
    select_name_entry.place(x=200, y=50, width=150)
    tk.Button(update_win, text="Select", command=fetch_data).place(x=150, y=100, width=100)

def update_window(record, original_name, db_connection):
    def update_data():
        new_name = name_entry.get()
        new_price = price_entry.get()
        new_quantity = quantity_entry.get()

        if not new_name or not new_price or not new_quantity:
            messagebox.showerror("Error", "Please fill all fields.")
            return

        total_price = float(new_price) * int(new_quantity)

        mycursor = db_connection.cursor()
        sql = "UPDATE mydata SET name=%s, price=%s, quantity=%s, total_price=%s WHERE name=%s"
        val = (new_name, float(new_price), int(new_quantity), total_price, original_name)
        mycursor.execute(sql, val)
        db_connection.commit()
        messagebox.showinfo("Success", "Data updated successfully.")

    update_win = tk.Toplevel()
    update_win.title("Update Data")
    update_win.geometry("400x300")

    tk.Label(update_win, text="Gadget Name").place(x=50, y=50)
    name_entry = tk.Entry(update_win)
    name_entry.place(x=200, y=50, width=150)
    name_entry.insert(0, record[0])

    tk.Label(update_win, text="Price").place(x=50, y=100)
    price_entry = tk.Entry(update_win)
    price_entry.place(x=200, y=100, width=150)
    price_entry.insert(0, record[1])

    tk.Label(update_win, text="Quantity").place(x=50, y=150)
    quantity_entry = tk.Entry(update_win)
    quantity_entry.place(x=200, y=150, width=150)
    quantity_entry.insert(0, record[2])

    tk.Button(update_win, text="Update", command=update_data).place(x=150, y=220, width=100)

if __name__ == "__main__":
    root = tk.Tk()
    app = GadgetApp(root)
    root.mainloop()
