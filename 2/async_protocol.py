# Зертханалық жұмыс 2 - Асинхронды хабар алмасу
# asyncio пайдалану арқылы

import asyncio
import json
from datetime import datetime

class AsyncMessageServer:
    """Асинхронды хабар алмасу серверы"""
    
    def __init__(self, host='127.0.0.1', port=5001):
        self.host = host
        self.port = port
        self.clients = {}  # {client_id: (reader, writer)}
        self.message_queue = []
        
    async def start(self):
        """Серверді іске қосу"""
        server = await asyncio.start_server(
            self.handle_client, self.host, self.port
        )
        
        addr = server.sockets[0].getsockname()
        print(f"[ASYNC СЕРВЕР] {addr} портында іске қосылды")
        print("[ASYNC СЕРВЕР] Асинхронды режимде бірнеше клиентті өңдейді")
        
        async with server:
            await server.serve_forever()
            
    async def handle_client(self, reader, writer):
        """Клиентті өңдеу (асинхронды)"""
        addr = writer.get_extra_info('peername')
        client_id = f"{addr[0]}:{addr[1]}"
        
        print(f"\n[ҚОСЫЛУ] {client_id}")
        self.clients[client_id] = (reader, writer)
        
        try:
            while True:
                # Хабарламаны асинхронды оқу
                data = await reader.read(1024)
                if not data:
                    break
                    
                message = data.decode('utf-8')
                print(f"[ASYNC АЛЫНДЫ] {client_id}: {message}")
                
                # Хабарламаны кезекке салу
                msg_obj = {
                    'client_id': client_id,
                    'message': message,
                    'timestamp': datetime.now().isoformat(),
                    'processed': False
                }
                self.message_queue.append(msg_obj)
                
                # Хабарламаны асинхронды өңдеу
                response = await self.process_message_async(msg_obj)
                
                # Жауапты асинхронды жіберу
                writer.write(response.encode('utf-8'))
                await writer.drain()
                
                # Кезекте өңделді деп белгілеу
                msg_obj['processed'] = True
                
        except Exception as e:
            print(f"[ҚАТЕ] {client_id}: {e}")
        finally:
            if client_id in self.clients:
                del self.clients[client_id]
            writer.close()
            await writer.wait_closed()
            print(f"[АЖЫРАТУ] {client_id}")
            
    async def process_message_async(self, msg_obj):
        """Хабарламаны асинхронды өңдеу"""
        message = msg_obj['message']
        client_id = msg_obj['client_id']
        
        # Имитация өңдеу уақыты (I/O операция)
        await asyncio.sleep(0.1)
        
        # Жауап қалыптастыру
        response = {
            'status': 'success',
            'client': client_id,
            'original_message': message,
            'processed_at': datetime.now().isoformat(),
            'queue_position': len(self.message_queue)
        }
        
        return json.dumps(response, ensure_ascii=False)
        
    async def broadcast_message(self, message):
        """Барлық клиенттерге хабар жіберу (асинхронды)"""
        tasks = []
        for client_id, (reader, writer) in self.clients.items():
            task = self.send_to_client(writer, message)
            tasks.append(task)
            
        if tasks:
            await asyncio.gather(*tasks)
            
    async def send_to_client(self, writer, message):
        """Бір клиентке хабар жіберу"""
        try:
            writer.write(message.encode('utf-8'))
            await writer.drain()
        except:
            pass


class AsyncMessageClient:
    """Асинхронды клиент"""
    
    def __init__(self, client_name, host='127.0.0.1', port=5001):
        self.client_name = client_name
        self.host = host
        self.port = port
        
    async def connect_and_send(self, messages):
        """Қосылу және хабарларды жіберу"""
        try:
            reader, writer = await asyncio.open_connection(
                self.host, self.port
            )
            
            print(f"[{self.client_name}] Серверге қосылды")
            
            # Хабарларды асинхронды жіберу
            for msg in messages:
                print(f"[{self.client_name}] Жіберу: {msg}")
                writer.write(msg.encode('utf-8'))
                await writer.drain()
                
                # Жауапты күту
                response = await reader.read(1024)
                print(f"[{self.client_name}] Алынды: {response.decode('utf-8')}")
                
                # Кішкене кідіріс
                await asyncio.sleep(0.5)
                
            writer.close()
            await writer.wait_closed()
            print(f"[{self.client_name}] Ажыратылды")
            
        except Exception as e:
            print(f"[ҚАТЕ] {self.client_name}: {e}")


async def test_async_protocol():
    """Асинхронды протоколды тестілеу"""
    print("Асинхронды хабар алмасу протоколы - Тест")
    print("="*60)
    
    # Серверді іске қосу
    server = AsyncMessageServer()
    server_task = asyncio.create_task(server.start())
    
    # Серверге қосылуға уақыт беру
    await asyncio.sleep(1)
    
    # Бірнеше клиентті бір уақытта іске қосу
    client1 = AsyncMessageClient("Client1")
    client2 = AsyncMessageClient("Client2")
    client3 = AsyncMessageClient("Client3")
    
    messages1 = [f"Хабар-{i} Client1-ден" for i in range(3)]
    messages2 = [f"Хабар-{i} Client2-ден" for i in range(3)]
    messages3 = [f"Хабар-{i} Client3-ден" for i in range(3)]
    
    # Барлық клиенттерді бір уақытта іске қосу
    await asyncio.gather(
        client1.connect_and_send(messages1),
        client2.connect_and_send(messages2),
        client3.connect_and_send(messages3)
    )
    
    print("\n" + "="*60)
    print("Тест аяқталды")
    print(f"Кезектегі хабарлар: {len(server.message_queue)}")
    
    # Серверді тоқтату
    server_task.cancel()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        # Тек серверді іске қосу
        server = AsyncMessageServer()
        asyncio.run(server.start())
    else:
        # Толық тестті іске қосу
        asyncio.run(test_async_protocol())

