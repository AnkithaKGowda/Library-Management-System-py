import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import datetime
import cv2
from PIL import Image, ImageTk
import csv

# Store quantity of each book
library = {
    "Python Programming": 3,
    "Data Structures": 2,
    "Digital Logic Design": 2,
    "Operating Systems": 3,
    "Computer Networks": 2,
    "Harry Potter and the Philosopher's Stone": 4,
    "The Alchemist": 2,
    "Wings of Fire": 3,
    "To Kill a Mockingbird": 2,
    "Rich Dad Poor Dad": 2
}

borrowed_books = []
theme_dark = False

def update_book_list():
    book_listbox.delete(0, tk.END)
    for book in sorted(library):
        count = library[book]
        book_listbox.insert(tk.END, f"{book} (Available: {count})")
    update_dashboard()

def update_dashboard():
    total = sum(library.values())
    borrowed = len(borrowed_books)
    available = total - borrowed
    dashboard_label.config(text=f"📘 Total: {total}  📕 Borrowed: {borrowed}  📗 Available: {available}")

def add_book():
    title = add_entry.get()
    if title:
        if title in library:
            library[title] += 1
            status_label.config(text=f"✅ One more copy of '{title}' added.")
        else:
            library[title] = 1
            status_label.config(text=f"✅ New book '{title}' added to library.")
        update_book_list()
    else:
        status_label.config(text="❌ Input is empty.")

def search_book():
    title = search_entry.get()
    if title in library:
        count = library[title]
        result_label.config(text=f"✅ Available copies: {count}")
    else:
        result_label.config(text="❌ Book not found in library.")

def capture_face():
    cap = cv2.VideoCapture(0)
    status_label.config(text="📸 Please look at the camera...")
    ret, frame = cap.read()
    if ret:
        cv2.imwrite("borrower_face.jpg", frame)
        cap.release()
        cv2.destroyAllWindows()
        status_label.config(text="✅ Face captured!")
        img = Image.open("borrower_face.jpg").resize((200, 200))
        img = ImageTk.PhotoImage(img)
        img_label.config(image=img)
        img_label.image = img
    else:
        status_label.config(text="❌ Could not capture face.")

def borrow_book():
    title = book_entry.get()
    name = name_entry.get()
    phone = phone_entry.get()
    due_date = due_date_entry.get_date()
    
    if title in library and library[title] > 0:
        library[title] -= 1
        borrowed_books.append({
            "book": title,
            "name": name,
            "phone": phone,
            "due_date": due_date,
            "photo": "borrower_face.jpg"
        })
        status_label.config(text=f"✅ '{title}' borrowed!\n📅 Due: {due_date.strftime('%Y-%m-%d')}")
        update_book_list()
    elif title in library and library[title] == 0:
        status_label.config(text="❌ All copies are currently borrowed.")
    else:
        status_label.config(text="❌ Book not found. Add it first.")

def return_book():
    title = return_entry.get()
    for entry in borrowed_books:
        if entry["book"] == title:
            borrowed_books.remove(entry)
            library[title] += 1
            status_label.config(text=f"🔁 One copy of '{title}' returned.")
            update_book_list()
            return
    status_label.config(text="❌ Book not found in borrowed list.")

def check_overdue():
    today = datetime.datetime.now()
    overdue_list = []
    for entry in borrowed_books:
        if today > entry["due_date"]:
            overdue_list.append(f"🔔 '{entry['book']}' is overdue. Reminder to {entry['phone']}")
    overdue_label.config(text="\n".join(overdue_list) if overdue_list else "✅ No overdue books.")

def toggle_theme():
    global theme_dark
    theme_dark = not theme_dark
    bg = "#2e2e2e" if theme_dark else "#f0f8ff"
    fg = "white" if theme_dark else "black"
    frame.configure(bg=bg)
    for widget in frame.winfo_children():
        try:
            widget.configure(bg=bg, fg=fg)
        except:
            pass

def export_to_csv():
    with open("borrowed_books.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Book", "Name", "Phone", "Due Date"])
        for entry in borrowed_books:
            writer.writerow([entry['book'], entry['name'], entry['phone'], entry['due_date']])
    messagebox.showinfo("Exported", "📁 Borrowed books exported to 'borrowed_books.csv'")

# --- GUI Setup with Scroll Support ---

root = tk.Tk()
root.title("📚 Library Management System")
root.geometry("600x500")

main_canvas = tk.Canvas(root, bg="#f0f8ff")
main_canvas.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(root, orient="vertical", command=main_canvas.yview)
scrollbar.pack(side="right", fill="y")

