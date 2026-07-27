from flask import Flask, render_template, request, jsonify
import datetime
import os
import json

app = Flask(__name__)
app.secret_key = 'sberbank_secret_key_2026'

DB_FOLDER = '../shared_database'
os.makedirs(DB_FOLDER, exist_ok=True)

CARDS_FILE = os.path.join(DB_FOLDER, 'bazacart.txt')
TERMINALS_FILE = os.path.join(DB_FOLDER, 'bazatermenalov.txt')
BANNED_TERMINALS_FILE = os.path.join(DB_FOLDER, 'zabanennietermenali.txt')
HISTORY_FILE = os.path.join(DB_FOLDER, 'istoriyaperevodov.txt')
REPORTS_JSON_FILE = os.path.join(DB_FOLDER, 'reports.json')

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
            f.write("2026-07-27 10:00:00|СИСТЕМА|Инициализация|0|OK\n")
    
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

def add_report(from_card, to_card, reason, amount):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("=" * 60)
    print("📨 [WEB] ПОЛУЧЕНА НОВАЯ ЖАЛОБА!")
    print(f"   От: {from_card}")
    print(f"   На: {to_card}")
    print(f"   Причина: {reason}")
    print("=" * 60)
    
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
    
    print(f"✅ [WEB] ЖАЛОБА #{new_report['id']} СОХРАНЕНА!")
    print("=" * 60)
    
    return new_report

def get_reports():
    """ЧИТАЕТ ЖАЛОБЫ ИЗ JSON И ВЫВОДИТ В КОНСОЛЬ"""
    print("=" * 60)
    print("📨 [WEB] ЗАПРОС НА ПОЛУЧЕНИЕ ЖАЛОБ")
    print(f"   Файл: {REPORTS_JSON_FILE}")
    print(f"   Существует: {os.path.exists(REPORTS_JSON_FILE)}")
    
    if not os.path.exists(REPORTS_JSON_FILE):
        print("❌ [WEB] ФАЙЛ НЕ СУЩЕСТВУЕТ!")
        print("=" * 60)
        return []
    
    try:
        with open(REPORTS_JSON_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        reports = data.get('reports', [])
        print(f"✅ [WEB] ЗАГРУЖЕНО ЖАЛОБ: {len(reports)}")
        
        if len(reports) > 0:
            print("   Последняя жалоба:")
            last = reports[-1]
            print(f"     ID: {last.get('id')}")
            print(f"     От: {last.get('from')}")
            print(f"     На: {last.get('to')}")
            print(f"     Причина: {last.get('reason')}")
        else:
            print("   ⚠️ Жалоб нет")
        
        print("=" * 60)
        return reports[-50:]
        
    except Exception as e:
        print(f"❌ [WEB] ОШИБКА ЧТЕНИЯ: {e}")
        print("=" * 60)
        return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/dashboard')
def dashboard():
    cards = read_cards()
    terminals = read_terminals()
    reports = get_reports()
    
    return jsonify({
        'cards': cards,
        'terminals': terminals,
        'reports': reports,
        'stats': {
            'total_balance': sum(c['balance'] for c in cards),
            'cards_count': len(cards),
            'active_terminals': sum(1 for t in terminals if t['status'] == 'active'),
            'need_collect': sum(1 for t in terminals if t['need_collect']),
            'reports_count': len(reports)
        }
    })

# --- БЛОКИРОВКА КАРТ ---
@app.route('/api/block_card', methods=['POST'])
def block_card():
    data = request.json
    card_number = data.get('card_number')
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if card['blocked']:
                return jsonify({'success': False, 'error': 'Карта уже заблокирована'})
            card['blocked'] = True
            write_cards(cards)
            add_history(card_number, 'Блокировка карты', 0, 'Успешно')
            return jsonify({'success': True, 'message': f'Карта {card_number} заблокирована'})
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

@app.route('/api/unblock_card', methods=['POST'])
def unblock_card():
    data = request.json
    card_number = data.get('card_number')
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if not card['blocked']:
                return jsonify({'success': False, 'error': 'Карта не заблокирована'})
            card['blocked'] = False
            write_cards(cards)
            add_history(card_number, 'Разблокировка карты', 0, 'Успешно')
            return jsonify({'success': True, 'message': f'Карта {card_number} разблокирована'})
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

# --- БЛОКИРОВКА ТЕРМИНАЛОВ ---
@app.route('/api/block_terminal', methods=['POST'])
def block_terminal():
    data = request.json
    terminal_id = data.get('terminal_id')
    reason = data.get('reason', 'Нарушение')
    
    terminals = read_terminals()
    for t in terminals:
        if t['id'] == terminal_id:
            if t['status'] == 'blocked':
                return jsonify({'success': False, 'error': 'Терминал уже заблокирован'})
            t['status'] = 'blocked'
            write_terminals(terminals)
            
            with open(BANNED_TERMINALS_FILE, 'a', encoding='utf-8') as f:
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"{terminal_id}|{reason}|{timestamp}\n")
            
            add_history('СИСТЕМА', f'Блокировка терминала {terminal_id}', 0, 'Успешно')
            return jsonify({'success': True, 'message': f'Терминал {terminal_id} заблокирован'})
    
    return jsonify({'success': False, 'error': 'Терминал не найден'})

