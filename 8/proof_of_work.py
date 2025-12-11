# Зертханалық жұмыс 8 - Proof of Work алгоритмі
# Майнинг процесін модельдеу

import hashlib
import time
import json
from datetime import datetime

def proof_of_work(block_data, difficulty):
    """
    Proof of Work алгоритмі
    
    Args:
        block_data: Блок деректері
        difficulty: Қиындық деңгейі (нөлдер саны)
        
    Returns:
        tuple: (nonce, hash, duration)
    """
    nonce = 0
    start_time = time.time()
    target = "0" * difficulty
    
    print(f"[PoW] Майнинг басталды...")
    print(f"[PoW] Қиындық: {difficulty} нөл")
    print(f"[PoW] Мақсат: {target}...")
    
    while True:
        # Блок деректерін nonce-пен біріктіру
        text = str(block_data) + str(nonce)
        
        # SHA-256 хэш есептеу
        hash_result = hashlib.sha256(text.encode()).hexdigest()
        
        # Мақсатқа сәйкес келуін тексеру
        if hash_result.startswith(target):
            end_time = time.time()
            duration = end_time - start_time
            print(f"[PoW] ✓ Табылды!")
            print(f"[PoW] Nonce: {nonce}")
            print(f"[PoW] Hash: {hash_result}")
            print(f"[PoW] Уақыт: {duration:.4f} секунд")
            return nonce, hash_result, duration
            
        nonce += 1
        
        # Прогресс көрсету
        if nonce % 100000 == 0:
            print(f"[PoW] Әрекет: {nonce:,} (Соңғы хэш: {hash_result[:16]}...)")


def proof_of_work_md5(block_data, difficulty):
    """PoW алгоритмі MD5 пайдаланып"""
    nonce = 0
    start_time = time.time()
    target = "0" * difficulty
    
    while True:
        text = str(block_data) + str(nonce)
        hash_result = hashlib.md5(text.encode()).hexdigest()
        
        if hash_result.startswith(target):
            end_time = time.time()
            return nonce, hash_result, end_time - start_time
            
        nonce += 1


def verify_proof_of_work(block_data, nonce, target_hash, difficulty):
    """
    Proof of Work-ті тексеру
    
    Args:
        block_data: Блок деректері
        nonce: Табылған nonce
        target_hash: Күтілетін хэш
        difficulty: Қиындық деңгейі
        
    Returns:
        bool: Дұрыс болса True
    """
    text = str(block_data) + str(nonce)
    calculated_hash = hashlib.sha256(text.encode()).hexdigest()
    
    # Хэш сәйкес келуін және қиындықты тексеру
    is_valid = (calculated_hash == target_hash and 
                calculated_hash.startswith("0" * difficulty))
    
    if is_valid:
        print(f"[VERIFY] ✓ Proof of Work дұрыс!")
    else:
        print(f"[VERIFY] ✗ Proof of Work қате!")
        
    return is_valid


class Block:
    """PoW-пен блок класы"""
    
    def __init__(self, index, transactions, previous_hash, difficulty=4):
        """
        Блок жасау және майнинг
        
        Args:
            index: Блок индексі
            transactions: Транзакциялар тізімі
            previous_hash: Алдыңғы блоктың хэші
            difficulty: Майнинг қиындығы
        """
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.difficulty = difficulty
        
        # Майнинг процесі
        print(f"\n{'='*70}")
        print(f"БЛОК #{index} МАЙНИНГІ")
        print(f"{'='*70}")
        self.nonce, self.hash, self.duration = self.mine_block()
        print(f"{'='*70}\n")
        
    def mine_block(self):
        """Блокты майнингтеу"""
        nonce = 0
        start_time = time.time()
        target = "0" * self.difficulty
        
        while True:
            # Блок деректерін құру
            block_string = self.get_block_string(nonce)
            
            # Хэш есептеу
            hash_val = hashlib.sha256(block_string.encode()).hexdigest()
            
            # Мақсатқа сәйкес келуін тексеру
            if hash_val.startswith(target):
                end_time = time.time()
                duration = end_time - start_time
                
                print(f"✓ Блок майнингтелді!")
                print(f"  Nonce: {nonce}")
                print(f"  Hash: {hash_val}")
                print(f"  Уақыт: {duration:.4f} сек")
                
                return nonce, hash_val, duration
                
            nonce += 1
            
    def get_block_string(self, nonce):
        """Блок деректерін string түрінде алу"""
        return f"{self.index}{self.timestamp}{self.transactions}{self.previous_hash}{nonce}"
        
    def to_dict(self):
        """Блокты dictionary түріне аудару"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'timestamp_readable': datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash,
            'difficulty': self.difficulty,
            'mining_duration': self.duration
        }
        
    def to_json(self):
        """JSON форматқа аудару"""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
        
    def save_to_file(self, filename):
        """Блокты файлға сақтау"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.to_json())
        print(f"Блок '{filename}' файлына сақталды")