main_canvas.configure(yscrollcommand=scrollbar.set)

frame = tk.Frame(main_canvas, bg="#f0f8ff")
main_canvas.create_window((0, 0), window=frame, anchor="nw")

def on_frame_configure(event):
    main_canvas.configure(scrollregion=main_canvas.bbox("all"))

frame.bind("<Configure>", on_frame_configure)

# Fonts
title_font = ("Helvetica", 14, "bold")
label_font = ("Helvetica", 11)

# Theme Toggle
tk.Button(frame, text="🌓 Toggle Theme", command=toggle_theme).pack(pady=5)

# Dashboard
dashboard_label = tk.Label(frame, text="", font=label_font, bg="#f0f8ff")
dashboard_label.pack()

# Add Book
add_frame = tk.LabelFrame(frame, text="➕ Add Book", bg="#f0f8ff", font=title_font, padx=10, pady=10)
add_frame.pack(padx=10, pady=10, fill="x")
add_entry = tk.Entry(add_frame, width=30)
add_entry.pack(side="left", padx=5)
tk.Button(add_frame, text="Add", command=add_book).pack(side="left")

# Book List
display_frame = tk.LabelFrame(frame, text="📚 Books", bg="#f0f8ff", font=title_font, padx=10, pady=10)
display_frame.pack(padx=10, pady=10, fill="both", expand=True)
book_listbox = tk.Listbox(display_frame, width=50, height=10)
book_listbox.pack()

# Search
search_frame = tk.LabelFrame(frame, text="🔍 Search Book", bg="#f0f8ff", font=title_font, padx=10, pady=10)
search_frame.pack(padx=10, pady=10, fill="x")
search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side="left", padx=5)
tk.Button(search_frame, text="Search", command=search_book).pack(side="left")
result_label = tk.Label(search_frame, text="", bg="#f0f8ff", font=label_font)
result_label.pack(pady=5)

# Borrow Book
borrow_frame = tk.LabelFrame(frame, text="📖 Borrow Book", bg="#f0f8ff", font=title_font, padx=10, pady=10)
borrow_frame.pack(padx=10, pady=10, fill="x")
tk.Label(borrow_frame, text="Book Title:", bg="#f0f8ff", font=label_font).pack()
book_entry = tk.Entry(borrow_frame, width=30)
book_entry.pack()
tk.Label(borrow_frame, text="Your Name:", bg="#f0f8ff", font=label_font).pack()
name_entry = tk.Entry(borrow_frame, width=30)
name_entry.pack()
tk.Label(borrow_frame, text="Phone Number:", bg="#f0f8ff", font=label_font).pack()
phone_entry = tk.Entry(borrow_frame, width=30)
phone_entry.pack()
tk.Label(borrow_frame, text="📅 Select Due Date:", bg="#f0f8ff", font=label_font).pack()
due_date_entry = DateEntry(borrow_frame, width=18, background='darkblue', foreground='white', borderwidth=2)
due_date_entry.pack()
tk.Button(borrow_frame, text="📸 Capture Face", command=capture_face).pack(pady=5)
img_label = tk.Label(borrow_frame, bg="#f0f8ff")
img_label.pack()
tk.Button(borrow_frame, text="📖 Borrow Book", command=borrow_book).pack(pady=5)
status_label = tk.Label(borrow_frame, text="", bg="#f0f8ff", font=label_font)
status_label.pack()

# Return Book
return_frame = tk.LabelFrame(frame, text="🔁 Return Book", bg="#f0f8ff", font=title_font, padx=10, pady=10)
return_frame.pack(padx=10, pady=10, fill="x")
return_entry = tk.Entry(return_frame, width=30)
return_entry.pack(side="left", padx=5)
tk.Button(return_frame, text="Return", command=return_book).pack(side="left")

# Overdue Check
overdue_frame = tk.LabelFrame(frame, text="⏰ Overdue Checker", bg="#f0f8ff", font=title_font, padx=10, pady=10)
overdue_frame.pack(padx=10, pady=10, fill="x")
tk.Button(overdue_frame, text="🔔 Check Overdue", command=check_overdue).pack()
overdue_label = tk.Label(overdue_frame, text="", bg="#f0f8ff", font=label_font)
overdue_label.pack()

# Export CSV
tk.Button(frame, text="📁 Export Borrowed Books to CSV", command=export_to_csv).pack(pady=10)

update_book_list()
root.mainloop()