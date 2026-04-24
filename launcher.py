import sys
import subprocess
import time
import os
from pathlib import Path


def run_backend():
    backend_dir = Path(__file__).parent / "backend"
    print("🚀 Iniciando Backend...")
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=backend_dir,
        creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
    )


def run_frontend():
    frontend_dir = Path(__file__).parent / "frontend"
    print("🌐 Iniciando Frontend...")
    try:
        if (frontend_dir / "dist").exists():
            # Usa build estático se existir
            return subprocess.Popen(["npx", "serve", "-s", "dist", "-l", "5173"], cwd=frontend_dir, shell=True)
        else:
            return subprocess.Popen(["npm", "run", "dev"], cwd=frontend_dir, shell=True)
    except:
        print("⚠️ Frontend não encontrado")
        return None


def run_distri_automatica():
    print("🤖 Iniciando Distribuição Automática...")
    distri_path = Path(__file__).parent / "distri_automatica.py"

    if not distri_path.exists():
        print("❌ Arquivo distri_automatica.py não encontrado!")
        return

    try:
        subprocess.Popen([sys.executable, str(distri_path)], creationflags=subprocess.CREATE_NEW_CONSOLE)
        print("✅ Automação iniciada em nova janela!")
    except Exception as e:
        print(f"Erro ao iniciar automação: {e}")


def main():
    print("=" * 90)
    print("   SISTEMA COMPLETO - ARREDONDAMENTO DE PALETES + DISTRIBUIÇÃO AUTOMÁTICA")
    print("=" * 90)

    # Inicia Backend e Frontend
    backend_proc = run_backend()
    time.sleep(5)  # Aguarda backend iniciar
    frontend_proc = run_frontend()

    print("\n✅ Sistema web iniciado!")
    print("   Acesse: http://localhost:5173")
    print("\nOpções:")
    print("   1. Use o sistema normalmente")
    print("   2. Clique no botão 'Iniciar Distribuição Automática' dentro do app")

    print("\nPressione Enter para fechar o sistema quando terminar...")
    input()

    # Fecha processos ao sair
    if backend_proc:
        backend_proc.terminate()
    if frontend_proc:
        frontend_proc.terminate()

    print("Sistema encerrado.")


if __name__ == "__main__":
    main()