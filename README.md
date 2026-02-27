# 🛡️ Sentinel Monitor – Sistema de Suporte Proativo

> **"Não espere o cliente reclamar. Resolva antes que ele perceba."**

Sistema de monitoramento transacional para fintechs que combina **detecção de anomalias** com **respostas automáticas em tempo real**, usando IA para gerar mensagens empáticas para lojistas.

---

## 🚀 Visão Geral

O projeto é composto por dois componentes que trabalham em conjunto:

| Componente | Função |
|------------|--------|
| **Sentinel** | Analisa logs de transações, detecta anomalias e cria tickets JSON em `data/` |
| **Agente Pânico** | Monitora `data/`, processa novos tickets com Gemini e simula envio de mensagens WhatsApp |

### Fluxo de Dados

```
merchant_logs.json  →  SENTINEL  →  data/ticket_*.json  →  AGENTE PÂNICO  →  data/processed/
                                    (watchdog)                 (Gemini)
```

---

## 📁 Estrutura do Projeto

```
sentinel-monitor/
├── src/
│   ├── main.py          # Sentinel: detecção de anomalias + criação de tickets
│   ├── detector.py      # Algoritmo de taxa de sucesso (janela deslizante)
│   └── strategies.py    # Estratégias de resolução por tipo de erro
├── data/                # Tickets criados pelo Sentinel
│   └── processed/       # Tickets já processados pelo Agente Pânico
├── agente_panico.py     # Monitor com watchdog + Gemini
├── radar.py             # Utilitário: lista modelos Gemini disponíveis
├── pyproject.toml
├── docker-compose.yml
└── Dockerfile
```

---

## 🛠️ Tecnologias

- **Python 3.12+**
- **google-genai** – SDK oficial do Gemini
- **watchdog** – Monitoramento de arquivos em tempo real
- **pandas** – Análise de dados
- **Design Pattern:** Strategy (ações de resolução por tipo de erro)

---

## ⚙️ Instalação

### Pré-requisitos

- Python 3.12 ou superior
- [Chave da API Gemini](https://ai.google.dev/gemini-api/docs) (`GEMINI_API_KEY`)

### Setup

```bash
# Clone o repositório
git clone https://github.com/SEU_USUARIO/sentinel-monitor.git
cd sentinel-monitor

# Crie e ative o ambiente virtual
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # Linux/Mac

# Instale as dependências (pip)
pip install -e .
```

Ou com **uv**:

```bash
uv pip install -e .
```

---

## ▶️ Como Rodar

### 1. Sentinel (análise de logs)

Analisa `data/merchant_logs.json` e, ao detectar anomalia, cria tickets em `data/`.

```bash
python src/main.py
```

**Argumentos opcionais:**

| Argumento | Padrão | Descrição |
|-----------|--------|-----------|
| `--file` | `data/merchant_logs.json` | Caminho do arquivo de logs (JSON) |
| `--threshold` | `0.9` | Sensibilidade do alerta (0.0 a 1.0) |

Exemplo com threshold customizado:

```bash
python src/main.py --threshold 0.85
```

### 2. Agente Pânico (monitor + IA)

Monitora a pasta `data/` em tempo real. Quando um novo `ticket_*.json` é criado:

1. Lê o JSON
2. Extrai merchant, erro e ação sugerida
3. Gera mensagem empática com Gemini
4. Simula envio no console
5. Move o ticket para `data/processed/`

```bash
# Defina a chave da API (Windows PowerShell)
$env:GEMINI_API_KEY = "sua-chave-aqui"

# Execute o agente (fica rodando até Ctrl+C)
python agente_panico.py
```

### 3. Radar (verificar modelos disponíveis)

Lista os modelos Gemini liberados para a sua API key:

```bash
python radar.py
```

---

## 📋 Formato dos Dados

### Entrada do Sentinel (`merchant_logs.json`)

```json
[
  { "m_id": "loja_123", "status": "approved", "error_code": null },
  { "m_id": "loja_123", "status": "declined", "error_code": "insufficient_funds" }
]
```

### Ticket gerado (`data/ticket_merchant_timestamp.json`)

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

---

## 🐳 Docker

```bash
docker-compose up -d
```

O `docker-compose.yml` define o serviço Sentinel e Redis. O Agente Pânico deve ser executado separadamente (requer `GEMINI_API_KEY`).

---

## 📄 Licença

Projeto interno / uso educacional.