@app.route('/api/unblock_terminal', methods=['POST'])
def unblock_terminal():
    data = request.json
    terminal_id = data.get('terminal_id')
    
    terminals = read_terminals()
    for t in terminals:
        if t['id'] == terminal_id:
            if t['status'] != 'blocked':
                return jsonify({'success': False, 'error': 'Терминал не заблокирован'})
            t['status'] = 'active'
            write_terminals(terminals)
            add_history('СИСТЕМА', f'Разблокировка терминала {terminal_id}', 0, 'Успешно')
            return jsonify({'success': True, 'message': f'Терминал {terminal_id} разблокирован'})
    
    return jsonify({'success': False, 'error': 'Терминал не найден'})

# --- ОБНУЛЕНИЕ БАЛАНСА ---
@app.route('/api/reset_balance', methods=['POST'])
def reset_balance():
    data = request.json
    card_number = data.get('card_number')
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            old_balance = card['balance']
            card['balance'] = 0
            write_cards(cards)
            add_history(card_number, f'Обнуление баланса (было {old_balance})', 0, 'Успешно')
            return jsonify({
                'success': True,
                'message': f'Баланс карты {card_number} обнулён',
                'old_balance': old_balance,
                'new_balance': 0
            })
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

# --- ИНКАССАЦИЯ ---
@app.route('/api/collect_cash', methods=['POST'])
def collect_cash():
    data = request.json
    terminal_id = data.get('terminal_id')
    
    terminals = read_terminals()
    for t in terminals:
        if t['id'] == terminal_id:
            if t['status'] == 'blocked':
                return jsonify({'success': False, 'error': 'Терминал заблокирован'})
            t['need_collect'] = False
            t['cash'] = 1000000
            write_terminals(terminals)
            add_history('СИСТЕМА', f'Инкассация {terminal_id}', 1000000, 'Успешно')
            return jsonify({
                'success': True,
                'message': f'Инкассация {terminal_id} выполнена',
                'new_cash': t['cash']
            })
    
    return jsonify({'success': False, 'error': 'Терминал не найден'})

