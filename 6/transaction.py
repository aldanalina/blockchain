# Зертханалық жұмыс 6 - Транзакциялар құрылымы
# Transaction класы және оның қасиеттері

import hashlib
import json
import time
from datetime import datetime

class Transaction:
    """Блокчейн транзакциясы"""
    
    def __init__(self, sender, recipient, amount, message=""):
        """
        Транзакция құру
        
        Args:
            sender: Жіберуші
            recipient: Алушы
            amount: Сома
            message: Қосымша хабарлама (опция)
        """
        if not sender:
            raise ValueError("Sender бос болмауы керек")
        if not recipient:
            raise ValueError("Recipient бос болмауы керек")
        if amount < 0:
            raise ValueError("Amount теріс болмауы керек")
            
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.message = message
        self.timestamp = time.time()
        self.txid = self.generate_txid()
        self.signature = self.generate_signature()
        self.fee = self.calculate_fee()
        
    def generate_txid(self):
        """TxID генерациялау (SHA-256)"""
        tx_string = f"{self.sender}{self.recipient}{self.amount}{self.timestamp}{self.message}"
        return hashlib.sha256(tx_string.encode()).hexdigest()
        
    def generate_txid_sha512(self):
        """TxID генерациялау (SHA-512)"""
        tx_string = f"{self.sender}{self.recipient}{self.amount}{self.timestamp}{self.message}"
        return hashlib.sha512(tx_string.encode()).hexdigest()
        
    def generate_signature(self):
        """Қолтаңба генерациялау"""
        sig_string = f"{self.txid}{self.sender}"
        return hashlib.sha256(sig_string.encode()).hexdigest()
        
    def calculate_fee(self):
        """Комиссия есептеу (сомадан 1%)"""
        return self.amount * 0.01
        
    def to_dict(self):
        """Транзакцияны dictionary түріне аудару"""
        return {
            'txid': self.txid,
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'fee': self.fee,
            'message': self.message,
            'timestamp': self.timestamp,
            'timestamp_readable': self.get_readable_timestamp(),
            'signature': self.signature
        }
        
    def to_json(self):
        """Транзакцияны JSON форматқа аудару"""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
        
    def get_readable_timestamp(self):
        """Адам оқитындай уақыт форматы"""
        return datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S')
        
    def save_to_file(self, filename):
        """Транзакцияны файлға сақтау"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.to_json())
        print(f"Транзакция '{filename}' файлына сақталды")
        
    @staticmethod
    def load_from_file(filename):
        """Транзакцияны файлдан оқу"""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"Транзакция '{filename}' файлынан оқылды")
        return data
        
    def __str__(self):
        """Транзакцияны мәтін түрінде көрсету"""
        return f"TX[{self.txid[:8]}...]: {self.sender} -> {self.recipient}: {self.amount}"
        
    def __repr__(self):
        return self.__str__()


class TransactionPool:
    """Транзакциялар қоры (mempool)"""
    
    def __init__(self):
        self.transactions = []
        
    def add_transaction(self, transaction):
        """Транзакция қосу"""
        if not isinstance(transaction, Transaction):
            raise TypeError("Transaction объектісі болуы керек")
        self.transactions.append(transaction)
        print(f"Транзакция қосылды: {transaction.txid[:16]}...")
        
    def get_all(self):
        """Барлық транзакцияларды алу"""
        return self.transactions
        
    def get_by_sender(self, sender):
        """Жіберуші бойынша фильтрлеу"""
        return [tx for tx in self.transactions if tx.sender == sender]
        
    def get_by_recipient(self, recipient):
        """Алушы бойынша фильтрлеу"""
        return [tx for tx in self.transactions if tx.recipient == recipient]
        
    def find_by_txid(self, txid):
        """TxID бойынша іздеу"""
        for tx in self.transactions:
            if tx.txid == txid:
                return tx
        return None
        
    def sort_by_amount(self, reverse=True):
        """Сома бойынша сұрыптау"""
        return sorted(self.transactions, key=lambda tx: tx.amount, reverse=reverse)
        
    def sort_by_timestamp(self):
        """Уақыт бойынша сұрыптау"""
        return sorted(self.transactions, key=lambda tx: tx.timestamp)
        
    def get_total_amount(self):
        """Барлық транзакциялардың жалпы сомасы"""
        return sum(tx.amount for tx in self.transactions)
        
    def get_total_fees(self):
        """Барлық комиссиялардың жалпы сомасы"""
        return sum(tx.fee for tx in self.transactions)
        
    def export_to_csv(self, filename):
        """CSV файлға экспорттау"""
        import csv
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['TxID', 'Sender', 'Recipient', 'Amount', 'Fee', 'Timestamp'])
            for tx in self.transactions:
                writer.writerow([
                    tx.txid, tx.sender, tx.recipient, 
                    tx.amount, tx.fee, tx.get_readable_timestamp()
                ])
        print(f"{len(self.transactions)} транзакция '{filename}' файлына экспортталды")
        
    def clear(self):
        """Барлық транзакцияларды өшіру"""
        count = len(self.transactions)
        self.transactions = []
        print(f"{count} транзакция өшірілді")
        
    def __len__(self):
        return len(self.transactions)
        
    def __str__(self):
        return f"TransactionPool({len(self.transactions)} транзакция)"


# ========== ТЕСТІЛЕУ ==========
if __name__ == "__main__":
    print("="*70)
    print("ТРАНЗАКЦИЯЛАР ҚҰРЫЛЫМЫН ЗЕРТТЕУ")
    print("="*70)
    
    # 1-тапсырма: Transaction класын тестілеу
    print("\n1. Транзакция жасау:")
    tx1 = Transaction("Alice", "Bob", 10, "Төлем #1")
    print(tx1.to_json())
    
    # 2-тапсырма: SHA-512 пайдалану
    print("\n2. SHA-512 TxID:")
    print(f"SHA-256: {tx1.txid}")
    print(f"SHA-512: {tx1.generate_txid_sha512()}")
    
    # 3-тапсырма: JSON файлға сақтау және оқу
    print("\n3. JSON файлға сақтау:")
    tx1.save_to_file('transaction_test.json')
    loaded_data = Transaction.load_from_file('transaction_test.json')
    print(f"Оқылған TxID: {loaded_data['txid']}")
    
    # 4-тапсырма: Бірнеше транзакция жасау және салыстыру
    print("\n4. Бірнеше транзакция:")
    pool = TransactionPool()
    
    tx2 = Transaction("Bob", "Charlie", 15, "Төлем #2")
    tx3 = Transaction("Charlie", "Alice", 5, "Төлем #3")
    tx4 = Transaction("Alice", "Bob", 20, "Төлем #4")
    
    pool.add_transaction(tx1)
    pool.add_transaction(tx2)
    pool.add_transaction(tx3)
    pool.add_transaction(tx4)
    
    print(f"\nTxID салыстыру:")
    print(f"  TX1: {tx1.txid[:16]}...")
    print(f"  TX2: {tx2.txid[:16]}...")
    print(f"  TX3: {tx3.txid[:16]}...")
    print(f"  TX4: {tx4.txid[:16]}...")
    
    # 5-тапсырма: Валидация (бос sender/recipient)
    print("\n5. Валидация тестісі:")
    try:
        invalid_tx = Transaction("", "Bob", 10)
    except ValueError as e:
        print(f"✓ Валидация сәтті: {e}")
        
    # 6-тапсырма: Адам оқитындай уақыт
    print("\n6. Уақыт форматтары:")
    print(f"  Unix timestamp: {tx1.timestamp}")
    print(f"  Адам оқитындай: {tx1.get_readable_timestamp()}")
    
    # 7-тапсырма: Signature өрісі
    print("\n7. Қолтаңба (Signature):")
    print(f"  {tx1.signature}")
    
    # 8-тапсырма: Қайталанған транзакция TxID
    print("\n8. Қайталанған транзакция:")
    import time
    time.sleep(1)  # Уақытты өзгерту үшін
    tx_repeat = Transaction("Alice", "Bob", 10, "Төлем #1")
    print(f"  Бастапқы TxID: {tx1.txid[:16]}...")
    print(f"  Қайталанған TxID: {tx_repeat.txid[:16]}...")
    print(f"  TxID өзгерді: {tx1.txid != tx_repeat.txid}")
    
    # 9-тапсырма: CSV экспорт
    print("\n9. CSV экспорт:")
    pool.export_to_csv('transactions.csv')
    
    # 10-тапсырма: Сұрыптау
    print("\n10. Сома бойынша сұрыптау:")
    sorted_txs = pool.sort_by_amount()
    for tx in sorted_txs:
        print(f"  {tx}")
        
    # 11-тапсырма: TxID бойынша іздеу
    print("\n11. TxID бойынша іздеу:")
    found_tx = pool.find_by_txid(tx2.txid)
    if found_tx:
        print(f"  Табылды: {found_tx}")
        
    # 12-тапсырма: Блокқа жинақтау
    print("\n12. Блок үшін транзакциялар жинағы:")
    block_txs = pool.get_all()[:3]
    print(f"  Блокқа {len(block_txs)} транзакция алынды")
    
    # 13-тапсырма: Бір қолданушыдан бірнеше транзакция
    print("\n13. Alice-тан барлық транзакциялар:")
    alice_txs = pool.get_by_sender("Alice")
    for tx in alice_txs:
        print(f"  {tx}")
        
    # 14-тапсырма: Комиссия
    print("\n14. Комиссия есептеу:")
    print(f"  Жалпы сома: ${pool.get_total_amount():.2f}")
    print(f"  Жалпы комиссия: ${pool.get_total_fees():.2f}")
    
    # 15-тапсырма: Atomicity/Rollback имитациясы
    print("\n15. Atomicity тестісі:")
    print(f"  Бастапқы транзакциялар: {len(pool)}")
    
    try:
        # Қате транзакция жасауға әрекет
        bad_tx = Transaction("Bob", "Charlie", -100)
        pool.add_transaction(bad_tx)
    except ValueError as e:
        print(f"  ✓ Қате транзакция қабылданбады: {e}")
        print(f"  Қалған транзакциялар: {len(pool)}")
    
    print("\n" + "="*70)
    print("БАРЛЫҚ ТАПСЫРМАЛАР ОРЫНДАЛДЫ ✓")
    print("="*70)

