import streamlit as st
import requests
from pathlib import Path
import os
from dotenv import load_dotenv
import sys
import json
import logging
from typing import Optional, Tuple, List

# Configure logging
logging.basicConfig(
    filename='_Composer_LightRAG.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Adicionar o diretório src ao PYTHONPATH
src_path = str(Path(__file__).parent.parent)
sys.path.append(src_path)

# Carregar variáveis de ambiente
load_dotenv()

# Definição dos modelos disponíveis no OpenRouter
OPENROUTER_MODELS = {
    "OpenAI": {
        "gpt-4-turbo-preview": {"free": False, "id": "openai/gpt-4-turbo-preview"},
        "gpt-4": {"free": False, "id": "openai/gpt-4"},
        "gpt-3.5-turbo": {"free": True, "id": "openai/gpt-3.5-turbo"},
    },
    "Anthropic": {
        "claude-3-opus": {"free": False, "id": "anthropic/claude-3-opus"},
        "claude-3-sonnet": {"free": False, "id": "anthropic/claude-3-sonnet"},
        "claude-2": {"free": True, "id": "anthropic/claude-2"},
    },
    "Google": {
        "gemini-pro": {"free": True, "id": "google/gemini-pro"},
        "gemini-pro-vision": {"free": False, "id": "google/gemini-pro-vision"},
    },
    "Meta": {
        "llama-2-70b": {"free": True, "id": "meta-llama/llama-2-70b-chat"},
        "llama-2-13b": {"free": True, "id": "meta-llama/llama-2-13b-chat"},
    },
    "Mistral": {
        "mistral-medium": {"free": False, "id": "mistral-ai/mistral-medium"},
        "mixtral-8x7b": {"free": True, "id": "mistralai/mixtral-8x7b"},
    }
}

def main():
    st.set_page_config(page_title="CompositorLightRAG", page_icon="📝", layout="wide")
    st.title("CompositorLightRAG")

    # Sidebar para seleção de abas
    st.sidebar.title("Navegação")
    page = st.sidebar.radio(
        "Selecione uma página",
        ["Gerador de Conteúdo", "LightRAG Manager", "Integração Obsidian"]
    )

    if page == "Gerador de Conteúdo":
        show_content_generator()
    elif page == "LightRAG Manager":
        show_lightrag_manager()
    else:
        show_obsidian_integration()

def setup_available_models():
    """Configura a lista de modelos disponíveis"""
    available_models = []
    for provider, models in OPENROUTER_MODELS.items():
        for model_name, info in models.items():
            if info["free"]:  # Mostra apenas modelos gratuitos por padrão
                available_models.append((f"{provider} - {model_name}", info["id"]))
    return available_models

def show_content_generator():
    st.header("Gerador de Conteúdo")
    content_type = st.selectbox(
        "Tipo de Conteúdo",
        ["Letra de Música", "Livro de Ficção"]
    )

    available_models = setup_available_models()
    if not available_models:
        st.error("Nenhum modelo disponível")
        return

    with st.form("generator_form"):
        model_name, model_id = st.selectbox(
            "Selecione o Modelo",
            options=available_models,
            format_func=lambda x: x[0] if isinstance(x, tuple) else x
        )

        if content_type == "Letra de Música":
            genre = st.selectbox("Gênero Musical", ["Pop", "Rock", "Hip Hop", "Sertanejo", "MPB"])
            theme = st.text_input("Tema da Música")
            style_ref = st.text_input("Referência de Estilo (Artista/Banda)")
        else:
            genre = st.selectbox("Gênero Literário", ["Fantasia", "Ficção Científica", "Romance", "Suspense"])
            theme = st.text_input("Tema do Livro")
            style_ref = st.text_input("Referência de Estilo (Autor/Livro)")

        use_rag = st.checkbox("Usar LightRAG para enriquecimento")
        use_obsidian = st.checkbox("Salvar no Obsidian")
        
        submitted = st.form_submit_button("Gerar")

    if submitted:
        st.info("Gerando conteúdo... Por favor, aguarde.")
        try:
            # Tentativa de geração
            if use_rag:
                st.warning("Funcionalidade LightRAG em desenvolvimento")
            if use_obsidian:
                st.warning("Funcionalidade Obsidian em desenvolvimento")
        except Exception as e:
            st.error(f"Erro durante a geração: {str(e)}")

def show_lightrag_manager():
    st.header("LightRAG Manager")
    
    # Tentar importar LightRAG
    try:
        from lightrag_hku.core import LightRAG
        st.success("LightRAG importado com sucesso!")
        
        # Interface do LightRAG
        st.subheader("Gerenciamento de Documentos")
        uploaded_file = st.file_uploader("Carregar Documento", type=["txt", "pdf", "docx"])
        
        if uploaded_file is not None:
            st.info("Processando documento...")
            try:
                # Criar diretório se não existir
                temp_dir = Path("temp_docs")
                temp_dir.mkdir(exist_ok=True)
                
                # Salvar arquivo temporariamente
                temp_path = temp_dir / uploaded_file.name
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getvalue())
                
                st.success(f"Documento salvo em: {temp_path}")
                # Aqui iremos adicionar a lógica de processamento do LightRAG
                
            except Exception as e:
                st.error(f"Erro ao processar documento: {str(e)}")
            finally:
                # Limpar arquivo temporário
                if 'temp_path' in locals():
                    os.remove(temp_path)
    
    except ImportError as e:
        st.error("Não foi possível carregar o LightRAG. Erro: " + str(e))
        st.info("Certifique-se de que o LightRAG está instalado corretamente.")
        if st.button("Tentar Instalar LightRAG"):
            st.info("Instalando LightRAG...")
            result = os.system("pip install git+https://github.com/HKUDS/LightRAG.git")
            if result == 0:
                st.success("LightRAG instalado com sucesso!")
                st.rerun()
            else:
                st.error("Erro ao instalar LightRAG")

