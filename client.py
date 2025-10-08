import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from PIL import Image, ImageTk  # pastikan Pillow sudah diinstall (pip install pillow)

# -------------------------------
# KONFIGURASI
# -------------------------------
HOST = '127.0.0.1'
PORT = 1234

# -------------------------------
# WARNA DAN FONT
# -------------------------------
DARK_GREY = '#121212'
MEDIUM_GREY = '#1F1B24'
OCEAN_BLUE = "#2D39E6"
RED = '#B84040'
WHITE = "white"
FONT = ("Helvetica", 17)
BUTTON_FONT = ("Helvetica", 15)
SMALL_FONT = ("Helvetica", 13)
TITLE_FONT = ("Helvetica", 28, "bold")
DESC_FONT = ("Helvetica", 12, "italic")

# -------------------------------
# VARIABEL GLOBAL
# -------------------------------
client = None
connected = False
username = None
listener_thread = None


# =========================================================
# FUNGSI SOCKET DAN CHAT
# =========================================================
def add_message(message):
    message_box.config(state=tk.NORMAL)
    message_box.insert(tk.END, message + '\n')
    message_box.config(state=tk.DISABLED)
    message_box.see(tk.END)


def connect_to_server():
    global client, connected, username, listener_thread
    username_val = username_entry.get().strip()

    if username_val == '':
        messagebox.showerror("Username kosong", "Masukkan username terlebih dahulu.")
        return

    username = username_val
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
        connected = True
        client.sendall(username.encode())
        add_message("[SERVER] Berhasil terhubung ke server.")
        update_status(f"Terhubung sebagai: {username}", OCEAN_BLUE)

        listener_thread = threading.Thread(target=listen_for_messages_from_server, daemon=True)
        listener_thread.start()
        show_chat_frame()

    except Exception as e:
        messagebox.showerror("Koneksi gagal", f"Tidak bisa terhubung ke server:\n{e}")


def send_message():
    global connected
    if not connected:
        messagebox.showerror("Belum terkoneksi", "Kamu belum join ke server.")
        return

    message = message_textbox.get().strip()
    if message == '':
        return

    try:
        client.sendall(message.encode())
        message_textbox.delete(0, tk.END)
    except:
        add_message("[ERROR] Gagal mengirim pesan, koneksi terputus.")
        connected = False
        update_status("Terputus dari server", RED)


def listen_for_messages_from_server():
    global connected
    while connected:
        try:
            message = client.recv(2048).decode('utf-8')
            if message:
                uname, content = message.split('~', 1)
                add_message(f"[{uname}] {content}")
            else:
                break
        except:
            add_message("[SERVER] Koneksi ke server terputus.")
            update_status("Terputus dari server", RED)
            connected = False
            break


def leave_room():
    global connected, client
    if connected:
        try:
            client.close()
        except:
            pass
        connected = False
        add_message("[CLIENT] Kamu telah meninggalkan room.")
        update_status("Belum terhubung", WHITE)

    show_login_frame()


def update_status(text, color=WHITE):
    status_label.config(text=text, fg=color)


# =========================================================
# SETUP GUI
# =========================================================
root = tk.Tk()
root.geometry("700x750")
root.title("KOKO ROOM - Chat Client")
root.resizable(False, False)
root.configure(bg=DARK_GREY)

# --------------------------
# FRAME LOGIN
# --------------------------
login_frame = tk.Frame(root, bg=MEDIUM_GREY)
login_frame.pack(fill="both", expand=True)

# --- Logo (opsional) ---
try:
    logo_image = Image.open("album_street.avif")  # ubah nama file sesuai gambar kamu
    logo_image = logo_image.resize((150, 150))
    logo_photo = ImageTk.PhotoImage(logo_image)
    logo_label = tk.Label(login_frame, image=logo_photo, bg=MEDIUM_GREY)
    logo_label.image = logo_photo
    logo_label.pack(pady=(40, 10))
