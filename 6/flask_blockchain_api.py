# Зертханалық жұмыс 6 - Flask API арқылы транзакцияларды басқару

from flask import Flask, jsonify, request
from transaction import Transaction, TransactionPool
import json

app = Flask(__name__)
pool = TransactionPool()

# CORS қолдау (Development үшін)
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,DELETE')
    return response


@app.route('/')
def index():
    """Негізгі бет - API мәліметтері"""
    return jsonify({
        'name': 'Blockchain Transaction API',
        'version': '1.0',
        'endpoints': {
            'GET /': 'API мәліметтері',
            'POST /transactions/new': 'Жаңа транзакция жасау',
            'GET /transactions': 'Барлық транзакцияларды алу',
            'GET /transactions/<txid>': 'TxID бойынша транзакция табу',
            'GET /transactions/sender/<sender>': 'Жіберуші бойынша транзакциялар',
            'GET /transactions/recipient/<recipient>': 'Алушы бойынша транзакциялар',
            'GET /stats': 'Статистика',
            'DELETE /transactions': 'Барлық транзакцияларды өшіру'
        }
    }), 200


@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    """Жаңа транзакция жасау"""
    try:
        values = request.get_json()
        
        # Міндетті өрістерді тексеру
        required = ['sender', 'recipient', 'amount']
        if not all(k in values for k in required):
            return jsonify({'error': 'Міндетті өрістер жетіспейді: sender, recipient, amount'}), 400
        
        # Транзакция жасау
        message = values.get('message', '')
        tx = Transaction(
            values['sender'],
            values['recipient'],
            float(values['amount']),
            message
        )
        
        # Пулға қосу
        pool.add_transaction(tx)
        
        return jsonify({
            'message': 'Транзакция сәтті жасалды',
            'transaction': tx.to_dict()
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Қате: {str(e)}'}), 500


@app.route('/transactions', methods=['GET'])
def get_transactions():
    """Барлық транзакцияларды алу"""
    # Query параметрлері
    sort_by = request.args.get('sort_by', 'timestamp')
    order = request.args.get('order', 'desc')
    
    txs = pool.get_all()
    
    # Сұрыптау
    if sort_by == 'amount':
        txs = pool.sort_by_amount(reverse=(order == 'desc'))
    elif sort_by == 'timestamp':
        txs = pool.sort_by_timestamp()
        if order == 'desc':
            txs = list(reversed(txs))
    
    return jsonify({
        'total': len(txs),
        'transactions': [tx.to_dict() for tx in txs]
    }), 200


@app.route('/transactions/<txid>', methods=['GET'])
def get_transaction(txid):
    """TxID бойынша транзакция табу"""
    tx = pool.find_by_txid(txid)
    
    if tx:
        return jsonify(tx.to_dict()), 200
    else:
        return jsonify({'error': 'Транзакция табылмады'}), 404


@app.route('/transactions/sender/<sender>', methods=['GET'])
def get_by_sender(sender):
    """Жіберуші бойынша транзакциялар"""
    txs = pool.get_by_sender(sender)
    
    return jsonify({
        'sender': sender,
        'total': len(txs),
        'transactions': [tx.to_dict() for tx in txs]
    }), 200


@app.route('/transactions/recipient/<recipient>', methods=['GET'])
def get_by_recipient(recipient):
    """Алушы бойынша транзакциялар"""
    txs = pool.get_by_recipient(recipient)
    
    return jsonify({
        'recipient': recipient,
        'total': len(txs),
        'transactions': [tx.to_dict() for tx in txs]
    }), 200


@app.route('/stats', methods=['GET'])
def get_stats():
    """Статистика"""
    all_txs = pool.get_all()
    
    # Жіберушілер бойынша топтау
    senders = {}
    for tx in all_txs:
        senders[tx.sender] = senders.get(tx.sender, 0) + 1
    
    # Алушылар бойынша топтау
    recipients = {}
    for tx in all_txs:
        recipients[tx.recipient] = recipients.get(tx.recipient, 0) + 1
    
    return jsonify({
        'total_transactions': len(all_txs),
        'total_amount': pool.get_total_amount(),
        'total_fees': pool.get_total_fees(),
        'unique_senders': len(senders),
        'unique_recipients': len(recipients),
        'top_senders': sorted(senders.items(), key=lambda x: x[1], reverse=True)[:5],
        'top_recipients': sorted(recipients.items(), key=lambda x: x[1], reverse=True)[:5]
    }), 200


@app.route('/transactions', methods=['DELETE'])
def clear_transactions():
    """Барлық транзакцияларды өшіру"""
    count = len(pool)
    pool.clear()
    
    return jsonify({
        'message': f'{count} транзакция өшірілді'
    }), 200


@app.route('/export/csv', methods=['GET'])
def export_csv():
    """CSV форматта экспорттау"""
    filename = 'transactions_export.csv'
    pool.export_to_csv(filename)
    
    return jsonify({
        'message': f'Транзакциялар {filename} файлына экспортталды',
        'filename': filename
    }), 200


if __name__ == '__main__':
    print("="*60)
    print("BLOCKCHAIN TRANSACTION API")
    print("="*60)
    print("API мекенжайы: http://127.0.0.1:5000")
    print()
    print("Қолжетімді endpoint-тар:")
    print("  POST   /transactions/new     - Жаңа транзакция")
    print("  GET    /transactions         - Барлық транзакциялар")
    print("  GET    /transactions/<txid>  - TxID бойынша іздеу")
    print("  GET    /stats                - Статистика")
    print("  DELETE /transactions         - Барлығын өшіру")
    print()
    print("Curl мысалдары:")
    print("  # Жаңа транзакция:")
    print('  curl -X POST -H "Content-Type: application/json" \\')
    print('    -d \'{"sender":"Alice","recipient":"Bob","amount":15}\' \\')
    print('    http://127.0.0.1:5000/transactions/new')
    print()
    print("  # Барлық транзакцияларды алу:")
    print('  curl http://127.0.0.1:5000/transactions')
    print()
    print("="*60)
    
    app.run(debug=True, port=5000)

