# Зертханалық жұмыс 1 - P2P (Пирингтік) модель
# Барлық түйіндер тең құқықты

import socket
import threading
import json
import time

class P2PNode:
    """P2P түйін - басқа түйіндермен тікелей байланысады"""
    
    def __init__(self, node_id, host='127.0.0.1', port=5000):
        self.node_id = node_id
        self.host = host
        self.port = port
        self.peers = []  # Қосылған пирлердің тізімі
        self.files = {}  # Ортақ файлдар
        self.running = True
        
        # Сокет құру
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        
    def start(self):
        """Түйінді іске қосу"""
        print(f"[ТҮЙІН {self.node_id}] {self.host}:{self.port} портында қосылды")
        
        # Тыңдау ағынын бастау
        listen_thread = threading.Thread(target=self.listen_for_peers)
        listen_thread.daemon = True
        listen_thread.start()
        
        # Командалық интерфейс
        self.command_interface()
        
    def listen_for_peers(self):
        """Басқа түйіндерді тыңдау"""
        self.server_socket.listen(5)
        
        while self.running:
            try:
                self.server_socket.settimeout(1.0)
                peer_socket, address = self.server_socket.accept()
                print(f"[ТҮЙІН {self.node_id}] Жаңа пир қосылды: {address}")
                
                thread = threading.Thread(
                    target=self.handle_peer, 
                    args=(peer_socket, address)
                )
                thread.daemon = True
                thread.start()
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"[ҚАТЕ] {e}")
                break
                
    def handle_peer(self, peer_socket, address):
        """Пирден келген хабарларды өңдеу"""
        try:
            while self.running:
                data = peer_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                    
                message = json.loads(data)
                self.process_message(message, peer_socket)
                
        except Exception as e:
            print(f"[ҚАТЕ] Пирді өңдеу: {e}")
        finally:
            peer_socket.close()
            
    def process_message(self, message, peer_socket):
        """Хабарды өңдеу"""
        msg_type = message.get('type')
        
        if msg_type == 'SHARE_FILE':
            filename = message.get('filename')
            content = message.get('content')
            from_node = message.get('from_node')
            print(f"[ТҮЙІН {self.node_id}] Файл алынды '{filename}' түйіннен {from_node}")
            self.files[filename] = content
            
            # Жауап жіберу
            response = {
                'type': 'ACK',
                'message': f"Файл '{filename}' сақталды"
            }
            peer_socket.send(json.dumps(response).encode('utf-8'))
            
        elif msg_type == 'REQUEST_FILE':
            filename = message.get('filename')
            if filename in self.files:
                response = {
                    'type': 'FILE_RESPONSE',
                    'filename': filename,
                    'content': self.files[filename],
                    'from_node': self.node_id
                }
            else:
                response = {
                    'type': 'FILE_NOT_FOUND',
                    'message': f"Файл '{filename}' табылмады"
                }
            peer_socket.send(json.dumps(response).encode('utf-8'))
            
    def connect_to_peer(self, peer_host, peer_port):
        """Басқа пирге қосылу"""
        try:
            peer = {'host': peer_host, 'port': peer_port}
            self.peers.append(peer)
            print(f"[ТҮЙІН {self.node_id}] Пирге қосылды: {peer_host}:{peer_port}")
            return True
        except Exception as e:
            print(f"[ҚАТЕ] Пирге қосылу сәтсіз: {e}")
            return False
            
    def share_file(self, filename, content):
        """Файлды барлық пирлерге тарату"""
        self.files[filename] = content
        
        message = {
            'type': 'SHARE_FILE',
            'filename': filename,
            'content': content,
            'from_node': self.node_id
        }
        
        for peer in self.peers:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((peer['host'], peer['port']))
                sock.send(json.dumps(message).encode('utf-8'))
                
                # Жауап күту
                response = sock.recv(4096).decode('utf-8')
                print(f"[ТҮЙІН {self.node_id}] Жауап: {response}")
                sock.close()
                
            except Exception as e:
                print(f"[ҚАТЕ] Файлды жіберу сәтсіз: {e}")
                
    def command_interface(self):
        """Командалық интерфейс"""
        print("\nКомандалар:")
        print("  connect <host> <port> - Пирге қосылу")
        print("  share <filename> <content> - Файлды бөлісу")
        print("  list - Файлдар тізімі")
        print("  peers - Қосылған пирлер")
        print("  exit - Шығу")
        print()
        
        while self.running:
            try:
                cmd = input(f"[ТҮЙІН {self.node_id}]> ")
                parts = cmd.split(maxsplit=2)
                
                if not parts:
                    continue
                    
                if parts[0] == 'connect' and len(parts) >= 3:
                    self.connect_to_peer(parts[1], int(parts[2]))
                    
                elif parts[0] == 'share' and len(parts) >= 3:
                    filename = parts[1]
                    content = parts[2]
                    self.share_file(filename, content)
                    print(f"Файл '{filename}' барлық пирлерге жіберілді")
                    
                elif parts[0] == 'list':
                    print(f"Файлдар тізімі: {list(self.files.keys())}")
                    
                elif parts[0] == 'peers':
                    print(f"Пирлер: {self.peers}")
                    
                elif parts[0] == 'exit':
                    self.running = False
                    break
                    
            except KeyboardInterrupt:
                self.running = False
                break
                
        print(f"[ТҮЙІН {self.node_id}] Тоқтатылды")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) >= 3:
        node_id = sys.argv[1]
        port = int(sys.argv[2])
        node = P2PNode(node_id, port=port)
        node.start()
    else:
        print("Қолданылуы: python p2p_network.py <node_id> <port>")
        print("Мысал: python p2p_network.py Node1 5001")

