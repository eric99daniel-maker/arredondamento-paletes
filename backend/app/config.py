from pathlib import Path
from dotenv import load_dotenv
import os
from datetime import datetime

# Carrega variáveis de ambiente
load_dotenv()

# Diretório de arquivos CSV na rede
DIRETORIO_CSV = Path(r'\\192.168.70.250\hd\csv')

# Configurações da aplicação
APP_TITLE = "Arredondamento de Paletes"
DEBUG = True

# Configurações do CORS (Frontend Vite roda na porta 5173)
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

def get_simu_file():
    """Retorna o caminho do arquivo simu do dia atual"""
    hoje = datetime.now().strftime("%d%m%y")
    return DIRETORIO_CSV / f"simu{hoje}.csv"