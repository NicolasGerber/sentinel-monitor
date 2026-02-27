import json
import os
import re
import time
import argparse
import logging
from datetime import datetime
from detector import check_anomaly
from strategies import get_resolution_strategy


def _sanitize_merchant(merchant: str) -> str:
    """Remove caracteres perigosos para evitar path traversal e injeção."""
    if not isinstance(merchant, str):
        return "lojista_desconhecido"
    # Permite apenas alfanuméricos, underscore e hífen
    sanitized = re.sub(r"[^\w\-]", "_", merchant)
    return sanitized[:64] if sanitized else "lojista_desconhecido"


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA_PATH = os.path.join(BASE_DIR, '..', 'data', 'merchant_logs.json')


def save_ticket(merchant, strategy, error_details):
    safe_merchant = _sanitize_merchant(merchant)
    ticket_data = {
        "timestamp": datetime.now().isoformat(),
        "merchant_id": safe_merchant,
        "priority": strategy['severity'],
        "issue_type": error_details['error'],
        "suggested_action": strategy['action'],
        "auto_message_draft": strategy['message_template'],
        "status": "OPEN"
    }

    filename = f"ticket_{safe_merchant}_{int(time.time())}.json"
    ticket_dir = os.path.join(BASE_DIR, '..', 'data')
    ticket_path = os.path.join(ticket_dir, filename)

    try:
        os.makedirs(ticket_dir, exist_ok=True)
        with open(ticket_path, 'w', encoding='utf-8') as f:
            json.dump(ticket_data, f, indent=4, ensure_ascii=False)
        logging.info(f"✅ Ticket de suporte salvo com sucesso: {ticket_path}")
    except Exception as e:
        logging.error(f"❌ Falha ao salvar ticket em {ticket_path}. Erro: {e}")

def run_sentinel():
    parser = argparse.ArgumentParser(description='Sentinel Monitor - Ferramenta de Análise')
    parser.add_argument('--file', type=str, default=DEFAULT_DATA_PATH,
                        help='Caminho do arquivo de log (JSON)')
    parser.add_argument('--threshold', type=float, default=0.9,
                        help='Sensibilidade do alerta (0.0 a 1.0).')

    args = parser.parse_args()

    logging.info(f"Iniciando Sentinel Monitor... (Arquivo: {args.file} | Sensibilidade: {args.threshold})")
    time.sleep(1)

    if not os.path.exists(args.file):
        logging.critical(f"Arquivo de logs não encontrado em: {args.file}")
        return

    try:
        with open(args.file, 'r', encoding='utf-8') as file:
            logs = json.load(file)
    except json.JSONDecodeError:
        logging.error("O arquivo JSON está corrompido ou mal formatado.")
        return

    if not isinstance(logs, list) or not logs:
        logging.error("O arquivo de logs está vazio ou não é uma lista válida.")
        return

    has_anomaly, rate = check_anomaly(logs, threshold=args.threshold)

    if has_anomaly:
        logging.warning(
            f"Anomalia detectada! Taxa de sucesso atual: {rate * 100:.1f}% (Abaixo do limite de {args.threshold * 100}%)")

        failed_logs = [t for t in logs if isinstance(t, dict) and str(t.get("status", "")).lower() == "declined"]

        if failed_logs:
            errors = [t.get("error_code") for t in failed_logs if t.get("error_code") is not None]
            if not errors:
                logging.warning("Anomalia detectada, mas nenhum error_code encontrado nas transações recusadas.")
            else:
                most_common_error = max(set(errors), key=errors.count)
                merchant_name = str(logs[0].get("m_id", "lojista_desconhecido"))

                logging.info(f"Erro principal identificado: {most_common_error}")

                strategy = get_resolution_strategy(most_common_error, merchant_name)

                logging.info("-" * 40)
                logging.info(f"AÇÃO RECOMENDADA: {strategy['action']}")
                logging.info(f"MENSAGEM SUGERIDA: \"{strategy['message_template']}\"")
                logging.info("-" * 40)

                save_ticket(merchant_name, strategy, {"error": most_common_error})
        else:
            logging.warning("Anomalia detectada, mas sem códigos de erro explícitos.")
    else:
        logging.info("Sistema operando normalmente. Nenhum risco detectado.")


if __name__ == "__main__":
    run_sentinel()