# --- ПЕРЕВОДЫ ---
@app.route('/api/transfer', methods=['POST'])
def transfer():
    data = request.json
    from_card = data.get('from_card')
    to_card = data.get('to_card')
    amount = float(data.get('amount', 0))
    
    cards = read_cards()
    
    from_idx = next((i for i, c in enumerate(cards) if c['number'] == from_card), None)
    to_idx = next((i for i, c in enumerate(cards) if c['number'] == to_card), None)
    
    if from_idx is None or to_idx is None:
        return jsonify({'success': False, 'error': 'Карта не найдена'})
    
    if cards[from_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта отправителя заблокирована'})
    
    if cards[to_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта получателя заблокирована'})
    
    if cards[from_idx]['balance'] < amount:
        return jsonify({'success': False, 'error': 'Недостаточно средств'})
    
    cards[from_idx]['balance'] -= amount
    cards[to_idx]['balance'] += amount
    write_cards(cards)
    
    add_history(from_card, f'Перевод на {to_card}', amount, 'Успешно')
    add_history(to_card, f'Перевод от {from_card}', amount, 'Успешно')
    
    return jsonify({'success': True, 'message': f'Перевод {amount} руб. выполнен'})

# --- ОТПРАВКА ЖАЛОБЫ ИЗ АДМИНКИ ---
@app.route('/api/send_report', methods=['POST'])
def send_report():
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
    
    new_report = add_report(from_card, to_card, reason, amount)
    add_history(from_card, f'Жалоба на {to_card}: {reason}', amount, 'Отправлено')
    
    return jsonify({
        'success': True,
        'message': f'Жалоба #{new_report["id"]} отправлена!',
        'report': new_report
    })

# --- API ДЛЯ БАНКОМАТА ---
@app.route('/api/terminal/check_card', methods=['POST'])
def terminal_check_card():
    data = request.json
    card_number = data.get('card_number')
    pin = data.get('pin')
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if card['blocked']:
                return jsonify({'success': False, 'error': 'Карта заблокирована'})
            if card['pin'] == pin:
                add_history(card_number, 'Вход в терминал', 0, 'Успешно')
                return jsonify({
                    'success': True,
                    'owner': card['owner'],
                    'balance': card['balance']
                })
            else:
                add_history(card_number, 'Ошибка PIN', 0, 'Неверный PIN')
                return jsonify({'success': False, 'error': 'Неверный PIN-код'})
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

@app.route('/api/terminal/withdraw', methods=['POST'])
def terminal_withdraw():
    data = request.json
    card_number = data.get('card_number')
    amount = float(data.get('amount', 0))
    terminal_id = data.get('terminal_id', 'SBR-ATM-001')
    
    cards = read_cards()
    terminals = read_terminals()
    
    card_idx = next((i for i, c in enumerate(cards) if c['number'] == card_number), None)
    if card_idx is None:
        return jsonify({'success': False, 'error': 'Карта не найдена'})
    
    if cards[card_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта заблокирована'})
    
    if cards[card_idx]['balance'] < amount:
        return jsonify({'success': False, 'error': 'Недостаточно средств'})
    
    term_idx = next((i for i, t in enumerate(terminals) if t['id'] == terminal_id), None)
    if term_idx is None:
        return jsonify({'success': False, 'error': 'Терминал не найден'})
    
    if terminals[term_idx]['status'] != 'active':
        return jsonify({'success': False, 'error': 'Терминал неактивен'})
    
    if terminals[term_idx]['cash'] < amount:
        return jsonify({'success': False, 'error': 'В терминале недостаточно наличных'})
    
    cards[card_idx]['balance'] -= amount
    terminals[term_idx]['cash'] -= amount
    
    if terminals[term_idx]['cash'] < 100000:
        terminals[term_idx]['need_collect'] = True
    
    write_cards(cards)
    write_terminals(terminals)
    add_history(card_number, f'Снятие в {terminal_id}', amount, 'Успешно')
    
    return jsonify({
        'success': True,
        'message': f'Выдано {amount} руб.',
        'new_balance': cards[card_idx]['balance'],
        'terminal_cash': terminals[term_idx]['cash']
    })

@app.route('/api/terminal/deposit', methods=['POST'])
def terminal_deposit():
    data = request.json
    card_number = data.get('card_number')
    amount = float(data.get('amount', 0))
    terminal_id = data.get('terminal_id', 'SBR-ATM-001')
    
    cards = read_cards()
    terminals = read_terminals()
    
    card_idx = next((i for i, c in enumerate(cards) if c['number'] == card_number), None)
    if card_idx is None:
        return jsonify({'success': False, 'error': 'Карта не найдена'})
    
    if cards[card_idx]['blocked']:
        return jsonify({'success': False, 'error': 'Карта заблокирована'})
    
    term_idx = next((i for i, t in enumerate(terminals) if t['id'] == terminal_id), None)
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
        'message': f'Карта пополнена на {amount} руб.',
        'new_balance': cards[card_idx]['balance']
    })

@app.route('/api/terminal/balance', methods=['POST'])
def terminal_balance():
    data = request.json
    card_number = data.get('card_number')
    
    cards = read_cards()
    for card in cards:
        if card['number'] == card_number:
            if card['blocked']:
                return jsonify({'success': False, 'error': 'Карта заблокирована'})
            add_history(card_number, 'Запрос баланса', 0, 'Успешно')
            return jsonify({
                'success': True,
                'balance': card['balance'],
                'owner': card['owner']
            })
    
    return jsonify({'success': False, 'error': 'Карта не найдена'})

@app.route('/api/terminal/report', methods=['POST'])
def terminal_report():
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
    
    new_report = add_report(from_card, to_card, reason, amount)
    add_history(from_card, f'Жалоба из терминала на {to_card}: {reason}', amount, 'Отправлено')
    
    return jsonify({
        'success': True,
        'message': f'Жалоба #{new_report["id"]} отправлена!',
        'reason': reason
    })

@app.route('/api/terminal/history', methods=['POST'])
def terminal_history():
    data = request.json
    card_number = data.get('card_number')
    limit = data.get('limit', 10)
    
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

if __name__ == '__main__':
    print("=" * 60)
    print("🏦 ВЕБ-ИНТЕРФЕЙС СБЕРБАНКА")
    print("=" * 60)
    print(f"📁 Папка БД: {os.path.abspath(DB_FOLDER)}")
    print(f"📁 Файл жалоб: {REPORTS_JSON_FILE}")
    print(f"🚀 Сервер запущен на порту 5000")
    print(f"🔗 Открыть: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)