from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import Optional
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

def install_lightrag():
    """Install LightRAG if not already installed."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", 
                             "git+https://github.com/HKUDS/LightRAG.git"])
        return True
    except subprocess.CalledProcessError:
        return False

# Try importing LightRAG
try:
    # Importing directly from the package
    from lightrag.core import LightRAG
    from lightrag.schema import QueryParam
except ImportError as e:
    print(f"Error importing LightRAG: {e}")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", 
                             "git+https://github.com/HKUDS/LightRAG.git"])
        from lightrag.core import LightRAG
        from lightrag.schema import QueryParam
    except (ImportError, subprocess.CalledProcessError) as e:
        print(f"Failed to install/import LightRAG: {e}")
        sys.exit(1)
import httpx
import asyncio
import markdown_it

# Carregar variáveis de ambiente
load_dotenv()

# Inicializar app FastAPI
app = FastAPI(title="Compositor LightRAG")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurar logging
import logging
logging.basicConfig(
    filename='logs/_Composer_LightRAG.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Criar diretórios necessários
for dir_path in ["rag_storage", "embeddings", "temp_docs"]:
    Path(dir_path).mkdir(exist_ok=True)
    logging.info(f"Diretório {dir_path} verificado/criado")

# Função para inicializar LightRAG
def init_lightrag():
    try:
        rag = LightRAG(
            workspace="rag_storage",
            vector_storage="nano",
            graph_storage="networkx",
            kv_storage="json",
            doc_status_storage="json",
            embedding_path="embeddings"
        )
        logging.info("LightRAG inicializado com sucesso")
        return rag
    except Exception as e:
        logging.error(f"Erro ao inicializar LightRAG: {str(e)}")
        raise e

# Inicializar LightRAG
try:
    lightrag = init_lightrag()
except Exception as e:
    logging.error(f"Falha crítica ao inicializar LightRAG: {str(e)}")
    raise e

class OpenrouterClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
        
    async def chat_completion(self, model: str, messages: list):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "https://github.com/HKUDS/LightRAG",
                },
                json={
                    "model": model,
                    "messages": messages
                }
            )
            return response.json()

class GeminiClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1"
        
    async def generate_embeddings(self, text: str):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/models/embedding-001:embedContent",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "models/embedding-001",
                    "content": {"parts": [{"text": text}]}
                }
            )
            if response.status_code == 200:
                data = response.json()
                return data["embedding"]
            else:
                raise Exception(f"Erro ao gerar embeddings: {response.text}")

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="Compositor LightRAG")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize APIs
gemini_client = GeminiClient(api_key=os.getenv("GEMINI_API_KEY"))
openrouter_client = OpenrouterClient(api_key=os.getenv("OPENROUTER_API_KEY"))

# Initialize LightRAG
async def initialize_rag():
    rag = LightRAG(
        working_dir="./rag_storage",
        embedding_func=lambda x: gemini_client.generate_embeddings(x),
        llm_model_func=lambda x: asyncio.run(openrouter_client.chat_completion(
            model="anthropic/claude-3-opus",
            messages=[{"role": "user", "content": x}]
        ))["choices"][0]["message"]["content"]
    )
    await rag.initialize_storages()
    await rag.initialize_pipeline_status()
    return rag

rag = None

@app.on_event("startup")
async def startup_event():
    global rag
    rag = await initialize_rag()

# API Routes
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a text file for RAG processing"""
    content = await file.read()
    text = content.decode()
    await lightrag.add_document_content(text)
    return {"message": "File uploaded and processed successfully"}

@app.post("/generate")
async def generate_content(
    prompt: str,
    content_type: str,
    style_reference: Optional[str] = None,
    model_id: Optional[str] = None
):
    """Generate content using RAG"""
    mode = "hybrid"
    
    # Configurar o modelo LLM com base no model_id selecionado
    if model_id:
        llm_model_func = lambda x: asyncio.run(openrouter_client.chat_completion(
            model=model_id,
            messages=[{"role": "user", "content": x}]
        ))["choices"][0]["message"]["content"]
    else:
        # Modelo padrão (Claude-3 Opus)
        llm_model_func = lambda x: asyncio.run(openrouter_client.chat_completion(
            model="anthropic/claude-3-opus",
            messages=[{"role": "user", "content": x}]
        ))["choices"][0]["message"]["content"]
    
    # Atualizar o modelo no RAG
    lightrag.set_llm_model(llm_model_func)
    
    query_param = QueryParam(
        mode=mode,
        user_prompt=f"Generate a {content_type} in the style of {style_reference if style_reference else 'general'} based on: {prompt}"
    )
    
    response = await lightrag.rag_query(prompt)
    return {"generated_content": response}

# Inicializar clientes
openrouter_client = OpenrouterClient(os.getenv("OPENROUTER_API_KEY"))
gemini_client = GeminiClient(os.getenv("GEMINI_API_KEY"))

# Inicializar RAG
rag = LightRAG.from_text_file("rag_storage/text.txt")
rag.set_embedding_fn(gemini_client.generate_embeddings)

@app.post("/generate")
async def generate_content_endpoint(
    prompt: str,
    model_id: str,
    content_type: str = "music",  # "music" ou "fiction"
):
    """Generate content using selected model"""
    try:
        messages = [{"role": "system", "content": "You are a creative assistant."}, 
                   {"role": "user", "content": prompt}]
        
        response = await openrouter_client.chat_completion(model_id, messages)
        generated_content = response["choices"][0]["message"]["content"]
        
        # Inserir no RAG para histórico e busca
        await lightrag.add_document_content(generated_content)
        
        return {"content": generated_content, "success": True}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.post("/obsidian/sync")
async def sync_with_obsidian():
    """Sync generated content with Obsidian vault"""
    vault_path = os.getenv("OBSIDIAN_VAULT_PATH")
    if not vault_path:
        return {"error": "OBSIDIAN_VAULT_PATH não configurado", "success": False}
        
    try:
        # Buscar histórico de geração do RAG
        history = await lightrag.get_all_documents()
        
        # Criar arquivo markdown no vault
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = Path(vault_path) / f"generated_content_{timestamp}.md"
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# Conteúdo Gerado\n\n")
            for text in history:
                f.write("## Conteúdo\n\n")
                f.write(text + "\n\n")
                
        return {"message": "Sync completed", "success": True}
    except Exception as e:
        return {"error": str(e), "success": False}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
