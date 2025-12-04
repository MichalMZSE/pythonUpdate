import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

def polacz_z_baza():
    try:
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="123",
            database="mojabaza"
        )
        return mydb
    except mysql.connector.Error as err:
        messagebox.showerror("Błąd Połączenia", f"Nie można połączyć się z bazą danych:\n{err}")
        return None


def dodaj_dane(nazwa, ilosc):
    conn = polacz_z_baza()
    if conn is None: 
        return

    cursor = conn.cursor()
    sql = "INSERT INTO produkty (nazwa_produktu, ilosc) VALUES (%s, %s)"
    val = (nazwa, ilosc)

    try:
        cursor.execute(sql, val)
        conn.commit()
        messagebox.showinfo("Sukces", "Produkt dodany pomyślnie.")
    except mysql.connector.Error as err:
        messagebox.showerror("Błąd", f"Błąd podczas dodawania:\n{err}")
    finally:
        cursor.close()
        conn.close()


def pobierz_wszystkie_produkty():
    conn = polacz_z_baza()
    if conn is None:
        return []

    cursor = conn.cursor()
    sql = "SELECT id, nazwa_produktu, ilosc FROM produkty"

    try:
        cursor.execute(sql)
        wyniki = cursor.fetchall()
        return wyniki
    except mysql.connector.Error as err:
        messagebox.showerror("Błąd", f"Błąd podczas pobierania:\n{err}")
        return []
    finally:
        cursor.close()
        conn.close()

def aktualizuj_ilosc(id_produktu, nowa_ilosc):
    conn = polacz_z_baza()
    if conn is None:
        return

    cursor = conn.cursor()
    sql = "UPDATE produkty SET ilosc = %s WHERE id = %s"
    val = (nowa_ilosc, id_produktu)

    try:
        cursor.execute(sql, val)
        conn.commit()
        if cursor.rowcount > 0:
            messagebox.showinfo("Sukces", "Ilość została zaktualizowana.")
        else:
            messagebox.showwarning("Brak zmian", "Nie znaleziono produktu o podanym ID.")
    except mysql.connector.Error as err:
        messagebox.showerror("Błąd", f"Błąd podczas aktualizacji:\n{err}")
    finally:
        cursor.close()
        conn.close()

def odswiez_treeview(tree):
    for item in tree.get_children():
        tree.delete(item)

    dane = pobierz_wszystkie_produkty()
    for wiersz in dane:
        tree.insert('', tk.END, values=wiersz)


def obsluga_dodawania(nazwa_var, ilosc_var, tree):
    nazwa = nazwa_var.get()

    try:
        ilosc = int(ilosc_var.get())
    except ValueError:
        messagebox.showerror("Błąd", "Ilość musi być liczbą całkowitą.")
        return

    if nazwa and ilosc >= 0:
        dodaj_dane(nazwa, ilosc)
        odswiez_treeview(tree)
        nazwa_var.set("")
        ilosc_var.set("")
    else:
        messagebox.showwarning("Uwaga", "Wypełnij poprawnie wszystkie pola.")


def obsluga_aktualizacji(id_var, nowa_ilosc_var, tree):
    try:
        id_produktu = int(id_var.get())
        nowa_ilosc = int(nowa_ilosc_var.get())
    except ValueError:
        messagebox.showerror("Błąd", "ID i Ilość muszą być liczbami całkowitymi.")
        return

    if id_produktu >= 1 and nowa_ilosc >= 0:
        aktualizuj_ilosc(id_produktu, nowa_ilosc)
        odswiez_treeview(tree)
        id_var.set("")
        nowa_ilosc_var.set("")
    else:
        messagebox.showwarning("Uwaga", "Podaj poprawne dane.")


root = tk.Tk()
root.title("System Zarządzania Magazynem")

nazwa_produktu_var = tk.StringVar()
ilosc_var = tk.StringVar()
update_id_var = tk.StringVar()
update_ilosc_var = tk.StringVar()

form_frame = ttk.Frame(root, padding="10")
form_frame.pack(padx=10, pady=10, fill='x')

ttk.Label(form_frame, text="Nazwa Produktu:").grid(row=0, column=0, sticky='w')
ttk.Entry(form_frame, textvariable=nazwa_produktu_var, width=30).grid(row=0, column=1)

ttk.Label(form_frame, text="Ilość:").grid(row=1, column=0, sticky='w')
ttk.Entry(form_frame, textvariable=ilosc_var, width=10).grid(row=1, column=1, sticky='w')

ttk.Button(
    form_frame, 
    text="Dodaj Produkt",
    command=lambda: obsluga_dodawania(nazwa_produktu_var, ilosc_var, tree)
).grid(row=2, column=0, columnspan=2, pady=10)


update_frame = ttk.Frame(root, padding="10")
update_frame.pack(padx=10, pady=10, fill='x')

ttk.Label(update_frame, text="ID Produktu:").grid(row=0, column=0, sticky='w')
ttk.Entry(update_frame, textvariable=update_id_var, width=10).grid(row=0, column=1)

ttk.Label(update_frame, text="Nowa ilość:").grid(row=1, column=0, sticky='w')
ttk.Entry(update_frame, textvariable=update_ilosc_var, width=10).grid(row=1, column=1)

ttk.Button(
    update_frame,
    text="Aktualizuj Ilość",
    command=lambda: obsluga_aktualizacji(update_id_var, update_ilosc_var, tree)
).grid(row=2, column=0, columnspan=2, pady=10)

columns = ('id', 'nazwa', 'ilosc')
tree = ttk.Treeview(root, columns=columns, show='headings')

tree.heading('id', text='ID')
tree.column('id', width=50, anchor='center')

tree.heading('nazwa', text='Nazwa Produktu')
tree.column('nazwa', width=250)

tree.heading('ilosc', text='Ilość')
tree.column('ilosc', width=80, anchor='center')

tree.pack(padx=10, pady=10, fill='both', expand=True)

odswiez_treeview(tree)

root.mainloop()
