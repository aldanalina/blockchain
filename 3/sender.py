import socket
HOST = "0.0.0.0"
PORT = 6000
# Сервер peer
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)
print("Peer файлды жіберуге дайын...")
conn, addr = server_socket.accept()
print(f"Байланыс орнатылды: {addr}")

with open("data.txt", "rb") as f:
    data = f.read()
    conn.sendall(data)
print("Файл сәтті жіберілді!")
conn.close()
