# Compositor LightRAG

Sistema de geração de letras de músicas e livros de ficção usando LightRAG com integração Obsidian.

## Configuração do Ambiente

1. Criar ambiente virtual Python:
```bash
python -m venv .venv
```

2. Ativar o ambiente virtual:
- Windows:
```bash
.venv\Scripts\activate
```
- Linux/Mac:
```bash
source .venv/bin/activate
```

3. Instalar dependências:
```bash
pip install -r requirements.txt
```

4. Configurar variáveis de ambiente:
Copie o arquivo `.env.example` para `.env` e preencha com suas chaves de API:
- OPENAI_API_KEY
- OPENROUTER_API_KEY
- GOOGLE_API_KEY
- OBSIDIAN_VAULT_PATH

## Executando o Projeto

1. Iniciar o backend (FastAPI):
```bash
uvicorn src.main:app --reload
```

2. Iniciar o frontend (Streamlit):
```bash
streamlit run src/streamlit_app.py
```

3. Acesse a interface web em: http://localhost:8501

## Funcionalidades

- Upload de textos de referência para o RAG
- Geração de letras de música e livros de ficção
- Integração com Obsidian para armazenamento e organização
- Customização de estilos baseados em referências

## Estrutura do Projeto

```
CompositorLightRAG/
├── .venv/               # Ambiente virtual Python
├── src/
│   ├── main.py         # Backend FastAPI
│   └── streamlit_app.py # Frontend Streamlit
├── .env                # Variáveis de ambiente
└── requirements.txt    # Dependências do projeto
```
