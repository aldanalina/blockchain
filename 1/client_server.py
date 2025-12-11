# Зертханалық жұмыс 1 - Клиент-сервер моделі
# Қарапайым TCP сервер және клиент

import socket
import threading

class TCPServer:
    """TCP сервер - клиенттерден сұраныстарды қабылдайды"""
    
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
    def start(self):
        """Серверді іске қосу"""
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        print(f"[СЕРВЕР] {self.host}:{self.port} портында тыңдап тұр...")
        
        while True:
            try:
                client_socket, address = self.server_socket.accept()
                print(f"[ҚОСЫЛУ] Клиент қосылды: {address}")
                client_thread = threading.Thread(
                    target=self.handle_client, 
                    args=(client_socket, address)
                )
                client_thread.start()
            except KeyboardInterrupt:
                print("\n[СЕРВЕР] Тоқтатылды")
                break
                
    def handle_client(self, client_socket, address):
        """Клиентті өңдеу"""
        try:
            while True:
                data = client_socket.recv(1024).decode('utf-8')
                if not data:
                    break
                    
                print(f"[{address}] Алынды: {data}")
                
                # Жауап қайтару
                response = f"СЕРВЕР: Сіздің хабарыңыз алынды: '{data}'"
                client_socket.send(response.encode('utf-8'))
                
        except Exception as e:
            print(f"[ҚАТЕ] {address}: {e}")
        finally:
            client_socket.close()
            print(f"[АЖЫРАТУ] {address} ажыратылды")


class TCPClient:
    """TCP клиент - серверге сұраныс жібереді"""
    
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        
    def send_message(self, message):
        """Хабарды серверге жіберу"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.host, self.port))
            print(f"[КЛИЕНТ] Серверге қосылды: {self.host}:{self.port}")
            
            # Хабар жіберу
            client_socket.send(message.encode('utf-8'))
            
            # Жауап алу
            response = client_socket.recv(1024).decode('utf-8')
            print(f"[КЛИЕНТ] Алынған жауап: {response}")
            
            client_socket.close()
            return response
            
        except Exception as e:
            print(f"[ҚАТЕ] Серверге қосылу сәтсіз: {e}")
            return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        # Серверді іске қосу
        server = TCPServer()
        server.start()
    else:
        # Клиентті іске қосу
        client = TCPClient()
        
        print("Клиент-сервер тест режимі")
        print("Хабар жазыңыз (шығу үшін 'exit'):")
        
        while True:
            message = input("> ")
            if message.lower() == 'exit':
                break
            client.send_message(message)

