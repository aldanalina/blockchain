import hashlib
import json
import time
import uuid
from urllib.parse import urlparse

import requests
from flask import Flask, jsonify, request, send_from_directory


def sha256_hex(value: str) -> str:
    """Хэшті есептеу (SHA-256)."""
    return hashlib.sha256(value.encode()).hexdigest()


class Blockchain:
    """Қарапайым PoW негізіндегі блокчейн."""

    def __init__(self, difficulty: int = 4):
        self.chain = []
        self.current_transactions = []
        self.nodes = set()
        self.difficulty = difficulty

        # Genesis блок
        self.new_block(proof=100, previous_hash="1")

    # ----- Негізгі құрылым -----
    def new_block(self, proof: int, previous_hash: str | None = None) -> dict:
        """Жаңа блок құру және тізбекке қосу."""
        block = {
            "index": len(self.chain) + 1,
            "timestamp": time.time(),
            "transactions": self.current_transactions,
            "proof": proof,
            "previous_hash": previous_hash or self.hash(self.chain[-1]),
        }

        self.current_transactions = []
        self.chain.append(block)
        return block

    def new_transaction(self, sender: str, recipient: str, amount: float) -> int:
        """Жаңа транзакция қосу."""
        if amount <= 0:
            raise ValueError("amount must be > 0")

        self.current_transactions.append(
            {
                "sender": sender,
                "recipient": recipient,
                "amount": amount,
                "timestamp": time.time(),
            }
        )
        return self.last_block["index"] + 1

    @staticmethod
    def hash(block: dict) -> str:
        """Блок хэші."""
        encoded = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded).hexdigest()

    @property
    def last_block(self) -> dict:
        return self.chain[-1]

    # ----- Proof of Work -----
    def proof_of_work(self, last_proof: int) -> int:
        """PoW: difficulty нөлдерге сәйкес келетін proof табу."""
        proof = 0
        target_prefix = "0" * self.difficulty
        while not self.valid_proof(last_proof, proof, target_prefix):
            proof += 1
        return proof

    @staticmethod
    def valid_proof(last_proof: int, proof: int, target_prefix: str) -> bool:
        guess = f"{last_proof}{proof}"
        guess_hash = sha256_hex(guess)
        return guess_hash.startswith(target_prefix)

    # ----- Таралған желі -----
    def register_node(self, address: str) -> None:
        """Жаңа түйінді тіркеу (http://192.168.0.5:5000)."""
        parsed = urlparse(address)
        node = parsed.netloc or parsed.path
        if not node:
            raise ValueError("Невалидный адрес узла")
        self.nodes.add(node)

    def valid_chain(self, chain: list[dict]) -> bool:
        """Басқа тізбектің дұрыстығын тексеру."""
        if not chain:
            return False

        for i in range(1, len(chain)):
            prev = chain[i - 1]
            block = chain[i]
            # previous_hash сәйкестігі
            if block["previous_hash"] != self.hash(prev):
                return False
            # proof дұрыстығы
            if not self.valid_proof(prev["proof"], block["proof"], "0" * self.difficulty):
                return False
        return True

    def resolve_conflicts(self) -> bool:
        """Longest-chain қағидасы бойынша консенсус."""
        neighbours = self.nodes
        new_chain = None
        max_length = len(self.chain)

        for node in neighbours:
            try:
                response = requests.get(f"http://{node}/chain", timeout=5)
            except Exception:
                continue

            if response.status_code != 200:
                continue

            data = response.json()
            length = data["length"]
            chain = data["chain"]

            if length > max_length and self.valid_chain(chain):
                max_length = length
                new_chain = chain

        if new_chain:
            self.chain = new_chain
            return True
        return False


# ----- Flask REST API -----
app = Flask(__name__)
node_identifier = str(uuid.uuid4()).replace("-", "")
blockchain = Blockchain(difficulty=4)

# ---------------- UI -----------------


@app.route("/ui")
def ui():
    """Қарапайым веб-интерфейс (HTML + JS)"""
    return send_from_directory(".", "ui.html")


@app.route("/ui.js")
def ui_js():
    return send_from_directory(".", "ui.js")


@app.route("/", methods=["GET"])
def index():
    return jsonify(
        {
            "message": "Мини-блокчейн API (PoW)",
            "node_id": node_identifier,
            "difficulty": blockchain.difficulty,
            "endpoints": {
                "GET /chain": "Толық тізбек",
                "GET /mine": "Жаңа блок майнинг",
                "POST /transactions/new": "Жаңа транзакция",
                "GET /pending": "Мемпул транзакциялары",
                "POST /nodes/register": "Көрші түйіндерді қосу",
                "GET /nodes/resolve": "Longest chain консенсус",
            },
        }
    ), 200


@app.route("/transactions/new", methods=["POST"])
def create_transaction():
    values = request.get_json(force=True, silent=True) or {}
    required = {"sender", "recipient", "amount"}
    if not required.issubset(values):
        return jsonify({"error": "sender, recipient, amount қажет"}), 400
    try:
        index = blockchain.new_transaction(
            values["sender"], values["recipient"], float(values["amount"])
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({"message": f"Транзакция блокқа қойылды #{index}"}), 201


@app.route("/pending", methods=["GET"])
def pending():
    return jsonify({"count": len(blockchain.current_transactions), "transactions": blockchain.current_transactions}), 200


@app.route("/mine", methods=["GET"])
def mine():
    last_block = blockchain.last_block
    last_proof = last_block["proof"]
    proof = blockchain.proof_of_work(last_proof)

    # Майнерге сыйақы
    blockchain.new_transaction(sender="0", recipient=node_identifier, amount=1)

    block = blockchain.new_block(proof, previous_hash=blockchain.hash(last_block))

    response = {
        "message": "Жаңа блок майнингтелді",
        "index": block["index"],
        "transactions": block["transactions"],
        "proof": block["proof"],
        "previous_hash": block["previous_hash"],
    }
    return jsonify(response), 200


@app.route("/chain", methods=["GET"])
def full_chain():
    return jsonify({"chain": blockchain.chain, "length": len(blockchain.chain)}), 200


@app.route("/nodes/register", methods=["POST"])
def register_nodes():
    values = request.get_json(force=True, silent=True) or {}
    nodes = values.get("nodes")
    if not nodes or not isinstance(nodes, list):
        return jsonify({"error": "nodes тізімі қажет"}), 400

    for node in nodes:
        try:
            blockchain.register_node(node)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

    return jsonify({"message": "Түйіндер қосылды", "total_nodes": list(blockchain.nodes)}), 201


@app.route("/nodes/resolve", methods=["GET"])
def consensus():
    replaced = blockchain.resolve_conflicts()
    if replaced:
        return jsonify({"message": "Тізбек ауыстырылды (longest-chain)", "new_chain": blockchain.chain}), 200
    return jsonify({"message": "Өз тізбегі ең ұзын", "chain": blockchain.chain}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "blocks": len(blockchain.chain), "pending": len(blockchain.current_transactions)}), 200


if __name__ == "__main__":
    print("=" * 60)
    print("Мини-блокчейн REST API (PoW)")
    print("Порт: 5000")
    print("Эндпоинттер:")
    print("  GET  /mine              - Жаңа блок майнинг")
    print("  POST /transactions/new  - Транзакция қосу")
    print("  GET  /chain             - Толық тізбек")
    print("  POST /nodes/register    - Түйіндер қосу")
    print("  GET  /nodes/resolve     - Консенсус (longest chain)")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5001, debug=True)

