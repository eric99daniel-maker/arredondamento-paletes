import subprocess
import sys
import os
from pathlib import Path


def main():
    # Inicia o backend
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"])

    # Inicia o frontend (Vite build)
    frontend_dir = Path(__file__).parent.parent / "frontend"
    os.chdir(frontend_dir)

    try:
        # Se já tiver build, usa o build estático
        if (frontend_dir / "dist").exists():
            subprocess.Popen(["npx", "serve", "-s", "dist", "-l", "5173"])
        else:
            subprocess.Popen(["npm", "run", "dev"])
    except:
        print("Frontend não encontrado. Iniciando modo dev...")
        subprocess.Popen(["npm", "run", "dev"])

    print("Aplicação iniciada!")
    print("Acesse: http://localhost:5173")
    input("\nPressione Enter para fechar...")


if __name__ == "__main__":
    main()