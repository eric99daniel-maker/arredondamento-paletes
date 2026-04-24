import customtkinter as ctk
import subprocess
import sys
import time
import os
import webbrowser
from pathlib import Path
import psutil  # Necessário para matar processos corretamente

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PaletesApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Arredondamento de Paletes - Aplicativo Desktop")
        self.geometry("960x680")
        self.resizable(True, True)

        self.backend_process = None
        self.frontend_process = None

        self.create_widgets()
        self.start_services()

    def create_widgets(self):
        title = ctk.CTkLabel(self, text="🛠️ Arredondamento de Paletes",
                             font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(pady=25)

        self.status_label = ctk.CTkLabel(self, text="Iniciando serviços...",
                                         font=ctk.CTkFont(size=15))
        self.status_label.pack(pady=15)

        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=40, padx=100, fill="x")

        self.open_btn = ctk.CTkButton(
            btn_frame,
            text="🌐 Abrir Sistema no Navegador",
            height=55,
            font=ctk.CTkFont(size=16),
            state="disabled",
            command=self.open_in_browser
        )
        self.open_btn.pack(pady=12, fill="x")

        self.recarregar_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Recarregar Dados do Servidor",
            height=55,
            font=ctk.CTkFont(size=16),
            fg_color="#ff9800",
            command=self.recarregar_dados
        )
        self.recarregar_btn.pack(pady=12, fill="x")

        self.distri_btn = ctk.CTkButton(
            btn_frame,
            text="🚀 Iniciar Distribuição Automática",
            height=55,
            font=ctk.CTkFont(size=16),
            fg_color="#4CAF50",
            hover_color="#45a049",
            command=self.run_distri_automatica
        )
        self.distri_btn.pack(pady=12, fill="x")

        close_btn = ctk.CTkButton(
            self,
            text="Fechar Aplicativo",
            height=45,
            fg_color="#d32f2f",
            command=self.quit_app
        )
        close_btn.pack(pady=30)

    def start_services(self):
        try:
            backend_dir = Path("backend").resolve()
            if not backend_dir.exists():
                self.status_label.configure(text="❌ Pasta 'backend' não encontrada!", text_color="red")
                return

            self.status_label.configure(text="🚀 Iniciando Backend...", text_color="yellow")

            # Inicia o Backend (Uvicorn)
            self.backend_process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
                cwd=backend_dir,
                creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
            )

            time.sleep(7)  # Tempo para o backend subir

            # Inicia o Frontend (Vite)
            frontend_dir = Path("frontend").resolve()
            self.status_label.configure(text="🌐 Iniciando Frontend...", text_color="yellow")

            self.frontend_process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=frontend_dir,
                shell=True,
                creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
            )

            time.sleep(5)

            self.status_label.configure(
                text="✅ Sistema iniciado com sucesso!\n\nUse os botões abaixo",
                text_color="green"
            )
            self.open_btn.configure(state="normal")

        except Exception as e:
            self.status_label.configure(text=f"Erro ao iniciar:\n{e}", text_color="red")

    def kill_process_tree(self, proc):
        """Mata o processo principal + todos os processos filhos (importante para Uvicorn)"""
        if not proc or not proc.pid:
            return
        try:
            parent = psutil.Process(proc.pid)
            children = parent.children(recursive=True)

            # Termina todos os filhos primeiro
            for child in children:
                try:
                    child.terminate()
                except:
                    pass

            # Termina o processo principal
            try:
                parent.terminate()
            except:
                pass

            # Espera e força kill se necessário
            gone, alive = psutil.wait_procs(children + [parent], timeout=6)
            for p in alive:
                try:
                    p.kill()
                except:
                    pass
        except (psutil.NoSuchProcess, psutil.AccessDenied, Exception):
            pass

    def open_in_browser(self):
        webbrowser.open("http://localhost:5173")

    def recarregar_dados(self):
        self.status_label.configure(text="🔄 Recarregando dados do servidor...", text_color="orange")
        try:
            # Abre o frontend com parâmetro para forçar reload
            webbrowser.open("http://localhost:5173?reload=true")
            time.sleep(2)
            self.status_label.configure(text="✅ Recarregamento solicitado!\nVerifique no navegador.", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Erro ao recarregar: {e}", text_color="red")

    def run_distri_automatica(self):
        try:
            distri_path = Path("distri_automatica.py").resolve()
            if not distri_path.exists():
                error_win = ctk.CTkToplevel(self)
                error_win.title("Erro")
                ctk.CTkLabel(error_win, text="Arquivo distri_automatica.py não encontrado!").pack(pady=20, padx=20)
                ctk.CTkButton(error_win, text="Fechar", command=error_win.destroy).pack(pady=10)
                return

            subprocess.Popen([sys.executable, str(distri_path)],
                             creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
            self.status_label.configure(text="🚀 Automação iniciada em nova janela!", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Erro ao iniciar automação: {e}", text_color="red")

    def quit_app(self):
        self.status_label.configure(text="🛑 Encerrando todos os serviços...", text_color="orange")

        # Mata o backend de forma mais agressiva
        if self.backend_process:
            self.kill_process_tree(self.backend_process)

        # Mata o frontend
        if self.frontend_process:
            try:
                self.frontend_process.terminate()
                self.frontend_process.wait(timeout=5)
            except:
                pass

        # Espera a porta 8000 ser liberada
        time.sleep(2.5)

        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    app = PaletesApp()
    app.mainloop()