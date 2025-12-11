import hashlib

text1 = "Blockchain"
text2 = "Blockchain!"

hash1 = hashlib.sha256(text1.encode()).hexdigest()
hash2 = hashlib.sha256(text2.encode()).hexdigest()

print("Text 1:", text1)
print("Hash 1:", hash1)
print("Text 2:", text2)
print("Hash 2:", hash2)

import json
import time

class Block:
    def __init__(self, index, transactions, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

# Тест
b1 = Block(1, ["Alice -> Bob: 10"], "0")
print("Блок:", b1.__dict__)
