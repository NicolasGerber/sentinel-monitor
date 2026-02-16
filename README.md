# 🛡️ Sentinel Monitor - Proactive Support System

> **"Não espere o cliente reclamar. Resolva antes que ele perceba."**

O **Sentinel Monitor** é uma ferramenta de engenharia de suporte desenvolvida para monitorar a saúde transacional de lojistas em tempo real. Ele inverte a lógica do suporte tradicional (reativo) para um modelo **preditivo e proativo**.

---

## 🚀 O Problema que Resolve

Em fintechs de alta performance, esperar que um lojista abra um chamado no Reclame Aqui sobre "vendas negadas" gera churn e prejuízo financeiro.

O **Sentinel** atua na camada de dados para:
1.  **Detectar** quedas bruscas na taxa de aprovação de vendas.
2.  **Diagnosticar** a causa raiz (ex: Saldo Insuficiente, Erro de Terminal).
3.  **Automatizar** a criação de tickets de suporte com ações sugeridas.

---

## 🛠️ Tecnologias e Arquitetura

* **Linguagem:** Python 3.12+
* **Design Pattern:** Strategy Pattern (para modularizar as ações de resolução).
* **Features:**
    * 📊 **Statistical Anomaly Detection:** Algoritmo de janela deslizante para detecção de falhas.
    * 🖥️ **CLI (Command Line Interface):** Controle total via terminal (`argparse`).
    * 📝 **Structured Logging:** Rastreabilidade completa de eventos e erros.
    * 🤖 **Ticket Automation:** Geração automática de artefatos JSON para integração com CRM.

---

## ⚙️ Como Rodar

### Pré-requisitos
* Python 3.x instalado

### Instalação
```bash
# Clone o repositório
git clone [https://github.com/SEU_USUARIO/sentinel-monitor.git](https://github.com/SEU_USUARIO/sentinel-monitor.git)
cd sentinel-monitor

# (Opcional) Crie um ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac