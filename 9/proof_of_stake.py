# Зертханалық жұмыс 9 - Proof of Stake симуляциясы
# Валидаторлар stake-ке қарай блок құрады

import random
import hashlib
import json
import time
from datetime import datetime

# ========== VALIDATOR ТАҢДАУ ==========
def select_validator(validators):
    """
    Stake пропорциясына қарай валидаторды таңдау
    
    Args:
        validators: {name: stake} словары
        
    Returns:
        str: Таңдалған валидатор аты
    """
    total_stake = sum(validators.values())
    
    if total_stake == 0:
        return None
        
    # Кездейсоқ сан [0, total_stake] аралығында
    pick = random.uniform(0, total_stake)
    current = 0
    
    for validator, stake in validators.items():
        current += stake
        if current >= pick:
            return validator
            
    return None


def select_validator_crypto(validators, seed):
    """
    Криптографиялық хэш қолданып валидатор таңдау
    
    Args:
        validators: {name: stake} словары
        seed: Кездейсоқ seed (мысалы, алдыңғы блоктың хэші)
        
    Returns:
        str: Таңдалған валидатор
    """
    total_stake = sum(validators.values())
    
    # Seed-ті хэштеу
    hash_int = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    pick = (hash_int % (total_stake * 1000)) / 1000  # Дәлдікті арттыру
    
    current = 0
    for validator, stake in validators.items():
        current += stake
        if current >= pick:
            return validator
            
    return list(validators.keys())[0]


