from flask import Flask, request, jsonify
import datetime
import os
import json

app = Flask(__name__)

DB_FOLDER = '../shared_database'
os.makedirs(DB_FOLDER, exist_ok=True)

CARDS_FILE = os.path.join(DB_FOLDER, 'bazacart.txt')
TERMINALS_FILE = os.path.join(DB_FOLDER, 'bazatermenalov.txt')
HISTORY_FILE = os.path.join(DB_FOLDER, 'istoriyaperevodov.txt')
REPORTS_JSON_FILE = os.path.join(DB_FOLDER, 'reports.json')  # JSON!

def init_db():
    if not os.path.exists(CARDS_FILE) or os.path.getsize(CARDS_FILE) == 0:
        with open(CARDS_FILE, 'w', encoding='utf-8') as f:
            f.write("1111222233334444|Иван Петров|50000.0|0|1234\n")
            f.write("5555666677778888|Мария Сидорова|120000.0|0|5678\n")
            f.write("9999000011112222|Алексей Иванов|7500.0|0|9012\n")
            f.write("4444555566667777|Елена Смирнова|250000.0|0|3456\n")
            f.write("7777888899990000|Дмитрий Козлов|32000.0|0|7890\n")
    
    if not os.path.exists(TERMINALS_FILE) or os.path.getsize(TERMINALS_FILE) == 0:
        with open(TERMINALS_FILE, 'w', encoding='utf-8') as f:
            f.write("SBR-ATM-001|ТЦ Мега, Москва|active|0|450000\n")
            f.write("SBR-ATM-002|Ул. Ленина 15, СПб|active|1|780000\n")
            f.write("SBR-ATM-003|Аэропорт Домодедово|active|0|320000\n")
    
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            f.write("2026-07-27 10:00:00|СИСТЕМА|Инициализация API|0|OK\n")
    
    # ИНИЦИАЛИЗАЦИЯ JSON
    if not os.path.exists(REPORTS_JSON_FILE):
        with open(REPORTS_JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump({"reports": []}, f, ensure_ascii=False, indent=2)

init_db()

def read_cards():
    cards = []
    with open(CARDS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                parts = line.strip().split('|')
                cards.append({
                    'number': parts[0],
                    'owner': parts[1],
                    'balance': float(parts[2]),
                    'blocked': parts[3] == '1',
                    'pin': parts[4] if len(parts) > 4 else '1234'
                })
    return cards

def write_cards(cards):
    with open(CARDS_FILE, 'w', encoding='utf-8') as f:
        for card in cards:
            f.write(f"{card['number']}|{card['owner']}|{card['balance']}|{1 if card['blocked'] else 0}|{card['pin']}\n")

def read_terminals():
    terminals = []
    with open(TERMINALS_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                parts = line.strip().split('|')
                terminals.append({
                    'id': parts[0],
                    'address': parts[1],
                    'status': parts[2],
                    'need_collect': parts[3] == '1',
                    'cash': float(parts[4]) if len(parts) > 4 else 0
                })
    return terminals

def write_terminals(terminals):
    with open(TERMINALS_FILE, 'w', encoding='utf-8') as f:
        for t in terminals:
            f.write(f"{t['id']}|{t['address']}|{t['status']}|{1 if t['need_collect'] else 0}|{t['cash']}\n")

def add_history(card_num, operation, amount, status):
    with open(HISTORY_FILE, 'a', encoding='utf-8') as f:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"{timestamp}|{card_num}|{operation}|{amount}|{status}\n")

# --- ФУНКЦИИ ДЛЯ РАБОТЫ С JSON ЖАЛОБАМИ ---
def add_report(from_card, to_card, reason, amount):
    """Добавляет жалобу в JSON"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(REPORTS_JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    new_report = {
        'id': len(data['reports']) + 1,
        'time': timestamp,
        'from': from_card,
        'to': to_card,
        'reason': reason,
        'amount': amount,
        'status': 'новая'
    }
    data['reports'].append(new_report)
    
    with open(REPORTS_JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ [API] Жалоба #{new_report['id']} сохранена: {from_card} -> {to_card}")
    return new_report

# --- API ЭНДПОИНТЫ ---
@app.route('/api/terminal/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'online',
        'version': '1.0',
        'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route('/api/terminal/check_card', methods=['POST'])
def check_card():
    data = request.json
    card_number = data.get('card_number')
    pin = data.get('pin')
    
    if not card_number or not pin:
        return jsonify({'success': False, 'error': 'Не все данные переданы'})
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if card['blocked']:
                add_history(card_number, 'Попытка входа', 0, 'Карта заблокирована')
                return jsonify({'success': False, 'error': 'Карта заблокирована'})
            if card['pin'] == pin:
                add_history(card_number, 'Вход в терминал', 0, 'Успешно')
                return jsonify({
                    'success': True,
                    'owner': card['owner'],
                    'balance': card['balance'],
                    'card_number': card['number']
                })
            else:
                add_history(card_number, 'Ошибка PIN', 0, 'Неверный PIN')
                return jsonify({'success': False, 'error': 'Неверный PIN-код'})
    
    add_history(card_number, 'Попытка входа', 0, 'Карта не найдена')
    return jsonify({'success': False, 'error': 'Карта не найдена'})

@app.route('/api/terminal/withdraw', methods=['POST'])
def withdraw():
    data = request.json
    card_number = data.get('card_number')
    amount = float(data.get('amount', 0))
    terminal_id = data.get('terminal_id', 'SBR-ATM-001')
    
    if amount <= 0:
        return jsonify({'success': False, 'error': 'Сумма должна быть больше 0'})
    if amount % 100 != 0:
        return jsonify({'success': False, 'error': 'Сумма должна быть кратна 100'})
    if amount < 100:
        return jsonify({'success': False, 'error': 'Минимальная сумма 100 ₽'})
    
    cards = read_cards()
    terminals = read_terminals()
    
    card_idx = None
    for i, card in enumerate(cards):
        if card['number'] == card_number:
            card_idx = i
            break
    
    if card_idx is None:
        return jsonify({'success': False, 'error': 'Карта не найдена'})
    
    if cards[card_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта заблокирована'})
    
    if cards[card_idx]['balance'] < amount:
        return jsonify({'success': False, 'error': f'Недостаточно средств. Доступно: {cards[card_idx]["balance"]:,.2f} ₽'})
    
    term_idx = None
    for i, term in enumerate(terminals):
        if term['id'] == terminal_id:
            term_idx = i
            break
    
    if term_idx is None:
        return jsonify({'success': False, 'error': 'Терминал не найден'})
    
    if terminals[term_idx]['status'] != 'active':
        return jsonify({'success': False, 'error': f'Терминал неактивен. Статус: {terminals[term_idx]["status"]}'})
    
    if terminals[term_idx]['cash'] < amount:
        return jsonify({'success': False, 'error': f'В терминале недостаточно наличных. Доступно: {terminals[term_idx]["cash"]:,.2f} ₽'})
    
    cards[card_idx]['balance'] -= amount
    terminals[term_idx]['cash'] -= amount
    
    if terminals[term_idx]['cash'] < 100000:
        terminals[term_idx]['need_collect'] = True
    
    write_cards(cards)
    write_terminals(terminals)
    add_history(card_number, f'Снятие в {terminal_id}', amount, 'Успешно')
    
    return jsonify({
        'success': True,
        'message': f'Выдано {amount:,.2f} ₽',
        'new_balance': cards[card_idx]['balance'],
        'terminal_cash': terminals[term_idx]['cash'],
        'need_collect': terminals[term_idx]['need_collect']
    })

@app.route('/api/terminal/deposit', methods=['POST'])
def deposit():
    data = request.json
    card_number = data.get('card_number')
    amount = float(data.get('amount', 0))
    terminal_id = data.get('terminal_id', 'SBR-ATM-001')
    
    if amount <= 0:
        return jsonify({'success': False, 'error': 'Сумма должна быть больше 0'})
    
    cards = read_cards()
    terminals = read_terminals()
    
    card_idx = None
    for i, card in enumerate(cards):
        if card['number'] == card_number:
            card_idx = i
            break
    
    if card_idx is None:
        return jsonify({'success': False, 'error': 'Карта не найдена'})
    
    if cards[card_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта заблокирована'})
    
    term_idx = None
    for i, term in enumerate(terminals):
        if term['id'] == terminal_id:
            term_idx = i
            break
    
    if term_idx is None:
        return jsonify({'success': False, 'error': 'Терминал не найден'})
    
    if terminals[term_idx]['status'] != 'active':
        return jsonify({'success': False, 'error': 'Терминал неактивен'})
    
    cards[card_idx]['balance'] += amount
    terminals[term_idx]['cash'] += amount
    
    write_cards(cards)
    write_terminals(terminals)
    add_history(card_number, f'Пополнение в {terminal_id}', amount, 'Успешно')
    
    return jsonify({
        'success': True,
        'message': f'Карта пополнена на {amount:,.2f} ₽',
        'new_balance': cards[card_idx]['balance']
    })

@app.route('/api/terminal/balance', methods=['POST'])
def balance():
    data = request.json
    card_number = data.get('card_number')
    
    if not card_number:
        return jsonify({'success': False, 'error': 'Номер карты не передан'})
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if card['blocked']:
                return jsonify({'success': False, 'error': 'Карта заблокирована'})
            add_history(card_number, 'Запрос баланса', 0, 'Успешно')
            return jsonify({
                'success': True,
                'balance': card['balance'],
                'owner': card['owner'],
                'card_number': card['number']
            })
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

# --- ЖАЛОБА ИЗ БАНКОМАТА (СОХРАНЯЕТ В JSON) ---
@app.route('/api/terminal/report', methods=['POST'])
def report():
    data = request.json
    from_card = data.get('from_card')
    to_card = data.get('to_card')
    reason = data.get('reason', 'Без причины')
    amount = float(data.get('amount', 0))
    
    if not from_card or not to_card:
        return jsonify({'success': False, 'error': 'Не все данные переданы'})
    
    cards = read_cards()
    from_idx = None
    for i, card in enumerate(cards):
        if card['number'] == from_card:
            from_idx = i
            break
    
    if from_idx is None:
        return jsonify({'success': False, 'error': 'Карта отправителя не найдена'})
    
    if cards[from_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта заблокирована'})
    
    # СОХРАНЯЕМ В JSON
    new_report = add_report(from_card, to_card, reason, amount)
    add_history(from_card, f'Жалоба из терминала на {to_card}: {reason}', amount, 'Отправлено')
    
    return jsonify({
        'success': True,
        'message': f'Жалоба #{new_report["id"]} отправлена!',
        'reason': reason,
        'report_id': new_report['id']
    })

@app.route('/api/terminal/history', methods=['POST'])
def get_history():
    data = request.json
    card_number = data.get('card_number')
    limit = data.get('limit', 10)
    
    if not card_number:
        return jsonify({'success': False, 'error': 'Номер карты не передан'})
    
    history = []
    with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines[-limit*3:]:
            if line.strip():
                parts = line.strip().split('|')
                if len(parts) >= 5 and card_number in parts[1]:
                    try:
                        amount = float(parts[3]) if parts[3].replace('.', '').replace('-', '').isdigit() else 0
                    except:
                        amount = 0
                    history.append({
                        'time': parts[0],
                        'operation': parts[2],
                        'amount': amount,
                        'status': parts[4]
                    })
    
    return jsonify({
        'success': True,
        'history': history[::-1]
    })

@app.route('/api/terminal/terminals', methods=['GET'])
def get_terminals():
    terminals = read_terminals()
    return jsonify({
        'success': True,
        'terminals': terminals
    })

if __name__ == '__main__':
    print("=" * 50)
    print("🏦 API БАНКОМАТА СБЕРБАНК")
    print("=" * 50)
    print(f"📁 БД: {os.path.abspath(DB_FOLDER)}")
    print(f"🚀 Сервер запущен на порту 5001")
    print(f"🔗 Проверка: http://localhost:5001/api/terminal/status")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5001)