import os

# 1. Exorciza a chave velha da memória do Windows à força
if "GOOGLE_API_KEY" in os.environ:
    del os.environ["GOOGLE_API_KEY"]

from google import genai

# 2. Busca APENAS a chave nova correta
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    print("❌ ERRO CRÍTICO: GEMINI_API_KEY não encontrada no terminal.")
    exit()

# 3. Inicializa o motor do Agente
client = genai.Client(api_key=api_key)

def simular_whatsapp(cliente, mensagem):
    print(f"\n🟢 [WHATSAPP ENVIADO PARA: {cliente}]")
    print(f"Mensagem: {mensagem}")
    print("=" * 60)

def iniciar_patrulha():
    print("🛡️ Sentinel Ativado: Lendo logs de transação...")
    try:
        with open('transacoes.log', 'r') as arquivo:
            for linha in arquivo:
                # Se a transação falhou, o Agente entra em ação
                if 'STATUS: APPROVED' not in linha:
                    
                    cliente = linha.split('CLIENTE:')[1].strip() if 'CLIENTE:' in linha else 'Lojista'
                    status = linha.split('STATUS:')[1].split('|')[0].strip() if 'STATUS:' in linha else 'ERRO'
                    
                    print(f"⚠️ Alerta detectado para {cliente} (Erro: {status}). Acionando IA...")
                    
                    prompt = f"""
                    Você é um assistente de suporte focado em acalmar lojistas.
                    O cliente '{cliente}' teve uma venda negada com o código '{status}'.
                    - Se o código for TIMEOUT_504: Explique em 2 frases que o banco do pagador demorou a responder, que nenhum valor foi cobrado e que ele pode passar o cartão novamente sem medo de duplicar.
                    - Se o código for DECLINED_51: Explique em 1 frase que o cartão do cliente da loja está sem limite.
                    Escreva como se fosse uma mensagem de WhatsApp, usando português do Brasil e emojis. Seja empático.
                    """
                    
                    # Usando o modelo 8b: ultrarrápido e imune a erros de quota de contas novas
                    response = client.models.generate_content(
                        model='gemini-2.0-flash-lite',
                        contents=prompt
                    )
                    
                    simular_whatsapp(cliente, response.text)
                    
    except Exception as e:
        print(f"❌ ERRO DE SISTEMA: {e}")

iniciar_patrulha()