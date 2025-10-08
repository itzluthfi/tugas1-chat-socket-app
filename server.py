# ================================================
# PROGRAM CHAT SERVER DENGAN PENYIMPANAN CHAT (SQLite)
# ================================================
# Server ini dapat menangani banyak klien (multi-threading)
# dan menyimpan semua pesan ke database (chat.db)

import socket
import threading
import sqlite3
{}
# -------------------------------
# KONFIGURASI SERVER
# -------------------------------
HOST = '172.41.3.245'   # Ganti dengan IP lokal kamu (contoh: 192.168.x.x)
PORT = 1234              # Port (bebas antara 0–65535)
LISTENER_LIMIT = 5       # Maksimum antrian koneksi
active_clients = []      # Menyimpan daftar klien aktif (username, socket)

# =========================================================
# DATABASE SETUP
# =========================================================
def init_db():
    """Membuat database dan tabel pesan jika belum ada"""
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def save_message(username, message):
    """Simpan pesan ke database"""
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (username, message) VALUES (?, ?)", (username, message))
    conn.commit()
    conn.close()


def get_last_messages(limit=50):
    """Ambil beberapa pesan terakhir dari database"""
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute("SELECT username, message, timestamp FROM messages ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    # Urutkan ulang agar yang paling lama di atas
    return rows[::-1]


# =========================================================
# FUNGSI CHAT SERVER
# =========================================================
def listen_for_messages(client, username):
    """Mendengarkan pesan dari klien tertentu"""
    while True:
        try:
            message = client.recv(2048).decode('utf-8')
            if message != '':
                final_msg = username + '~' + message
                print(f"{username}: {message}")

                # Simpan ke database
                save_message(username, message)

                # Kirim ke semua klien lain
                send_messages_to_all(final_msg)
            else:
                print(f"Pesan dari {username} kosong.")
        except:
            # Jika klien terputus
            remove_client(client, username)
            break


def send_message_to_client(client, message):
    """Mengirim pesan ke satu klien"""
    try:
        client.sendall(message.encode())
    except:
        # Jika gagal kirim, abaikan
        pass


def send_messages_to_all(message):
    """Mengirim pesan ke semua klien yang terhubung"""
    for user in active_clients:
        send_message_to_client(user[1], message)


def remove_client(client, username):
    """Hapus klien yang keluar dari daftar aktif"""
    for user in active_clients:
        if user[1] == client:
            active_clients.remove(user)
            print(f"{username} telah keluar dari chat.")
            send_messages_to_all(f"SERVER~{username} telah keluar dari chat.")
            break


def client_handler(client):
    """Menangani klien baru"""
    while True:
        try:
            # Pertama kali, terima username dari klien
            username = client.recv(2048).decode('utf-8')
            if username != '':
                # Tambahkan ke daftar klien aktif
                active_clients.append((username, client))
                print(f"{username} telah terhubung.")
                
                # Kirim pemberitahuan ke semua pengguna
                prompt_message = "SERVER~" + f"{username} telah bergabung ke chat."
                send_messages_to_all(prompt_message)

                # Kirim riwayat chat dari database
                history = get_last_messages()
                for uname, msg, ts in history:
                    client.sendall(f"{ts}~[{uname}] {msg}\n".encode('utf-8'))

                break
            else:
                print("Username klien kosong.")
        except:
            client.close()
            return

    # Jalankan thread baru untuk mendengarkan pesan dari klien ini
    threading.Thread(target=listen_for_messages, args=(client, username)).start()


# =========================================================
# FUNGSI UTAMA SERVER
# =========================================================
def main():
    # Inisialisasi database
    init_db()

    # Membuat socket server (IPv4 + TCP)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        server.bind((HOST, PORT))
        print(f"Server berjalan di {HOST}:{PORT}")
    except:
        print(f"Gagal mengikat host {HOST} dan port {PORT}")
        return

    server.listen(LISTENER_LIMIT)
    print("Menunggu klien terhubung...")

    # Terima klien secara terus-menerus
    while True:
        client, address = server.accept()
        print(f"Terhubung ke klien dari {address[0]}:{address[1]}")
        threading.Thread(target=client_handler, args=(client,)).start()


# =========================================================
# EKSEKUSI PROGRAM
# =========================================================
if __name__ == '__main__':
    main()