# ========== BLOCK КЛАСЫ ==========
class Block:
    """PoS блогы"""
    
    def __init__(self, index, transactions, previous_hash, validator):
        """
        Блок жасау
        
        Args:
            index: Блок индексі
            transactions: Транзакциялар тізімі
            previous_hash: Алдыңғы блоктың хэші
            validator: Блокты құрған валидатор
        """
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.validator = validator
        self.signature = self.generate_signature()
        self.hash = self.calculate_hash()
        
    def calculate_hash(self):
        """Блок хэшін есептеу"""
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'validator': self.validator,
            'signature': self.signature
        }, sort_keys=True).encode()
        
        return hashlib.sha256(block_string).hexdigest()
        
    def generate_signature(self):
        """Валидатордың қолтаңбасын генерациялау"""
        sig_string = f"{self.validator}{self.timestamp}{self.transactions}"
        return hashlib.sha256(sig_string.encode()).hexdigest()
        
    def to_dict(self):
        """Dictionary түріне аудару"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'timestamp_readable': datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'transactions': self.transactions,
            'previous_hash': self.previous_hash[:16] + "...",
            'validator': self.validator,
            'signature': self.signature[:16] + "...",
            'hash': self.hash[:16] + "..."
        }
        
    def __str__(self):
        return f"Block #{self.index} by {self.validator}"


# ========== VALIDATOR КЛАСЫ ==========
class Validator:
    """Валидатор класы"""
    
    def __init__(self, name, initial_stake):
        self.name = name
        self.stake = initial_stake
        self.blocks_validated = 0
        self.total_fees_earned = 0
        
    def validate_block(self, fee=0):
        """Блок валидациялау"""
        self.blocks_validated += 1
        self.total_fees_earned += fee
        # Динамикалық stake артуы
        self.stake += fee
        
    def to_dict(self):
        return {
            'name': self.name,
            'stake': self.stake,
            'blocks_validated': self.blocks_validated,
            'total_fees': self.total_fees_earned
        }
        
    def __str__(self):
        return f"{self.name}: {self.stake} stake, {self.blocks_validated} блок"


# ========== PROOF OF STAKE BLOCKCHAIN ==========
class PoSBlockchain:
    """Proof of Stake блокчейны"""
    
    def __init__(self):
        self.chain = []
        self.validators = {}
        
    def add_validator(self, name, stake):
        """Жаңа валидатор қосу"""
        if stake <= 0:
            print(f"✗ Қате: {name} валидаторының stake 0-ден көп болуы керек")
            return False
            
        self.validators[name] = Validator(name, stake)
        print(f"✓ Валидатор қосылды: {name} ({stake} stake)")
        return True
        
    def create_genesis_block(self):
        """Genesis блокын жасау"""
        genesis = Block(0, ["Genesis Block"], "0", "System")
        self.chain.append(genesis)
        print("✓ Genesis блок жасалды")
        
    def add_block(self, transactions, fee=1.0):
        """
        Жаңа блок қосу
        
        Args:
            transactions: Транзакциялар тізімі
            fee: Валидаторға комиссия
        """
        if not self.validators:
            print("✗ Валидаторлар жоқ!")
            return None
            
        # Валидаторды таңдау
        validator_stakes = {v.name: v.stake for v in self.validators.values()}
        chosen_validator_name = select_validator(validator_stakes)
        
        if not chosen_validator_name:
            print("✗ Валидатор таңдалмады!")
            return None
            
        # Блок жасау
        previous_hash = self.chain[-1].hash if self.chain else "0"
        new_block = Block(
            len(self.chain),
            transactions,
            previous_hash,
            chosen_validator_name
        )
        
        # Блокты тізбекке қосу
        self.chain.append(new_block)
        
        # Валидаторды марапаттау
        validator = self.validators[chosen_validator_name]
        validator.validate_block(fee)
        
        print(f"✓ Блок #{new_block.index} жасалды: {chosen_validator_name}")
        return new_block
        
    def get_validator_stats(self):
        """Валидаторлар статистикасы"""
        stats = []
        for validator in self.validators.values():
            stats.append(validator.to_dict())
        return sorted(stats, key=lambda x: x['blocks_validated'], reverse=True)
        
    def export_to_json(self, filename):
        """JSON файлға экспорттау"""
        data = {
            'total_blocks': len(self.chain),
            'validators': self.get_validator_stats(),
            'blocks': [block.to_dict() for block in self.chain]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"✓ Блокчейн '{filename}' файлына экспортталды")
        
    def print_chain(self):
        """Блокчейнді шығару"""
        print("\n" + "="*70)
        print("PROOF OF STAKE БЛОКЧЕЙН")
        print("="*70)
        for block in self.chain:
            print(f"\nБлок #{block.index}")
            print(f"  Валидатор: {block.validator}")
            print(f"  Транзакциялар: {block.transactions}")
            print(f"  Hash: {block.hash[:32]}...")
            print(f"  Қолтаңба: {block.signature[:32]}...")
        print("="*70)


# ========== ВИЗУАЛИЗАЦИЯ ==========
def visualize_selection(validators, num_simulations=1000):
    """
    Валидатор таңдау ықтималдығын визуализациялау
    
    Args:
        validators: {name: stake} словары
        num_simulations: Симуляция саны
    """
    results = {name: 0 for name in validators.keys()}
    
    for _ in range(num_simulations):
        winner = select_validator(validators)
        if winner:
            results[winner] += 1
    
    print(f"\n{'Валидатор':<15} {'Stake':<10} {'Таңдалу саны':<15} {'Ықтималдық':<15}")
    print("-" * 60)
    
    for name in validators:
        stake = validators[name]
        count = results[name]
        probability = (count / num_simulations) * 100
        expected_prob = (stake / sum(validators.values())) * 100
        
        print(f"{name:<15} {stake:<10} {count:<15} {probability:.2f}% (күтілетін: {expected_prob:.2f}%)")


def compare_pow_pos():
    """PoW және PoS салыстыру"""
    print("\n" + "="*70)
    print("PROOF OF WORK vs PROOF OF STAKE")
    print("="*70)
    
    comparison = {
        'Аспект': ['Энергия', 'Жабдық', 'Децентрализация', 'Қауіпсіздік', 'Масштабтау', 'Шабуыл түрі'],
        'PoW': [
            'Өте жоғары (150+ TWh/жыл)',
            'ASIC, GPU қажет',
            'Mining pool орталықтандыру',
            '51% есептеу қуаты',
            'Төмен (~7 TPS Bitcoin)',
            '51% шабуыл'
        ],
        'PoS': [
            'Өте төмен (~0.01% PoW-дан)',
            'Қарапайы компьютер',
            'Stake pool орталықтандыру',
            '51% stake иелік ету',
            'Жоғары (~10,000+ TPS)',
            '51% stake шабуыл'
        ]
    }
    
    for i, aspect in enumerate(comparison['Аспект']):
        print(f"\n{aspect}:")
        print(f"  PoW: {comparison['PoW'][i]}")
        print(f"  PoS: {comparison['PoS'][i]}")
    
    print("\n" + "="*70)


# ========== ТЕСТІЛЕУ ==========
if __name__ == "__main__":
    print("="*70)
    print("PROOF OF STAKE СИМУЛЯЦИЯСЫ")
    print("="*70)
    
    # 1-тапсырма: Stake өзгерту симуляциясы
    print("\n1. Stake өзгерту симуляциясы:\n")
    
    validators_test1 = {"Alice": 50, "Bob": 30, "Carol": 20}
    visualize_selection(validators_test1, 1000)
    
    validators_test2 = {"Alice": 10, "Bob": 10, "Carol": 10}
    print("\n\nТең stake:")
    visualize_selection(validators_test2, 1000)
    
    validators_test3 = {"Alice": 90, "Bob": 5, "Carol": 5}
    print("\n\nAlice басым:")
    visualize_selection(validators_test3, 1000)
    
    # 2-тапсырма: 1000 блоктан тұратын тізбек
    print("\n\n2. 1000 блоктан тұратын блокчейн:\n")
    
    blockchain = PoSBlockchain()
    blockchain.create_genesis_block()
    
    blockchain.add_validator("Alice", 50)
    blockchain.add_validator("Bob", 30)
    blockchain.add_validator("Carol", 20)
    
    print("\n1000 блок жасау (бұл біраз уақыт алуы мүмкін)...")
    for i in range(1, 1001):
        blockchain.add_block([f"Transaction {i}"], fee=0.1)
        if i % 100 == 0:
            print(f"  Дайын: {i}/1000 блок")
    
    print("\n✓ 1000 блок жасалды!")
    
    # 3-тапсырма: Визуализация
    print("\n\n3. Валидаторлар статистикасы:")
    print(f"\n{'Валидатор':<15} {'Stake':<15} {'Блоктар':<15} {'Комиссия':<15}")
    print("-" * 60)
    
    for validator in blockchain.validators.values():
        print(f"{validator.name:<15} {validator.stake:<15.2f} {validator.blocks_validated:<15} ${validator.total_fees_earned:<15.2f}")
    
    # 4-тапсырма: Stake = 0 валидатор
    print("\n\n4. Stake = 0 валидатор тестісі:")
    blockchain.add_validator("Dave", 0)
    
    # 5-тапсырма: Динамикалық валидатор қосу
    print("\n\n5. Динамикалық валидатор қосу:")
    blockchain.add_validator("Eve", 25)
    blockchain.add_block(["Transaction with Eve"], fee=0.5)
    
    # 6-тапсырма: JSON экспорт
    print("\n\n6. JSON экспорт:")
    blockchain.export_to_json('pos_blockchain.json')
    
    # 7-тапсырма: Айналмалы әдіс (Round Robin)
    print("\n\n7. Айналмалы әдіс (Round Robin) vs PoS:")
    
    class RoundRobinPoS:
        def __init__(self, validators):
            self.validators = list(validators.keys())
            self.current_index = 0
            
        def select_next(self):
            validator = self.validators[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.validators)
            return validator
    
    rr = RoundRobinPoS(validators_test1)
    print("  Round Robin:")
    for _ in range(6):
        print(f"    {rr.select_next()}")
    
    # 8-тапсырма: Теориялық vs тәжірибелік ықтималдық
    print("\n\n8. Теориялық vs тәжірибелік ықтималдық:")
    validators_prob = {"Alice": 50, "Bob": 30, "Carol": 20}
    total = sum(validators_prob.values())
    
    print(f"\n  {'Валидатор':<15} {'Теориялық':<15} {'Тәжірибелік':<15}")
    print("  " + "-" * 45)
    
    for name, val in blockchain.validators.items():
        if name in ["Alice", "Bob", "Carol"]:
            theoretical = (validators_prob[name] / total) * 100
            practical = (val.blocks_validated / 1000) * 100
            print(f"  {name:<15} {theoretical:.2f}%{'':<9} {practical:.2f}%")
    
    # 9-тапсырма: Transaction fee
    print("\n\n9. Transaction fee есептеу:")
    print(f"  Барлық комиссия: ${sum(v.total_fees_earned for v in blockchain.validators.values()):.2f}")
    
    # 10-тапсырма: 5 валидатор симуляциясы
    print("\n\n10. 5 валидатор симуляциясы:")
    
    blockchain5 = PoSBlockchain()
    blockchain5.create_genesis_block()
    blockchain5.add_validator("V1", 100)
    blockchain5.add_validator("V2", 80)
    blockchain5.add_validator("V3", 60)
    blockchain5.add_validator("V4", 40)
    blockchain5.add_validator("V5", 20)
    
    for i in range(100):
        blockchain5.add_block([f"TX-{i}"], fee=0.1)
    
    print("\n  Нәтижелер:")
    for v in blockchain5.validators.values():
        print(f"    {v}")
    
    # 11-тапсырма: Криптографиялық хэш
    print("\n\n11. Криптографиялық хэш қолданып валидатор таңдау:")
    
    seed = "previous_block_hash_12345"
    for i in range(5):
        chosen = select_validator_crypto(validators_test1, seed + str(i))
        print(f"  Seed {i}: {chosen}")
    
    # 12-тапсырма: Қолтаңба
    print("\n\n12. Валидатор қолтаңбасы:")
    sample_block = blockchain.chain[-1]
    print(f"  Блок: {sample_block}")
    print(f"  Қолтаңба: {sample_block.signature}")
    
    # 13-тапсырма: PoS vs PoW салыстыру
    print("\n\n13. PoS vs PoW салыстыру:")
    compare_pow_pos()
    
    # 14-тапсырма: Динамикалық stake өзгеру
    print("\n\n14. Динамикалық stake өзгеру:")
    
    dynamic_bc = PoSBlockchain()
    dynamic_bc.create_genesis_block()
    dynamic_bc.add_validator("Miner1", 10)
    dynamic_bc.add_validator("Miner2", 10)
    
    print("\n  Бастапқы stake-тер:")
    for v in dynamic_bc.validators.values():
        print(f"    {v}")
    
    for i in range(20):
        dynamic_bc.add_block([f"TX-{i}"], fee=1.0)
    
    print("\n  20 блоктан кейінгі stake-тер:")
    for v in dynamic_bc.validators.values():
        print(f"    {v}")
    
    # 15-тапсырма: PoS артықшылықтары/кемшіліктері
    print("\n\n15. PoS артықшылықтары мен кемшіліктері:")
    
    print("\n  Артықшылықтары:")
    print("    ✓ Энергия тиімді (PoW-дан 99.95% аз)")
    print("    ✓ Қарапайым жабдық (қарапайым компьютер жеткілікті)")
    print("    ✓ Жоғары масштабтау (10,000+ TPS)")
    print("    ✓ Әділдік (stake = жауапкершілік)")
    print("    ✓ Орталықсыздандыру (кіру қарапайым)")
    
    print("\n  Кемшіліктері:")
    print("    ✗ 'Nothing at Stake' мәселесі")
    print("    ✗ Бай адамдар байиды (stake артады)")
    print("    ✗ Орталықтандыру қаупі (үлкен stake pool)")
    print("    ✗ Salкындық мерзімі (unbonding period)")
    print("    ✗ Stake slashing қаупі (қате әрекет үшін)")
    
    print("\n" + "="*70)
    print("БАРЛЫҚ ТАПСЫРМАЛАР ОРЫНДАЛДЫ ✓")
    print("="*70)
    
    # Соңғы блокчейнді шығару
    print("\n\nСоңғы 5 блок:")
    for block in blockchain.chain[-5:]:
        print(f"  {block}")