class Blockchain:
    """PoW-пен блокчейн"""
    
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        
        # Genesis блогын жасау
        print("Genesis блогын жасау...")
        genesis_block = Block(0, ["Genesis Block"], "0", difficulty)
        self.chain.append(genesis_block)
        
    def add_block(self, transactions):
        """Жаңа блок қосу"""
        previous_hash = self.chain[-1].hash
        new_block = Block(
            len(self.chain),
            transactions,
            previous_hash,
            self.difficulty
        )
        self.chain.append(new_block)
        return new_block
        
    def is_valid(self):
        """Блокчейннің дұрыстығын тексеру"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            # Хэштің дұрыстығын тексеру
            block_string = current.get_block_string(current.nonce)
            calculated_hash = hashlib.sha256(block_string.encode()).hexdigest()
            
            if current.hash != calculated_hash:
                print(f"✗ Блок #{i} хэші қате!")
                return False
                
            # Байланысты тексеру
            if current.previous_hash != previous.hash:
                print(f"✗ Блок #{i} байланысы үзілген!")
                return False
                
            # Қиындықты тексеру
            if not current.hash.startswith("0" * current.difficulty):
                print(f"✗ Блок #{i} қиындықты қанағаттандырмайды!")
                return False
                
        print("✓ Блокчейн дұрыс!")
        return True
        
    def print_chain(self):
        """Блокчейнді шығару"""
        print("\n" + "="*70)
        print("БЛОКЧЕЙН")
        print("="*70)
        for block in self.chain:
            print(f"\nБлок #{block.index}")
            print(f"  Транзакциялар: {block.transactions}")
            print(f"  Previous Hash: {block.previous_hash[:16]}...")
            print(f"  Nonce: {block.nonce}")
            print(f"  Hash: {block.hash[:16]}...")
            print(f"  Майнинг уақыты: {block.duration:.4f} сек")
        print("="*70)


# ========== ТЕСТІЛЕУ ==========
if __name__ == "__main__":
    print("="*70)
    print("PROOF OF WORK АЛГОРИТМІН ЗЕРТТЕУ")
    print("="*70)
    
    # 1-тапсырма: Әртүрлі difficulty тестілеу
    print("\n1. Әртүрлі difficulty деңгейлері:\n")
    
    results = []
    for diff in range(2, 7):
        print(f"\n--- Difficulty = {diff} ---")
        nonce, hash_val, duration = proof_of_work("Test Block", diff)
        results.append({
            'difficulty': diff,
            'nonce': nonce,
            'hash': hash_val,
            'duration': duration
        })
    
    # 2-тапсырма: Транзакция мәтінін өзгерту
    print("\n\n2. Әртүрлі транзакциялар:\n")
    proof_of_work("Alice -> Bob: 10", 4)
    proof_of_work("Charlie -> Dave: 20", 4)
    
    # 3-тапсырма: Нәтижелер кестесі
    print("\n\n3. Нәтижелер кестесі:")
    print(f"\n{'Difficulty':<12} {'Nonce':<15} {'Hash':<20} {'Уақыт (сек)':<15}")
    print("-" * 70)
    for r in results:
        print(f"{r['difficulty']:<12} {r['nonce']:<15} {r['hash'][:16]:<20} {r['duration']:.4f}")
    
    # 4-тапсырма: Block класын пайдалану
    print("\n\n4. Block класы:")
    block = Block(1, ["Alice -> Bob: 5"], "0", difficulty=4)
    
    # 5-тапсырма: Proof of Authority имитациясы
    print("\n\n5. Proof of Authority имитациясы:")
    print("(PoW-тің орнына validator-дың қолтаңбасы)")
    
    class PoABlock:
        def __init__(self, index, transactions, previous_hash, validator):
            self.index = index
            self.transactions = transactions
            self.previous_hash = previous_hash
            self.validator = validator
            self.timestamp = time.time()
            self.hash = self.calculate_hash()
            
        def calculate_hash(self):
            block_string = f"{self.index}{self.transactions}{self.previous_hash}{self.validator}{self.timestamp}"
            return hashlib.sha256(block_string.encode()).hexdigest()
    
    poa_block = PoABlock(1, ["TX1"], "0", "Validator-Alice")
    print(f"  PoA блок хэші: {poa_block.hash}")
    
    # 6-тапсырма: Бірнеше блок жасау (блокчейн)
    print("\n\n6. Блокчейн жасау:")
    blockchain = Blockchain(difficulty=3)
    blockchain.add_block(["Alice -> Bob: 10"])
    blockchain.add_block(["Bob -> Charlie: 5", "Charlie -> Alice: 3"])
    blockchain.print_chain()
    
    # 7-тапсырма: MD5 көмегімен PoW
    print("\n\n7. MD5 пайдаланып:")
    nonce_md5, hash_md5, duration_md5 = proof_of_work_md5("Test Block MD5", 4)
    print(f"  MD5 Nonce: {nonce_md5}")
    print(f"  MD5 Hash: {hash_md5}")
    print(f"  MD5 Уақыт: {duration_md5:.4f} сек")
    
    # 8-тапсырма: Бірдей транзакцияны 3 рет қайталау
    print("\n\n8. Бірдей транзакцияны қайталау:")
    for i in range(3):
        print(f"\n  Әрекет #{i+1}:")
        nonce, hash_val, duration = proof_of_work("Same Transaction", 3)
    
    # 9-тапсырма: Timestamp енгізу
    print("\n\n9. Timestamp енгізу:")
    data_with_timestamp = f"Transaction:{time.time()}"
    proof_of_work(data_with_timestamp, 4)
    
    # 10-тапсырма: Difficulty=1 салыстыру
    print("\n\n10. Difficulty=1 салыстыру:")
    proof_of_work("Fast Block", 1)
    
    # 11-тапсырма: PoW тексеру функциясы
    print("\n\n11. PoW тексеру:")
    test_nonce, test_hash, _ = proof_of_work("Verify Test", 3)
    verify_proof_of_work("Verify Test", test_nonce, test_hash, 3)
    
    # 12-тапсырма: JSON форматында сақтау
    print("\n\n12. JSON форматында сақтау:")
    block.save_to_file('block_test.json')
    
    # 13-тапсырма: Multithreading (бонус)
    print("\n\n13. Параллель майнинг (multithreading):")
    import threading
    
    def mine_parallel(thread_id, data, difficulty):
        print(f"  [Thread-{thread_id}] Майнинг басталды...")
        nonce, hash_val, duration = proof_of_work(f"{data}-{thread_id}", difficulty)
        print(f"  [Thread-{thread_id}] Аяқталды: {duration:.4f} сек")
    
    threads = []
    for i in range(3):
        t = threading.Thread(target=mine_parallel, args=(i, "Parallel", 3))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    # 14-тапсырма: Блокчейнді тексеру
    print("\n\n14. Блокчейнді тексеру:")
    blockchain.is_valid()
    
    # 15-тапсырма: PoW артықшылықтары/кемшіліктері
    print("\n\n15. PoW артықшылықтары мен кемшіліктері:")
    print("\n  Артықшылықтары:")
    print("    ✓ Децентрализацияланған консенсус")
    print("    ✓ Қауіпсіз (51% шабуылға төзімді)")
    print("    ✓ Дәлелденген технология (Bitcoin)")
    print("    ✓ Алаяқтыққа қарсы тұру")
    
    print("\n  Кемшіліктері:")
    print("    ✗ Энергия шығыны өте жоғары")
    print("    ✗ Бәсекелестік (мainеr-лар арасында)")
    print("    ✗ Орталықтандыру қаупі (mining pool)")
    print("    ✗ Масштабтау қиын")
    
    print("\n" + "="*70)
    print("БАРЛЫҚ ТАПСЫРМАЛАР ОРЫНДАЛДЫ ✓")
    print("="*70)

