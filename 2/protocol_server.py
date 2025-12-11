# Зертханалық жұмыс 2 - Хабар алмасу протоколы (Сервер)
# Синхронды және асинхронды хабар алмасу

import socket
import threading
import json
from datetime import datetime
import time

class MessageProtocolServer:
    """Хабар алмасу протоколы - Сервер"""
    
    # Хабарлама форматы: <TYPE>|<SOURCE>|<DEST>|<DATA>
    
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.message_log = []  # Хабарлар журналы
        self.clients = {}  # Қосылған клиенттер
        
    def start(self):
        """Серверді іске қосу"""
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        print(f"[СЕРВЕР] {self.host}:{self.port} портында іске қосылды")
        print(f"[СЕРВЕР] Хабарлама форматы: TYPE|SOURCE|DEST|DATA")
        print(f"[СЕРВЕР] Мысал: MSG|Client1|Server|Hello")
        
        while True:
            try:
                client_socket, address = self.server_socket.accept()
                print(f"\n[ҚОСЫЛУ] Жаңа клиент: {address}")
                
                # Әр клиент үшін жеке ағын
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.start()
                
            except KeyboardInterrupt:
                print("\n[СЕРВЕР] Тоқтатылды")
                self.print_statistics()
                break
                
    def parse_message(self, raw_message):
        """Хабарламаны талдау"""
        try:
            parts = raw_message.split('|')
            if len(parts) != 4:
                return None
                
            return {
                'type': parts[0],
                'source': parts[1],
                'destination': parts[2],
                'data': parts[3],
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"[ҚАТЕ] Хабарламаны талдау: {e}")
            return None
            
    def format_message(self, msg_type, source, dest, data):
        """Хабарламаны форматтау"""
        return f"{msg_type}|{source}|{dest}|{data}"
        
    def handle_client(self, client_socket, address):
        """Клиентпен жұмыс істеу"""
        client_id = f"{address[0]}:{address[1]}"
        self.clients[client_id] = {
            'socket': client_socket,
            'address': address,
            'connected_at': datetime.now().isoformat()
        }
        
        try:
            while True:
                # Хабарламаны қабылдау
                data = client_socket.recv(1024).decode('utf-8')
                if not data:
                    break
                    
                print(f"\n[АЛЫНДЫ] {address}: {data}")
                
                # Хабарламаны талдау
                message = self.parse_message(data)
                
                if message:
                    # Журналға жазу
                    self.message_log.append(message)
                    
                    # Хабарламаны өңдеу
                    response = self.process_message(message, client_id)
                    
                    # Жауап жіберу
                    client_socket.send(response.encode('utf-8'))
                    print(f"[ЖІБЕРІЛДІ] {address}: {response}")
                    
                else:
                    # Қате формат
                    error_msg = self.format_message(
                        'ERROR', 'Server', client_id,
                        'Қате формат! Дұрыс формат: TYPE|SOURCE|DEST|DATA'
                    )
                    client_socket.send(error_msg.encode('utf-8'))
                    
        except Exception as e:
            print(f"[ҚАТЕ] {address}: {e}")
        finally:
            if client_id in self.clients:
                del self.clients[client_id]
            client_socket.close()
            print(f"[АЖЫРАТУ] {address}")
            
    def process_message(self, message, client_id):
        """Хабарламаны өңдеу"""
        msg_type = message['type']
        source = message['source']
        dest = message['destination']
        data = message['data']
        
        if msg_type == 'MSG':
            # Қарапайым хабарлама
            response = self.format_message(
                'ACK', 'Server', source,
                f"Хабарыңыз қабылданды: '{data}'"
            )
            
        elif msg_type == 'PING':
            # Ping-pong
            response = self.format_message(
                'PONG', 'Server', source,
                f"Server уақыты: {datetime.now().strftime('%H:%M:%S')}"
            )
            
        elif msg_type == 'ECHO':
            # Echo - қайтару
            response = self.format_message(
                'ECHO_REPLY', 'Server', source,
                data
            )
            
        elif msg_type == 'INFO':
            # Статистика
            stats = {
                'total_messages': len(self.message_log),
                'active_clients': len(self.clients),
                'server_uptime': 'running'
            }
            response = self.format_message(
                'INFO_REPLY', 'Server', source,
                json.dumps(stats)
            )
            
        elif msg_type == 'BROADCAST':
            # Барлық клиенттерге жіберу
            broadcast_msg = self.format_message(
                'BROADCAST', source, 'All',
                data
            )
            self.broadcast_to_clients(broadcast_msg, exclude=client_id)
            response = self.format_message(
                'ACK', 'Server', source,
                f"Хабар {len(self.clients)-1} клиентке жіберілді"
            )
            
        else:
            # Белгісіз команда
            response = self.format_message(
                'ERROR', 'Server', source,
                f"Белгісіз команда: {msg_type}"
            )
            
        return response
        
    def broadcast_to_clients(self, message, exclude=None):
        """Барлық клиенттерге хабар жіберу"""
        for client_id, client_info in self.clients.items():
            if client_id != exclude:
                try:
                    client_info['socket'].send(message.encode('utf-8'))
                except:
                    pass
                    
    def print_statistics(self):
        """Статистиканы шығару"""
        print("\n" + "="*60)
        print("СЕРВЕР СТАТИСТИКАСЫ")
        print("="*60)
        print(f"Барлығы хабарлар: {len(self.message_log)}")
        print(f"Қосылған клиенттер: {len(self.clients)}")
        print("\nХабарлар журналы (соңғы 10):")
        for msg in self.message_log[-10:]:
            print(f"  [{msg['timestamp']}] {msg['type']}: {msg['source']} -> {msg['destination']}")
        print("="*60)


if __name__ == "__main__":
    server = MessageProtocolServer()
    print("\nХабар алмасу протоколы - Сервер")
    print("Қолдау көрсетілетін командалар:")
    print("  MSG|source|dest|text     - Қарапайым хабарлама")
    print("  PING|source|Server|     - Ping сұранысы")
    print("  ECHO|source|Server|text - Echo сұранысы")
    print("  INFO|source|Server|     - Сервер статистикасы")
    print("  BROADCAST|source|All|msg - Барлық клиенттерге жіберу")
    print()
    
    server.start()

