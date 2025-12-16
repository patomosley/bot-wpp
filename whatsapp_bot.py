import pywhatkit as pwk
import schedule
import time
import json
import os
from datetime import datetime

class WhatsAppBot:
    def __init__(self):
        self.messages_file = "mensagens_agendadas.json"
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
    
    def add_message(self, phone, hour, minute, message, title, recorrente=False):
        """
        Adiciona uma nova mensagem ao agendamento
        
        Args:
            phone: Número com DDD (ex: +5585999999999)
            hour: Hora do envio (0-23)
            minute: Minuto do envio (0-59)
            message: Texto da mensagem
            title: Título/descrição da mensagem
            recorrente: Se True, repete todos os dias
        """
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
    
    def send_message(self, msg_data):
        """Envia a mensagem via WhatsApp"""
        try:
            print(f"\n📤 Enviando: {msg_data['title']}")
            print(f"Para: {msg_data['phone']}")
            print(f"Horário: {msg_data['hour']:02d}:{msg_data['minute']:02d}")
            
            # Envia a mensagem instantaneamente
            pwk.sendwhatmsg_instantly(
                phone_no=msg_data['phone'],
                message=msg_data['message'],
                wait_time=15,
                tab_close=True
            )
            
            # Atualiza status
            for msg in self.messages:
                if msg['id'] == msg_data['id']:
                    if not msg['recorrente']:
                        msg['status'] = 'enviada'
                    msg['last_sent'] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            
            self.save_messages()
            print(f"✅ Mensagem enviada com sucesso!")
            
            # Reagenda se for recorrente
            if msg_data['recorrente']:
                self.schedule_message(msg_data)
                
        except Exception as e:
            print(f"❌ Erro ao enviar mensagem: {str(e)}")
            for msg in self.messages:
                if msg['id'] == msg_data['id']:
                    msg['status'] = 'erro'
                    msg['error'] = str(e)
            self.save_messages()
    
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
            print(f"\n🔹 ID: {msg['id']}")
            print(f"   Título: {msg['title']}")
            print(f"   Telefone: {msg['phone']}")
            print(f"   Horário: {msg['hour']:02d}:{msg['minute']:02d}")
            print(f"   Status: {msg['status']}")
            print(f"   Recorrente: {'Sim' if msg['recorrente'] else 'Não'}")
            print(f"   Criado em: {msg['created_at']}")
            if 'last_sent' in msg:
                print(f"   Último envio: {msg['last_sent']}")
            print(f"   Mensagem: {msg['message'][:50]}...")
        
        print("\n" + "="*80)
    
    def delete_message(self, msg_id):
        """Remove uma mensagem agendada"""
        self.messages = [msg for msg in self.messages if msg['id'] != msg_id]
        self.save_messages()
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
        print("💡 Pressione Ctrl+C para parar\n")
        
        self.load_scheduled_messages()
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(30)  # Verifica a cada 30 segundos
        except KeyboardInterrupt:
            print("\n\n⏹️ Bot encerrado pelo usuário")


# =============================================================================
# EXEMPLOS DE USO
# =============================================================================

def menu():
    """Menu interativo para gerenciar mensagens"""
    bot = WhatsAppBot()
    
    while True:
        print("\n" + "="*80)
        print("📱 BOT WHATSAPP - MENU PRINCIPAL")
        print("="*80)
        print("1 - Adicionar nova mensagem")
        print("2 - Listar mensagens agendadas")
        print("3 - Deletar mensagem")
        print("4 - Iniciar bot (enviar mensagens)")
        print("5 - Sair")
        print("="*80)
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            print("\n--- NOVA MENSAGEM ---")
            phone = input("Telefone (ex: +5585999999999): ")
            title = input("Título/Descrição: ")
            hour = int(input("Hora (0-23): "))
            minute = int(input("Minuto (0-59): "))
            message = input("Mensagem: ")
            recorrente = input("Enviar todos os dias? (s/n): ").lower() == 's'
            
            bot.add_message(phone, hour, minute, message, title, recorrente)
            
        elif opcao == "2":
            bot.list_messages()
            
        elif opcao == "3":
            bot.list_messages()
            msg_id = int(input("\nID da mensagem para deletar: "))
            bot.delete_message(msg_id)
            
        elif opcao == "4":
            bot.run()
            
        elif opcao == "5":
            print("\n👋 Até logo!")
            break


# =============================================================================
# EXEMPLOS RÁPIDOS (descomente para usar)
# =============================================================================

# # Exemplo 1: Cobrança única
# bot = WhatsAppBot()
# bot.add_message(
#     phone="+5585999999999",
#     hour=14,
#     minute=30,
#     message="Olá! Este é um lembrete sobre o pagamento pendente. Por favor, regularize até o final do dia.",
#     title="Cobrança Cliente João",
#     recorrente=False
# )

# # Exemplo 2: Lembrete diário recorrente
# bot.add_message(
#     phone="+5585988888888",
#     hour=9,
#     minute=0,
#     message="Bom dia! Lembrete: reunião de equipe às 10h.",
#     title="Lembrete Reunião Diária",
#     recorrente=True
# )

# # Exemplo 3: Follow-up de proposta
# bot.add_message(
#     phone="+5585977777777",
#     hour=16,
#     minute=0,
#     message="Olá! Gostaria de saber se teve tempo de analisar a proposta que enviei. Fico no aguardo do seu retorno.",
#     title="Follow-up Proposta",
#     recorrente=False
# )

# # Iniciar o bot
# bot.run()


# =============================================================================
# INICIAR MENU INTERATIVO
# =============================================================================

if __name__ == "__main__":
    menu()