def show_obsidian_integration():
    st.header("Integração Obsidian")
    
    # Tentar importar ObsidianVault
    try:
        from obsidian_py import ObsidianVault
        st.success("Obsidian importado com sucesso!")
        
        # Interface de Integração com Obsidian
        vault_path = st.text_input("Caminho do Vault do Obsidian")
        
        if vault_path:
            if os.path.exists(vault_path):
                st.success(f"Vault encontrado em: {vault_path}")
                try:
                    vault = ObsidianVault(vault_path)
                    st.info(f"Conectado ao vault: {vault.name}")
                    
                    # Opções de gerenciamento
                    st.subheader("Gerenciamento do Vault")
                    action = st.selectbox("Ação", ["Listar Notas", "Criar Nova Nota", "Buscar Notas"])
                    
                    if action == "Listar Notas":
                        st.warning("Funcionalidade em desenvolvimento")
                    elif action == "Criar Nova Nota":
                        st.warning("Funcionalidade em desenvolvimento")
                    else:  # Buscar Notas
                        st.warning("Funcionalidade em desenvolvimento")
                        
                except Exception as e:
                    st.error(f"Erro ao conectar ao vault: {str(e)}")
            else:
                st.error(f"Caminho não encontrado: {vault_path}")
    
    except ImportError as e:
        st.error("Não foi possível carregar o Obsidian. Erro: " + str(e))
        st.info("Certifique-se de que o obsidian-py está instalado corretamente.")
        if st.button("Tentar Instalar Obsidian"):
            st.info("Instalando obsidian-py...")
            result = os.system("pip install obsidian-py")
            if result == 0:
                st.success("obsidian-py instalado com sucesso!")
                st.rerun()
            else:
                st.error("Erro ao instalar obsidian-py")

if __name__ == "__main__":
    main()