except Exception:
    # jika tidak ada gambar, biarkan kosong
    tk.Label(login_frame, text="🟦", font=("Helvetica", 60), bg=MEDIUM_GREY, fg=WHITE).pack(pady=(40, 10))

# --- Judul dan deskripsi ---
title_label = tk.Label(login_frame, text="KOKO ROOM", font=TITLE_FONT, bg=MEDIUM_GREY, fg=OCEAN_BLUE)
title_label.pack(pady=(5, 5))

desc_label = tk.Label(login_frame,
                      text="Tugas 1 Pemrograman Jaringan Socket (Modifikasi)",
                      font=DESC_FONT, bg=MEDIUM_GREY, fg=WHITE)
desc_label.pack(pady=(0, 30))

# --- Input username ---
login_label = tk.Label(login_frame, text="Masukkan Username", font=FONT, bg=MEDIUM_GREY, fg=WHITE)
login_label.pack(pady=10)

username_entry = tk.Entry(login_frame, font=FONT, bg=DARK_GREY, fg=WHITE, justify="center", width=22, relief="flat")
username_entry.pack(pady=5)
username_entry.focus()

join_button = tk.Button(login_frame, text="Join Room", font=BUTTON_FONT, bg=OCEAN_BLUE, fg=WHITE,
                        activebackground="#5F68E8", activeforeground=WHITE, command=connect_to_server,
                        relief="flat", padx=20, pady=5)
join_button.pack(pady=25)

footer_label = tk.Label(login_frame, text="Created by: Koko Network", font=("Helvetica", 10),
                        bg=MEDIUM_GREY, fg="#AAAAAA")
footer_label.pack(side="bottom", pady=10)

# --------------------------
# FRAME CHAT
# --------------------------
chat_frame = tk.Frame(root, bg=DARK_GREY)

top_frame = tk.Frame(chat_frame, bg=DARK_GREY)
top_frame.pack(fill="x", pady=5)

status_label = tk.Label(top_frame, text="Belum terhubung", font=FONT, bg=DARK_GREY, fg=WHITE)
status_label.pack(side=tk.LEFT, padx=10)

leave_button = tk.Button(top_frame, text="Leave Room", font=("Helvetica", 12),
                         bg=RED, fg=WHITE, command=leave_room, relief="flat")
leave_button.pack(side=tk.RIGHT, padx=10)

message_box = scrolledtext.ScrolledText(chat_frame, font=SMALL_FONT,
                                        bg=MEDIUM_GREY, fg=WHITE)
message_box.config(state=tk.DISABLED)
message_box.pack(fill="both", expand=True, padx=10, pady=5)

bottom_frame = tk.Frame(chat_frame, bg=DARK_GREY)
bottom_frame.pack(fill="x", pady=10)

message_textbox = tk.Entry(bottom_frame, font=FONT, bg=MEDIUM_GREY, fg=WHITE)
message_textbox.pack(side=tk.LEFT, fill="x", expand=True, padx=10)

message_button = tk.Button(bottom_frame, text="Kirim", font=BUTTON_FONT,
                           bg=OCEAN_BLUE, fg=WHITE, command=send_message, relief="flat")
message_button.pack(side=tk.LEFT, padx=10)


# =========================================================
# FUNGSI PERPINDAHAN FRAME
# =========================================================
def show_chat_frame():
    login_frame.pack_forget()
    chat_frame.pack(fill="both", expand=True)


def show_login_frame():
    chat_frame.pack_forget()
    login_frame.pack(fill="both", expand=True)
    username_entry.delete(0, tk.END)

# =========================================================
# BINDING KEYBOARD
# =========================================================
def on_enter_message(event):
    send_message()

def on_enter_username(event):
    connect_to_server()

message_textbox.bind("<Return>", on_enter_message)
username_entry.bind("<Return>", on_enter_username)


# =========================================================
# MAIN LOOP
# =========================================================
def main():
    show_login_frame()
    root.mainloop()


if __name__ == '__main__':
    main()
