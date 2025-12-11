# Зертханалық жұмыс 2 - Хабар алмасу протоколы (Клиент)

import socket
import threading
import time

class MessageProtocolClient:
    """Хабар алмасу протоколы - Клиент"""
    
    def __init__(self, client_name, host='127.0.0.1', port=5000):
        self.client_name = client_name
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        
    def connect(self):
        """Серверге қосылу"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.running = True
            print(f"[{self.client_name}] Серверге қосылды: {self.host}:{self.port}")
            
            # Жауап тыңдау ағынын бастау
            listen_thread = threading.Thread(target=self.listen_for_responses)
            listen_thread.daemon = True
            listen_thread.start()
            
            return True
            
        except Exception as e:
            print(f"[ҚАТЕ] Серверге қосылу сәтсіз: {e}")
            return False
            
    def send_message(self, msg_type, destination, data):
        """Хабарлама жіберу"""
        try:
            message = f"{msg_type}|{self.client_name}|{destination}|{data}"
            self.socket.send(message.encode('utf-8'))
            print(f"[ЖІБЕРІЛДІ] {message}")
            return True
        except Exception as e:
            print(f"[ҚАТЕ] Жіберу сәтсіз: {e}")
            return False
            
    def listen_for_responses(self):
        """Серверден жауап тыңдау"""
        while self.running:
            try:
                response = self.socket.recv(1024).decode('utf-8')
                if response:
                    print(f"\n[АЛЫНДЫ] {response}")
                    print(f"[{self.client_name}]> ", end='', flush=True)
                else:
                    break
            except:
                break
                
    def interactive_mode(self):
        """Интерактивті режим"""
        print(f"\n[{self.client_name}] Интерактивті режим")
        print("Командалар:")
        print("  msg <text>           - Хабарлама жіберу")
        print("  ping                 - Ping сұранысы")
        print("  echo <text>          - Echo сұранысы")
        print("  info                 - Сервер статистикасы")
        print("  broadcast <text>     - Барлық клиенттерге хабар")
        print("  exit                 - Шығу")
        print()
        
        while self.running:
            try:
                cmd = input(f"[{self.client_name}]> ")
                parts = cmd.split(maxsplit=1)
                
                if not parts:
                    continue
                    
                command = parts[0].lower()
                
                if command == 'msg':
                    text = parts[1] if len(parts) > 1 else "Hello"
                    self.send_message('MSG', 'Server', text)
                    
                elif command == 'ping':
                    self.send_message('PING', 'Server', '')
                    
                elif command == 'echo':
                    text = parts[1] if len(parts) > 1 else "Echo"
                    self.send_message('ECHO', 'Server', text)
                    
                elif command == 'info':
                    self.send_message('INFO', 'Server', '')
                    
                elif command == 'broadcast':
                    text = parts[1] if len(parts) > 1 else "Broadcast message"
                    self.send_message('BROADCAST', 'All', text)
                    
                elif command == 'exit':
                    self.running = False
                    break
                    
                else:
                    print("Белгісіз команда!")
                    
            except KeyboardInterrupt:
                self.running = False
                break
                
        self.disconnect()
        
    def disconnect(self):
        """Қосылымды үзу"""
        if self.socket:
            self.socket.close()
        print(f"[{self.client_name}] Ажыратылды")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        client_name = sys.argv[1]
    else:
        client_name = input("Клиент атын енгізіңіз: ")
        
    client = MessageProtocolClient(client_name)
    
    if client.connect():
        client.interactive_mode()

