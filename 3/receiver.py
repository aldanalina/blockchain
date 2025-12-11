import socket

HOST = "127.0.0.1"   # немесе жіберуші peer-дің IP адресі
PORT = 6000
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

with open("received.txt", "wb") as f:
    while True:
        data = client_socket.recv(1024)
        if not data:
            break
        f.write(data)

print("Файл сәтті қабылданды!")
client_socket.close()
