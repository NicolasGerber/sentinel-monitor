import json
import os
import re
import shutil
import time

# Remove chave antiga do ambiente para evitar conflitos
if "GOOGLE_API_KEY" in os.environ:
    del os.environ["GOOGLE_API_KEY"]

from google import genai
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("❌ ERRO CRÍTICO: GEMINI_API_KEY não encontrada no terminal.")
    exit(1)

client = genai.Client(api_key=api_key)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")


def simular_whatsapp(merchant: str, mensagem: str) -> None:
    """Simula o envio de uma mensagem de WhatsApp para o lojista."""
    print(f"\n🟢 [WHATSAPP ENVIADO PARA: {merchant}]")
    print(f"Mensagem: {mensagem}")
    print("=" * 60)


def _sanitize_prompt_input(value: str, max_len: int = 200) -> str:
    """Reduz risco de prompt injection: trunca e remove caracteres de controle."""
    if not isinstance(value, str):
        return ""
    # Remove quebras de linha e caracteres de controle
    sanitized = re.sub(r"[\r\n\t]", " ", value)
    return sanitized.strip()[:max_len]


def extrair_dados_ticket(ticket_path: str) -> dict | None:
    """
    Lê o JSON do ticket e extrai merchant, erro e acao_sugerida.
    Mapeia: merchant_id -> merchant, issue_type -> erro, suggested_action -> acao_sugerida.
    """
    try:
        with open(ticket_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "merchant": data.get("merchant_id", "Lojista"),
            "erro": data.get("issue_type", ""),
            "acao_sugerida": data.get("suggested_action", ""),
        }
    except (json.JSONDecodeError, OSError) as e:
        print(f"⚠️ Erro ao ler ticket {ticket_path}: {e}")
        return None


def gerar_mensagem_whatsapp(merchant: str, erro: str, acao_sugerida: str) -> str | None:
    """Usa o Gemini para criar uma mensagem de WhatsApp empática em português."""
    merchant = _sanitize_prompt_input(merchant, 64)
    erro = _sanitize_prompt_input(erro, 100)
    acao_sugerida = _sanitize_prompt_input(acao_sugerida, 200)

    prompt = f"""Você é um assistente de suporte focado em acalmar lojistas brasileiros.

Contexto do ticket:
- Lojista: {merchant}
- Erro identificado: {erro}
- Ação sugerida pelo sistema: {acao_sugerida}

Escreva uma mensagem curta e empática para enviar por WhatsApp, explicando o que aconteceu e como o lojista pode resolver.
Use português do Brasil, tom cordial e amigável, como em uma conversa real de WhatsApp.
Inclua o nome do lojista na saudação.
Seja objetivo e tranquilizador. Use emojis com moderação."""

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-lite",
            contents=prompt,
        )
        return response.text.strip() if response.text else None
    except Exception as e:
        print(f"❌ Erro ao chamar Gemini: {e}")
        return None


def mover_para_processados(ticket_path: str) -> None:
    """Move o ticket processado para data/processed/."""
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    nome = os.path.basename(ticket_path)
    destino = os.path.join(PROCESSED_DIR, nome)
    try:
        shutil.move(ticket_path, destino)
        print(f"📁 Ticket movido para: {destino}")
    except OSError as e:
        print(f"⚠️ Falha ao mover ticket: {e}")


def processar_ticket(ticket_path: str) -> bool:
    """Processa um ticket: lê, gera mensagem, simula envio e move para processados."""
    dados = extrair_dados_ticket(ticket_path)
    if not dados:
        return False

    merchant = dados["merchant"]
    erro = dados["erro"]
    acao_sugerida = dados["acao_sugerida"]

    print(f"⚠️ Processando ticket para {merchant} (Erro: {erro})...")

    mensagem = gerar_mensagem_whatsapp(merchant, erro, acao_sugerida)
    if not mensagem:
        return False

    simular_whatsapp(merchant, mensagem)
    mover_para_processados(ticket_path)
    return True


class TicketHandler(FileSystemEventHandler):
    """Monitora a pasta data/ e processa novos tickets ticket_*.json."""

    def on_created(self, event):
        if event.is_directory:
            return
        path = event.src_path
        nome = os.path.basename(path)
        if not (nome.startswith("ticket_") and nome.endswith(".json")):
            return
        # Aguarda o arquivo ser totalmente gravado
        time.sleep(0.5)
        if os.path.isfile(path):
            processar_ticket(path)


def listar_tickets_pendentes() -> list[str]:
    """Lista arquivos ticket_*.json na pasta data/ (exclui processed/)."""
    if not os.path.isdir(DATA_DIR):
        return []
    return [
        os.path.join(DATA_DIR, nome)
        for nome in os.listdir(DATA_DIR)
        if nome.startswith("ticket_") and nome.endswith(".json")
        and os.path.isfile(os.path.join(DATA_DIR, nome))
    ]


def iniciar_patrulha() -> None:
    """Inicia o monitoramento contínuo da pasta data/ com watchdog."""
    os.makedirs(DATA_DIR, exist_ok=True)

    print("🛡️ Agente Pânico: Monitorando pasta data/ com watchdog...")
    print(f"   Pasta: {DATA_DIR}")
    print("-" * 60)

    # Processa tickets existentes antes de iniciar o watchdog
    pendentes = listar_tickets_pendentes()
    if pendentes:
        print(f"   Processando {len(pendentes)} ticket(s) pendente(s)...")
        for ticket_path in sorted(pendentes):
            processar_ticket(ticket_path)
        print("-" * 60)

    print("   Aguardando novos tickets (Ctrl+C para encerrar).")
    print("-" * 60)

    event_handler = TicketHandler()
    observer = Observer()
    observer.schedule(event_handler, DATA_DIR, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
    print("\n👋 Agente encerrado.")


if __name__ == "__main__":
    iniciar_patrulha()
