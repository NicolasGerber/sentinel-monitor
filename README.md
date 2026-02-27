# 🛡️ Sentinel Monitor – Sistema de Suporte Proativo

> **"Não espere o cliente reclamar. Resolva antes que ele perceba."**

Sistema de monitoramento transacional para fintechs que combina **detecção de anomalias** com **respostas automáticas em tempo real**, usando IA (Gemini) para gerar mensagens empáticas para lojistas.

---

## 🚀 Visão Geral

Dois componentes trabalham em conjunto:

| Componente | Função |
|------------|--------|
| **Sentinel** | Analisa logs JSON, detecta anomalias na taxa de aprovação e cria tickets em `data/` |
| **Agente Pânico** | Monitora `data/` com watchdog, processa tickets com Gemini e simula envio de mensagens WhatsApp |

### Fluxo de Dados

```
merchant_logs.json  →  SENTINEL  →  data/ticket_*.json  →  AGENTE PÂNICO  →  data/processed/
                      (detector)      (sanitizado)       (watchdog+Gemini)
```

---

## 📁 Estrutura do Projeto

```
sentinel-monitor/
├── src/
│   ├── main.py          # Sentinel: análise + criação de tickets
│   ├── detector.py      # Taxa de sucesso (últimas 5 transações)
│   └── strategies.py    # Estratégias por tipo de erro
├── data/                # Tickets criados pelo Sentinel
│   └── processed/       # Tickets processados pelo Agente
├── agente_panico.py     # Monitor watchdog + Gemini
├── pyproject.toml
├── requirements.txt
├── docker-compose.yml
└── Dockerfile
```

---

## 🛠️ Tecnologias

- **Python 3.12+**
- **google-genai** – SDK oficial do Gemini (modelo `gemini-2.0-flash-lite`)
- **watchdog** – Monitoramento de arquivos em tempo real
- **pandas** – Análise de dados
- **Design Pattern:** Strategy (resolução por tipo de erro)

---

## ⚙️ Instalação

### Pré-requisitos

- Python 3.12 ou superior
- [Chave da API Gemini](https://ai.google.dev/gemini-api/docs) → variável `GEMINI_API_KEY`

### Setup

```bash
git clone https://github.com/SEU_USUARIO/sentinel-monitor.git
cd sentinel-monitor

python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
# ou: pip install -e .
```

---

## ▶️ Como Rodar

### 1. Sentinel

Analisa `data/merchant_logs.json` e, ao detectar anomalia (taxa de sucesso &lt; threshold), cria tickets em `data/`.

```bash
python src/main.py
```

| Argumento | Padrão | Descrição |
|-----------|--------|-----------|
| `--file` | `data/merchant_logs.json` | Caminho do arquivo de logs (JSON) |
| `--threshold` | `0.9` | Sensibilidade (0.0–1.0). Ex.: `0.85` = alerta se &lt; 85% aprovadas |

```bash
python src/main.py --threshold 0.85 --file data/merchant_logs.json
```

### 2. Agente Pânico

- **Na inicialização:** processa todos os tickets pendentes em `data/`
- **Em seguida:** monitora a pasta em tempo real (watchdog) e processa novos `ticket_*.json` automaticamente

Para cada ticket: lê JSON → extrai merchant, erro, ação sugerida → gera mensagem com Gemini → simula envio → move para `data/processed/`

```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY = "sua-chave-aqui"
python agente_panico.py

# Linux / Mac
export GEMINI_API_KEY="sua-chave-aqui"
python agente_panico.py
```

Encerrar: `Ctrl+C`

---

## 📋 Formato dos Dados

### Entrada do Sentinel (`merchant_logs.json`)

Lista de transações. Os campos `status` aceitam maiúsculas/minúsculas (`approved`, `APPROVED`, etc.).

```json
[
  { "m_id": "loja_123", "status": "approved", "error_code": null },
  { "m_id": "loja_123", "status": "declined", "error_code": "insufficient_funds" }
]
```

**Erros suportados em `strategies`:** `insufficient_funds`, `terminal_error`, `suspected_fraud`. Outros usam estratégia genérica.

### Ticket gerado (`data/ticket_{merchant}_{timestamp}.json`)

```json
{
  "merchant_id": "loja_123",
  "issue_type": "insufficient_funds",
  "suggested_action": "Notificar Lojista",
  "priority": "MEDIUM",
  "auto_message_draft": "Olá, loja_123! ...",
  "status": "OPEN"
}
```

O `merchant_id` é sanitizado (apenas alfanuméricos, `_` e `-`) para evitar path traversal.

---

## 🔒 Recursos de Segurança

- **Path traversal:** `merchant_id` sanitizado antes de gravar nomes de arquivo
- **Prompt injection:** entradas do ticket (merchant, erro, ação) truncadas e sem caracteres de controle antes do prompt Gemini
- **Validação de logs:** checagem de estrutura JSON e campos obrigatórios
- **Chave de API:** lida via variável de ambiente, sem hardcode

---

## 🐳 Docker

```bash
docker-compose up -d
```

O `docker-compose` sobe o **Sentinel** e o **Redis**. O Redis está configurado para integrações futuras; atualmente o fluxo usa apenas arquivos em `data/`.

O **Agente Pânico** deve rodar fora do Docker (depende de `GEMINI_API_KEY` e acesso ao filesystem):

```bash
# No host, com a pasta do projeto montada
export GEMINI_API_KEY="sua-chave"
python agente_panico.py
```

---

## 📄 Licença

Projeto interno / uso educacional.
