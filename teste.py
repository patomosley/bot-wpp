from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import schedule
import time
import json
import os
from datetime import datetime
import urllib.parse

class WhatsAppBot:
    def __init__(self):
        self.messages_file = "mensagens_agendadas.json"
        self.driver = None
        self.load_messages()
    
    def load_messages(self):
        """Carrega mensagens agendadas do arquivo JSON"""
        if os.path.exists(self.messages_file):
            with open(self.messages_file, 'r', encoding='utf-8') as f:
                self.messages = json.load(f)
        else:
            self.messages = []
    
    def save_messages(self):
        """Salva mensagens no arquivo JSON"""
        with open(self.messages_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)
    
    def init_driver(self):
        """Inicializa o Chrome com WhatsApp Web"""
        if self.driver is not None:
            return
        
        print("🌐 Iniciando navegador Chrome...")
        
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Para manter sessão logada
        user_data_dir = os.path.join(os.getcwd(), "chrome_whatsapp_session")
        chrome_options.add_argument(f"user-data-dir={user_data_dir}")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Navegador iniciado com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao iniciar Chrome: {e}")
            print("\n💡 Certifique-se de ter o ChromeDriver instalado!")
            print("   Download: https://chromedriver.chromium.org/")
            raise
    
    def login_whatsapp(self):
        """Abre WhatsApp Web para login"""
        self.init_driver()
        
        print("\n📱 Abrindo WhatsApp Web...")
        self.driver.get("https://web.whatsapp.com")
        
        print("\n" + "="*60)
        print("⚠️  IMPORTANTE: Escaneie o QR Code com seu celular!")
        print("="*60)
        print("1. Abra o WhatsApp no celular")
        print("2. Toque em Mais opções (⋮) > Aparelhos conectados")
        print("3. Toque em Conectar um aparelho")
        print("4. Aponte o celular para o QR Code na tela")
        print("="*60)
        
        # Aguarda login
        try:
            WebDriverWait(self.driver, 120).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
            )
            print("\n✅ Login realizado com sucesso!")
            time.sleep(3)
            return True
        except Exception as e:
            print(f"\n❌ Tempo de login expirado ou erro: {e}")
            return False
    
    def send_message(self, msg_data):
        """Envia mensagem pelo WhatsApp Web"""
        phone = msg_data['phone'].replace("+", "").replace(" ", "").replace("-", "")
        message = msg_data['message']
        
        print(f"\n{'='*60}")
        print(f"📤 ENVIANDO MENSAGEM")
        print(f"{'='*60}")
        print(f"Título: {msg_data['title']}")
        print(f"Para: {msg_data['phone']}")
        print(f"Horário: {msg_data['hour']:02d}:{msg_data['minute']:02d}")
        print(f"{'='*60}\n")
        
        try:
            if self.driver is None:
                self.init_driver()
                if not self.login_whatsapp():
                    raise Exception("Falha no login do WhatsApp")
            
            # Monta URL do WhatsApp
            message_encoded = urllib.parse.quote(message)
            url = f"https://web.whatsapp.com/send?phone={phone}&text={message_encoded}"
            
            print("🔄 Abrindo conversa...")
            self.driver.get(url)
            
            # Aguarda a caixa de mensagem carregar
            print("⏳ Aguardando WhatsApp carregar...")
            message_box = WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'))
            )
            
            time.sleep(2)
            
            # Envia a mensagem
            print("✍️  Digitando mensagem...")
            message_box.click()
            time.sleep(1)
            message_box.send_keys(message)
            time.sleep(1)
            
            print("📨 Enviando...")
            message_box.send_keys(Keys.ENTER)
            time.sleep(2)
            
            # Atualiza status
            for msg in self.messages:
                if msg['id'] == msg_data['id']:
                    if not msg['recorrente']:
                        msg['status'] = 'enviada'
                    msg['last_sent'] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            
            self.save_messages()
            print(f"\n✅ Mensagem '{msg_data['title']}' enviada com sucesso!")
            
            # Reagenda se for recorrente
            if msg_data['recorrente']:
                self.schedule_message(msg_data)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Erro ao enviar mensagem: {str(e)}")
            for msg in self.messages:
                if msg['id'] == msg_data['id']:
                    msg['status'] = 'erro'
                    msg['error'] = str(e)
            self.save_messages()
            return False
    
    def test_send(self, phone, message):
        """Teste rápido de envio"""
        print("\n🧪 MODO TESTE - Enviando mensagem agora...\n")
        
        msg_data = {
            'id': 0,
            'phone': phone,
            'message': message,
            'title': 'Teste',
            'hour': datetime.now().hour,
            'minute': datetime.now().minute,
            'recorrente': False
        }
        
        return self.send_message(msg_data)
    
    def add_message(self, phone, hour, minute, message, title, recorrente=False):
        """Adiciona uma nova mensagem ao agendamento"""
        msg = {
            "id": len(self.messages) + 1,
            "phone": phone,
            "hour": hour,
            "minute": minute,
            "message": message,
            "title": title,
            "recorrente": recorrente,
            "status": "agendada",
            "created_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        }
        
        self.messages.append(msg)
        self.save_messages()
        self.schedule_message(msg)
        print(f"✅ Mensagem '{title}' agendada para {hour:02d}:{minute:02d}")
    
    def schedule_message(self, msg_data):
        """Agenda uma mensagem no schedule"""
        time_str = f"{msg_data['hour']:02d}:{msg_data['minute']:02d}"
        schedule.every().day.at(time_str).do(self.send_message, msg_data)
        print(f"⏰ Agendado: {msg_data['title']} para {time_str}")
    
    def list_messages(self):
        """Lista todas as mensagens agendadas"""
        if not self.messages:
            print("\n📭 Nenhuma mensagem agendada")
            return
        
        print("\n" + "="*80)
        print("📋 MENSAGENS AGENDADAS")
        print("="*80)
        
        for msg in self.messages:
            status_icon = "✅" if msg['status'] == 'enviada' else "⏰" if msg['status'] == 'agendada' else "❌"
            print(f"\n{status_icon} ID: {msg['id']} - {msg['title']}")
            print(f"   Telefone: {msg['phone']}")
            print(f"   Horário: {msg['hour']:02d}:{msg['minute']:02d}")
            print(f"   Status: {msg['status']}")
            print(f"   Recorrente: {'Sim' if msg['recorrente'] else 'Não'}")
            print(f"   Criado em: {msg['created_at']}")
            if 'last_sent' in msg:
                print(f"   Último envio: {msg['last_sent']}")
            print(f"   Mensagem: {msg['message'][:60]}...")
        
        print("\n" + "="*80)
    
    def delete_message(self, msg_id):
        """Remove uma mensagem agendada"""
        self.messages = [msg for msg in self.messages if msg['id'] != msg_id]
        self.save_messages()
        schedule.clear()
        self.load_scheduled_messages()
        print(f"🗑️ Mensagem {msg_id} removida")
    
    def load_scheduled_messages(self):
        """Carrega todas as mensagens agendadas no schedule"""
        for msg in self.messages:
            if msg['status'] != 'enviada' or msg['recorrente']:
                self.schedule_message(msg)
    
    def run(self):
        """Executa o bot em loop contínuo"""
        print("\n" + "="*80)
        print("🤖 BOT WHATSAPP INICIADO")
        print("="*80)
        
        # Faz login inicial
        if not self.login_whatsapp():
            print("❌ Não foi possível fazer login. Encerrando...")
            return
        
        print("\n✅ Bot rodando... Aguardando horários agendados")
        print("💡 Pressione Ctrl+C para parar")
        print("⚠️  NÃO feche o navegador Chrome!")
        print("="*80 + "\n")
        
        self.load_scheduled_messages()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(30)
        except KeyboardInterrupt:
            print("\n\n⏹️ Bot encerrado pelo usuário")
            if self.driver:
                self.driver.quit()
    
    def close(self):
        """Fecha o navegador"""
        if self.driver:
            self.driver.quit()


def menu():
    """Menu interativo para gerenciar mensagens"""
    bot = WhatsAppBot()
    
    try:
        while True:
            print("\n" + "="*80)
            print("📱 BOT WHATSAPP - MENU PRINCIPAL")
            print("="*80)
            print("1 - 🔐 Fazer login no WhatsApp Web")
            print("2 - 🧪 Teste rápido (enviar agora)")
            print("3 - ➕ Adicionar nova mensagem agendada")
            print("4 - 📋 Listar mensagens agendadas")
            print("5 - 🗑️  Deletar mensagem")
            print("6 - 🚀 Iniciar bot (enviar mensagens agendadas)")
            print("7 - ❌ Sair")
            print("="*80)
            
            opcao = input("\nEscolha uma opção: ")
            
            if opcao == "1":
                bot.login_whatsapp()
                
            elif opcao == "2":
                print("\n--- TESTE RÁPIDO ---")
                phone = input("Telefone com código país (ex: +5585999999999): ")
                message = input("Mensagem de teste: ")
                
                bot.test_send(phone, message)
                
            elif opcao == "3":
                print("\n--- NOVA MENSAGEM AGENDADA ---")
                phone = input("Telefone com código país (ex: +5585999999999): ")
                title = input("Título/Descrição: ")
                hour = int(input("Hora (0-23): "))
                minute = int(input("Minuto (0-59): "))
                message = input("Mensagem: ")
                recorrente = input("Enviar todos os dias? (s/n): ").lower() == 's'
                
                bot.add_message(phone, hour, minute, message, title, recorrente)
                
            elif opcao == "4":
                bot.list_messages()
                
            elif opcao == "5":
                bot.list_messages()
                if bot.messages:
                    msg_id = int(input("\nID da mensagem para deletar: "))
                    bot.delete_message(msg_id)
                
            elif opcao == "6":
                bot.run()
                
            elif opcao == "7":
                print("\n👋 Até logo!")
                bot.close()
                break
            else:
                print("\n❌ Opção inválida!")
                
    except KeyboardInterrupt:
        print("\n\n⏹️ Encerrando...")
        bot.close()


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║            BOT WHATSAPP AUTOMÁTICO - SELENIUM                ║
║                     Versão 3.0                               ║
╚══════════════════════════════════════════════════════════════╝

📦 INSTALAÇÃO:
   pip install selenium schedule

🔧 CHROMEDRIVER:
   Baixe em: https://chromedriver.chromium.org/
   Ou use: pip install webdriver-manager

⚙️  PRIMEIRO USO:
   1. Execute o script
   2. Escolha opção 1 para fazer login
   3. Escaneie o QR Code
   4. Teste com opção 2
   5. Agende com opção 3

💡 DICA: Após o primeiro login, o WhatsApp fica salvo!
    """)
    
    menu()
