import os
import google.generativeai as genai

# Puxa a chave que já está salva no seu Windows
api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

print("📡 Radar ativado. Interrogando os servidores do Google...")
print("-" * 50)

try:
    # Pergunta pro Google quais modelos essa chave específica pode usar
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            # Filtra só os modelos úteis (Flash ou Pro)
            if 'flash' in m.name or 'pro' in m.name:
                nome_limpo = m.name.replace('models/', '')
                print(f"✅ NOME EXATO LIBERADO: '{nome_limpo}'")
    print("-" * 50)
    print("Munição identificada. Copie um desses nomes para usar no Agente.")
except Exception as e:
    print(f"❌ ERRO NO RADAR: {e}")