import tkinter as tk
from tkinter import messagebox
import requests

API_URL = 'http://localhost:5001/api/terminal'
TERMINAL_ID = 'SBR-ATM-001'

class SberbankATM:
    def __init__(self, root):
        self.root = root
        self.root.title("🏦 СБЕРБАНК - БАНКОМАТ")
        self.root.geometry("600x750")
        self.root.configure(bg='#003366')
        self.root.resizable(False, False)
        
        self.card_number = None
        self.owner = None
        self.balance = 0
        self.pin_attempts = 0
        
        self.create_ui()
        self.show_main_screen()
    
    def create_ui(self):
        self.header = tk.Frame(self.root, bg='#003366', height=80)
        self.header.pack(fill='x')
        
        logo = tk.Label(self.header, text="СБЕРБАНК", 
                       font=('Arial', 26, 'bold'), 
                       fg='#FFD700', bg='#003366')
        logo.pack(pady=15)
        
        self.term_label = tk.Label(self.header, text=f"Терминал: {TERMINAL_ID}", 
                                   font=('Arial', 10), fg='#88CCFF', bg='#003366')
        self.term_label.pack()
        
        self.screen_container = tk.Frame(self.root, bg='#002244', bd=3, relief='sunken')
        self.screen_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.btn_frame = tk.Frame(self.root, bg='#003366', height=120)
        self.btn_frame.pack(fill='x', side='bottom', padx=10, pady=10)
        
        self.btn_style = {
            'font': ('Arial', 12, 'bold'),
            'bg': '#004d99',
            'fg': 'white',
            'activebackground': '#0066cc',
            'relief': 'raised',
            'bd': 3,
            'width': 12,
            'height': 2
        }
    
    def clear_screen(self):
        for widget in self.screen_container.winfo_children():
            widget.destroy()
    
    def show_main_screen(self):
        self.clear_screen()
        self.card_number = None
        self.pin_attempts = 0
        
        label = tk.Label(self.screen_container, text="ВСТАВЬТЕ КАРТУ", 
                        font=('Arial', 20, 'bold'), 
                        fg='#FFD700', bg='#002244')
        label.pack(pady=50)
        
        tk.Label(self.screen_container, text="Номер карты:", 
                font=('Arial', 14), fg='white', bg='#002244').pack(pady=10)
        
        self.card_entry = tk.Entry(self.screen_container, font=('Arial', 16), 
                                   justify='center', width=25)
        self.card_entry.pack(pady=5)
        self.card_entry.bind('<Return>', lambda e: self.save_card_and_show_pin())
        
        btn = tk.Button(self.screen_container, text="➡️ ДАЛЕЕ", 
                       command=self.save_card_and_show_pin,
                       **self.btn_style)
        btn.pack(pady=20)
        
        info_frame = tk.Frame(self.screen_container, bg='#002244')
        info_frame.pack(pady=10)
        
        tk.Label(info_frame, text="Тестовые карты:", 
                font=('Arial', 10), fg='#88CCFF', bg='#002244').pack()
        tk.Label(info_frame, text="1111222233334444 | PIN: 1234", 
                font=('Arial', 9), fg='#88CCFF', bg='#002244').pack()
        tk.Label(info_frame, text="5555666677778888 | PIN: 5678", 
                font=('Arial', 9), fg='#88CCFF', bg='#002244').pack()
    
    def save_card_and_show_pin(self):
        if not hasattr(self, 'card_entry'):
            messagebox.showwarning("Ошибка", "Введите номер карты!")
            return
        
        card_number = self.card_entry.get().strip()
        if not card_number:
            messagebox.showwarning("Ошибка", "Введите номер карты!")
            return
        
        self.card_number = card_number
        self.enter_pin_screen()
    
    def enter_pin_screen(self):
        self.clear_screen()
        
        tk.Label(self.screen_container, text="ВВЕДИТЕ PIN-КОД", 
                font=('Arial', 18, 'bold'), 
                fg='#FFD700', bg='#002244').pack(pady=30)
        
        tk.Label(self.screen_container, text=f"Карта: {self.card_number}", 
                font=('Arial', 12), fg='#88CCFF', bg='#002244').pack(pady=5)
        
        self.pin_entry = tk.Entry(self.screen_container, font=('Arial', 16), 
                                  justify='center', width=15, show='*')
        self.pin_entry.pack(pady=15)
        self.pin_entry.bind('<Return>', lambda e: self.check_pin())
        
        btn = tk.Button(self.screen_container, text="🔐 ВВОД", 
                       command=self.check_pin,
                       **self.btn_style)
        btn.pack(pady=10)
        
        tk.Label(self.screen_container, text=f"Попыток: {3 - self.pin_attempts}", 
                font=('Arial', 10), fg='#FF6666', bg='#002244').pack()
        
        back_btn = tk.Button(self.screen_container, text="⬅️ НАЗАД", 
                            command=self.show_main_screen,
                            bg='#666666', fg='white', 
                            font=('Arial', 10, 'bold'), width=10)
        back_btn.pack(pady=10)
    
    def check_pin(self):
        try:
            if not hasattr(self, 'pin_entry'):
                messagebox.showwarning("Ошибка", "Введите PIN-код!")
                return
            
            pin = self.pin_entry.get().strip()
            if not pin:
                messagebox.showwarning("Ошибка", "Введите PIN-код!")
                return
            
            response = requests.post(
                f'{API_URL}/check_card',
                json={'card_number': self.card_number, 'pin': pin},
                timeout=5
            )
            data = response.json()
            
            if data['success']:
                self.owner = data['owner']
                self.balance = data['balance']
                self.pin_attempts = 0
                self.show_menu_screen()
            else:
                self.pin_attempts += 1
                if self.pin_attempts >= 3:
                    messagebox.showerror("Ошибка", "🔒 Карта заблокирована!\nОбратитесь в отделение банка.")
                    self.show_main_screen()
                else:
                    messagebox.showerror("Ошибка", f"{data['error']}\nОсталось попыток: {3 - self.pin_attempts}")
                    self.enter_pin_screen()
                    
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!\nЗапустите terminal_api.py")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Неизвестная ошибка: {str(e)}")
    
    def show_menu_screen(self):
        self.clear_screen()
        
        tk.Label(self.screen_container, text="ДОБРО ПОЖАЛОВАТЬ", 
                font=('Arial', 16, 'bold'), 
                fg='#FFD700', bg='#002244').pack(pady=10)
        
        tk.Label(self.screen_container, text=f"{self.owner}", 
                font=('Arial', 14), fg='white', bg='#002244').pack()
        
        balance_frame = tk.Frame(self.screen_container, bg='#002244')
        balance_frame.pack(pady=20)
        
        tk.Label(balance_frame, text="💳 БАЛАНС:", 
                font=('Arial', 14, 'bold'), fg='#88CCFF', bg='#002244').pack(side='left')
        tk.Label(balance_frame, text=f"{self.balance:,.2f} ₽", 
                font=('Arial', 16, 'bold'), fg='#FFD700', bg='#002244').pack(side='left', padx=10)
        
        menu_frame = tk.Frame(self.screen_container, bg='#002244')
        menu_frame.pack(pady=20)
        
        btn_width = 15
        
        btn1 = tk.Button(menu_frame, text="💰 СНЯТЬ", 
                        command=self.withdraw_screen,
                        bg='#00aa00', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn1.grid(row=0, column=0, padx=10, pady=5)
        
        btn2 = tk.Button(menu_frame, text="💳 ПОПОЛНИТЬ", 
                        command=self.deposit_screen,
                        bg='#0066cc', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn2.grid(row=0, column=1, padx=10, pady=5)
        
        btn3 = tk.Button(menu_frame, text="📊 БАЛАНС", 
                        command=self.check_balance,
                        bg='#cc8800', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn3.grid(row=1, column=0, padx=10, pady=5)
        
        btn4 = tk.Button(menu_frame, text="📜 ИСТОРИЯ", 
                        command=self.show_history,
                        bg='#8844aa', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn4.grid(row=1, column=1, padx=10, pady=5)
        
        btn5 = tk.Button(menu_frame, text="📨 ЖАЛОБА", 
                        command=self.report_screen,
                        bg='#ff6600', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn5.grid(row=2, column=0, padx=10, pady=5)
        
        btn6 = tk.Button(menu_frame, text="🚪 ВЫХОД", 
                        command=self.show_main_screen,
                        bg='#cc0000', fg='white', 
                        font=('Arial', 14, 'bold'), width=btn_width, height=2)
        btn6.grid(row=2, column=1, padx=10, pady=5)
    
    def withdraw_screen(self):
        self.clear_screen()
        
        tk.Label(self.screen_container, text="СНЯТИЕ НАЛИЧНЫХ", 
                font=('Arial', 18, 'bold'), 
                fg='#FFD700', bg='#002244').pack(pady=20)
        
        tk.Label(self.screen_container, text=f"Доступно: {self.balance:,.2f} ₽", 
                font=('Arial', 14), fg='#88CCFF', bg='#002244').pack()
        
        amounts = [100, 500, 1000, 2000, 5000, 10000]
        amount_frame = tk.Frame(self.screen_container, bg='#002244')
        amount_frame.pack(pady=15)
        
        for i, amt in enumerate(amounts):
            btn = tk.Button(amount_frame, text=f"{amt}₽", 
                           command=lambda a=amt: self.process_withdraw(a),
                           bg='#004d99', fg='white', 
                           font=('Arial', 10, 'bold'), width=8)
            row = i // 3
            col = i % 3
            btn.grid(row=row, column=col, padx=5, pady=5)
        
        tk.Label(self.screen_container, text="Или введите другую сумму:", 
                font=('Arial', 12), fg='white', bg='#002244').pack(pady=10)
        
        self.withdraw_entry = tk.Entry(self.screen_container, font=('Arial', 14), 
                                      justify='center', width=20)
        self.withdraw_entry.pack(pady=5)
        
        btn_frame = tk.Frame(self.screen_container, bg='#002244')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="✅ СНЯТЬ", 
                 command=lambda: self.process_withdraw(self.withdraw_entry.get()),
                 bg='#00aa00', fg='white', 
                 font=('Arial', 12, 'bold'), width=12).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="⬅️ НАЗАД", 
                 command=self.show_menu_screen,
                 bg='#666666', fg='white', 
                 font=('Arial', 12, 'bold'), width=12).pack(side='left', padx=5)
    
    def process_withdraw(self, amount):
        try:
            if isinstance(amount, str):
                amount = amount.replace(',', '.').strip()
                if not amount:
                    messagebox.showerror("Ошибка", "Введите сумму!")
                    return
                amount = float(amount)
            
            if amount <= 0:
                messagebox.showerror("Ошибка", "Введите положительную сумму!")
                return
            if amount < 100:
                messagebox.showerror("Ошибка", "Минимальная сумма снятия - 100 ₽")
                return
            if amount % 100 != 0:
                messagebox.showerror("Ошибка", "Сумма должна быть кратна 100 ₽")
                return
            
            response = requests.post(
                f'{API_URL}/withdraw',
                json={
                    'card_number': self.card_number,
                    'amount': amount,
                    'terminal_id': TERMINAL_ID
                },
                timeout=5
            )
            data = response.json()
            
            if data['success']:
                self.balance = data['new_balance']
                msg = f"💰 ВЫДАНО: {amount:,.2f} ₽\n"
                msg += f"💳 НОВЫЙ БАЛАНС: {self.balance:,.2f} ₽\n\n"
                if data.get('need_collect'):
                    msg += "⚠️ ВНИМАНИЕ! Терминал требует инкассации!"
                messagebox.showinfo("УСПЕШНО!", msg)
                self.show_menu_screen()
            else:
                messagebox.showerror("Ошибка", data['error'])
                
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму!")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Неизвестная ошибка: {str(e)}")
    
    def deposit_screen(self):
        self.clear_screen()
        
        tk.Label(self.screen_container, text="ПОПОЛНЕНИЕ КАРТЫ", 
                font=('Arial', 18, 'bold'), 
                fg='#FFD700', bg='#002244').pack(pady=20)
        
        tk.Label(self.screen_container, text="Введите сумму для пополнения:", 
                font=('Arial', 14), fg='white', bg='#002244').pack()
        
        self.deposit_entry = tk.Entry(self.screen_container, font=('Arial', 14), 
                                     justify='center', width=20)
        self.deposit_entry.pack(pady=15)
        
        btn_frame = tk.Frame(self.screen_container, bg='#002244')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="✅ ПОПОЛНИТЬ", 
                 command=self.process_deposit,
                 bg='#0066cc', fg='white', 
                 font=('Arial', 12, 'bold'), width=12).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="⬅️ НАЗАД", 
                 command=self.show_menu_screen,
                 bg='#666666', fg='white', 
                 font=('Arial', 12, 'bold'), width=12).pack(side='left', padx=5)
    
    def process_deposit(self):
        try:
            if not hasattr(self, 'deposit_entry'):
                messagebox.showerror("Ошибка", "Введите сумму!")
                return
            
            amount = float(self.deposit_entry.get().replace(',', '.'))
            if amount <= 0:
                messagebox.showerror("Ошибка", "Введите положительную сумму!")
                return
            
            response = requests.post(
                f'{API_URL}/deposit',
                json={
                    'card_number': self.card_number,
                    'amount': amount,
                    'terminal_id': TERMINAL_ID
                },
                timeout=5
            )
            data = response.json()
            
            if data['success']:
                self.balance = data['new_balance']
                messagebox.showinfo("УСПЕШНО!", 
                                   f"✅ Карта пополнена на {amount:,.2f} ₽\n"
                                   f"💳 Новый баланс: {self.balance:,.2f} ₽")
                self.show_menu_screen()
            else:
                messagebox.showerror("Ошибка", data['error'])
                
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму!")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!")
    
    def check_balance(self):
        try:
            response = requests.post(
                f'{API_URL}/balance',
                json={'card_number': self.card_number},
                timeout=5
            )
            data = response.json()
            
            if data['success']:
                self.balance = data['balance']
                messagebox.showinfo("БАЛАНС", 
                                   f"💳 Владелец: {data['owner']}\n"
                                   f"💰 Баланс: {self.balance:,.2f} ₽")
            else:
                messagebox.showerror("Ошибка", data['error'])
                
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!")
    
    def show_history(self):
        try:
            response = requests.post(
                f'{API_URL}/history',
                json={'card_number': self.card_number, 'limit': 10},
                timeout=5
            )
            data = response.json()
            
            if data['success'] and data['history']:
                history_text = "📜 ПОСЛЕДНИЕ ОПЕРАЦИИ:\n\n"
                for h in data['history']:
                    history_text += f"{h['time']}\n"
                    history_text += f"  {h['operation']}: {h['amount']:,.2f} ₽\n"
                    history_text += f"  Статус: {h['status']}\n\n"
                messagebox.showinfo("ИСТОРИЯ", history_text)
            else:
                messagebox.showinfo("ИСТОРИЯ", "Операций не найдено")
                
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!")
    
    def report_screen(self):
        self.clear_screen()
        
        tk.Label(self.screen_container, text="📨 ОТПРАВКА ЖАЛОБЫ", 
                font=('Arial', 18, 'bold'), 
                fg='#FFD700', bg='#002244').pack(pady=20)
        
        tk.Label(self.screen_container, text="На кого/что жалоба?", 
                font=('Arial', 12), fg='white', bg='#002244').pack(pady=5)
        
        self.report_to_entry = tk.Entry(self.screen_container, font=('Arial', 14), 
                                       justify='center', width=25)
        self.report_to_entry.pack(pady=5)
        self.report_to_entry.insert(0, "Номер карты или ID терминала")
        
        tk.Label(self.screen_container, text="Причина жалобы:", 
                font=('Arial', 12), fg='white', bg='#002244').pack(pady=5)
        
        self.report_reason_entry = tk.Entry(self.screen_container, font=('Arial', 12), 
                                           justify='center', width=30)
        self.report_reason_entry.pack(pady=5)
        self.report_reason_entry.insert(0, "Подозрительная операция")
        
        tk.Label(self.screen_container, text="Сумма ущерба (если есть):", 
                font=('Arial', 12), fg='white', bg='#002244').pack(pady=5)
        
        self.report_amount_entry = tk.Entry(self.screen_container, font=('Arial', 14), 
                                           justify='center', width=20)
        self.report_amount_entry.pack(pady=5)
        self.report_amount_entry.insert(0, "0")
        
        btn_frame = tk.Frame(self.screen_container, bg='#002244')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="📨 ОТПРАВИТЬ", 
                 command=self.process_report,
                 bg='#ff6600', fg='white', 
                 font=('Arial', 12, 'bold'), width=14).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="⬅️ НАЗАД", 
                 command=self.show_menu_screen,
                 bg='#666666', fg='white', 
                 font=('Arial', 12, 'bold'), width=10).pack(side='left', padx=5)
    
    def process_report(self):
        try:
            to_card = self.report_to_entry.get().strip()
            reason = self.report_reason_entry.get().strip()
            amount = float(self.report_amount_entry.get().replace(',', '.'))
            
            if not to_card or to_card == "Номер карты или ID терминала":
                messagebox.showerror("Ошибка", "Введите номер карты или ID терминала!")
                return
            
            if not reason:
                reason = "Без причины"
            
            if amount < 0:
                messagebox.showerror("Ошибка", "Сумма ущерба не может быть отрицательной!")
                return
            
            response = requests.post(
                f'{API_URL}/report',
                json={
                    'from_card': self.card_number,
                    'to_card': to_card,
                    'reason': reason,
                    'amount': amount
                },
                timeout=5
            )
            data = response.json()
            
            if data['success']:
                messagebox.showinfo("УСПЕШНО!", 
                                   f"📨 Жалоба отправлена!\n\n"
                                   f"📱 На кого: {to_card}\n"
                                   f"📝 Причина: {reason}\n"
                                   f"💰 Сумма ущерба: {amount:,.2f} ₽\n\n"
                                   f"✅ Ваша жалоба принята в обработку")
                self.show_menu_screen()
            else:
                messagebox.showerror("Ошибка", data['error'])
                
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму!")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "❌ Нет соединения с сервером!\nЗапустите terminal_api.py")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Неизвестная ошибка: {str(e)}")

if __name__ == '__main__':
    try:
        response = requests.get(f'{API_URL}/status', timeout=2)
        if response.status_code == 200:
            print("✅ Соединение с API установлено")
        else:
            print("⚠️ API отвечает, но статус не OK")
    except:
        print("❌ НЕТ СОЕДИНЕНИЯ С API!")
        print(f"⚠️ Запустите terminal_api.py на порту 5001")
        print("Продолжить запуск? (нажмите Enter)")
        input()
    
    root = tk.Tk()
    app = SberbankATM(root)
    root.mainloop()