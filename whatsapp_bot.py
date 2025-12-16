import pywhatkit as pwk
import schedule
import time
import json
import os
from datetime import datetime
import pyautogui
import webbrowser

class WhatsAppBot:
    def __init__(self):
        self.messages_file = "mensagens_agendadas.json"
        self.load_messages()
        # Configuração de segurança do pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 1
    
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
    
    def send_message_v1(self, phone, message):
        """Método 1: Usando pywhatkit padrão"""
        try:
            print("Tentando método 1 (pywhatkit padrão)...")
            now = datetime.now()
            hour = now.hour
            minute = now.minute + 2  # Envia em 2 minutos
            
            pwk.sendwhatmsg(phone, message, hour, minute)
            return True
        except Exception as e:
            print(f"Método 1 falhou: {str(e)}")
            return False
    
    def send_message_v2(self, phone, message):
        """Método 2: Usando sendwhatmsg_instantly"""
        try:
            print("Tentando método 2 (instantly)...")
            pwk.sendwhatmsg_instantly(
                phone_no=phone,
                message=message,
                wait_time=20,
                tab_close=True,
                close_time=5
            )
            return True
        except Exception as e:
            print(f"Método 2 falhou: {str(e)}")
            return False
    
    def send_message_v3(self, phone, message):
        """Método 3: URL direto do WhatsApp Web"""
        try:
            print("Tentando método 3 (URL direto)...")
            # Remove + e espaços do número
            phone_clean = phone.replace("+", "").replace(" ", "").replace("-", "")
            
            # Monta URL do WhatsApp
            message_encoded = message.replace(" ", "%20").replace("\n", "%0A")
            url = f"https://web.whatsapp.com/send?phone={phone_clean}&text={message_encoded}"
            
            # Abre navegador
            webbrowser.open(url)
            
            print("Aguardando WhatsApp Web carregar...")
            time.sleep(15)  # Aguarda carregar
            
            # Pressiona Enter para enviar
            print("Enviando mensagem...")
            pyautogui.press('enter')
            time.sleep(2)
            
            return True
        except Exception as e:
            print(f"Método 3 falhou: {str(e)}")
            return False
    
    def send_message(self, msg_data):
        """Envia a mensagem tentando diferentes métodos"""
        phone = msg_data['phone']
        message = msg_data['message']
        
        print(f"\n{'='*60}")
        print(f"📤 ENVIANDO MENSAGEM")
        print(f"{'='*60}")
        print(f"Título: {msg_data['title']}")
        print(f"Para: {phone}")
        print(f"Horário agendado: {msg_data['hour']:02d}:{msg_data['minute']:02d}")
        print(f"Mensagem: {message[:50]}...")
        print(f"{'='*60}\n")
        
        # Tenta método 3 (mais confiável)
        success = self.send_message_v3(phone, message)
        
        if not success:
            print("\nTentando método alternativo...")
            success = self.send_message_v2(phone, message)
        
        if success:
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
        else:
            print(f"\n❌ Erro ao enviar mensagem '{msg_data['title']}'")
            for msg in self.messages:
                if msg['id'] == msg_data['id']:
                    msg['status'] = 'erro'
            self.save_messages()
    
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
        
        self.send_message(msg_data)
    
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
        print("✅ Bot rodando... Aguardando horários agendados")
        print("💡 Pressione Ctrl+C para parar")
        print("⚠️  IMPORTANTE: Mantenha o WhatsApp Web aberto e logado!")
        print("="*80 + "\n")
        
        self.load_scheduled_messages()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(30)
        except KeyboardInterrupt:
            print("\n\n⏹️ Bot encerrado pelo usuário")


def menu():
    """Menu interativo para gerenciar mensagens"""
    bot = WhatsAppBot()
    
    while True:
        print("\n" + "="*80)
        print("📱 BOT WHATSAPP - MENU PRINCIPAL")
        print("="*80)
        print("1 - 🧪 Teste rápido (enviar agora)")
        print("2 - ➕ Adicionar nova mensagem agendada")
        print("3 - 📋 Listar mensagens agendadas")
        print("4 - 🗑️  Deletar mensagem")
        print("5 - 🚀 Iniciar bot (enviar mensagens agendadas)")
        print("6 - ❌ Sair")
        print("="*80)
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            print("\n--- TESTE RÁPIDO ---")
            phone = input("Telefone com DDI (ex: +5585999999999): ")
            message = input("Mensagem de teste: ")
            
            print("\n⚠️  ATENÇÃO:")
            print("1. Certifique-se que o WhatsApp Web está aberto e logado")
            print("2. A mensagem será enviada em 15 segundos")
            print("3. Não mexa no mouse/teclado durante o envio")
            
            confirma = input("\nDeseja continuar? (s/n): ")
            if confirma.lower() == 's':
                bot.test_send(phone, message)
            
        elif opcao == "2":
            print("\n--- NOVA MENSAGEM AGENDADA ---")
            phone = input("Telefone com DDI (ex: +5585999999999): ")
            title = input("Título/Descrição: ")
            hour = int(input("Hora (0-23): "))
            minute = int(input("Minuto (0-59): "))
            message = input("Mensagem: ")
            recorrente = input("Enviar todos os dias? (s/n): ").lower() == 's'
            
            bot.add_message(phone, hour, minute, message, title, recorrente)
            
        elif opcao == "3":
            bot.list_messages()
            
        elif opcao == "4":
            bot.list_messages()
            if bot.messages:
                msg_id = int(input("\nID da mensagem para deletar: "))
                bot.delete_message(msg_id)
            
        elif opcao == "5":
            print("\n⚠️  INSTRUÇÕES IMPORTANTES:")
            print("1. Abra o WhatsApp Web no navegador")
            print("2. Faça login se necessário")
            print("3. Deixe a janela minimizada")
            print("4. O bot abrirá automaticamente no horário agendado")
            print("5. NÃO feche este terminal!")
            
            input("\nPressione ENTER quando estiver pronto...")
            bot.run()
            
        elif opcao == "6":
            print("\n👋 Até logo!")
            break
        else:
            print("\n❌ Opção inválida!")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║                  BOT WHATSAPP AUTOMÁTICO                     ║
║                       Versão 2.0                             ║
╚══════════════════════════════════════════════════════════════╝

⚙️  CONFIGURAÇÃO INICIAL:
1. Instale: pip install pywhatkit schedule pyautogui
2. Abra o WhatsApp Web no navegador
3. Faça login escaneando o QR Code
4. Execute este script e escolha a opção 1 para testar

💡 DICA: Use a opção de teste primeiro para verificar se funciona!
    """)
    
    menu()
