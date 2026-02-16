#Aqui contem a logica de decisão

def get_resolution_strategy(error_code, merchant_name):

    strategies = {
        "insufficient_funds": {
            "severity": "MEDIUM",
            "action": "Notificar Lojista",
            "message_template": (
                f"Olá, {merchant_name}! Notamos algumas tentativas de venda negadas por 'Saldo Insuficiente'. "
                "Isso geralmente acontece quando o cartão do cliente não passa. "
                "Dica: Tente sugerir o pagamento via Pix ou Link de Pagamento para não perder a venda!"
            )
        },
        "terminal_error": {
            "severity": "HIGH",
            "action": "Reiniciar Terminal Remotamente",
            "message_template": (
                f"Oi, {merchant_name}. Detectamos uma falha de conexão na sua maquininha. "
                "Já enviamos um comando de reinicialização. Por favor, aguarde 1 minuto e tente novamente."
            )
        },
        "suspected_fraud": {
            "severity": "CRITICAL",
            "action": "Bloquear Preventivamente",
            "message_template": (
                f"URGENTE: {merchant_name}, identificamos um padrão atípico. "
                "Por segurança, pausamos a operação por 10 minutos. Entre em contato com o suporte."
            )
        }
    }

    return strategies.get(error_code, {
        "severity": "LOW",
        "action": "Monitorar",
        "message_template": "Erro desconhecido. Monitorando..."
    })