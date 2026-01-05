import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from core.downloader import DownloaderCore
from database.history import HistoryDB
import threading
import os
import yt_dlp # Importado para pegar o título antes do download

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("WLF Music Downloader - Studio Suite 2026")
        self.geometry("950x680") # Aumentado um pouco para a barra
        self.configure(bg="#f0f0f0")

        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.db = HistoryDB()
        self.active_row = None # Para rastrear a linha que está baixando

        self._configurar_estilos()
        self._criar_widgets()
        self._carregar_historico()

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#f0f0f0", borderwidth=0)
        style.configure("TNotebook.Tab", padding=[15, 5], font=("Segoe UI", 9))
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        # Estilo da barra de progresso
        style.configure("TProgressbar", thickness=20)

    def _criar_widgets(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        self.tab_downloader = tk.Frame(self.notebook, bg="#f0f0f0")
        self.notebook.add(self.tab_downloader, text=" Downloader ")

        # --- ÁREA DE ENTRADA ---
        input_frame = tk.Frame(self.tab_downloader, bg="#f0f0f0")
        input_frame.pack(fill="x", padx=20, pady=15)

        tk.Label(input_frame, text="URL do Vídeo:", bg="#f0f0f0", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
        self.entry_url = tk.Entry(input_frame, width=85)
        self.entry_url.grid(row=1, column=0, padx=(0, 10), ipady=4)

        self.btn_download = tk.Button(
            input_frame, text="Download", width=15, bg="#e1e1e1",
            font=("Segoe UI", 9, "bold"), command=self._start_thread
        )
        self.btn_download.grid(row=1, column=1, rowspan=3, sticky="ns")

        tk.Label(input_frame, text="Perfil de saída:", bg="#f0f0f0", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w", pady=(10, 0))
        self.combo_qualidade = ttk.Combobox(
            input_frame, state="readonly", width=82,
            values=["MP3 320kbps (Alta)", "MP3 192kbps (Média)", "MP3 128kbps (Baixa)"]
        )
        self.combo_qualidade.current(0)
        self.combo_qualidade.grid(row=3, column=0, sticky="w", pady=5)

        # Barra de Progresso (Visível na Interface)
        tk.Label(input_frame, text="Progresso do Download:", bg="#f0f0f0", font=("Segoe UI", 8, "bold")).grid(row=4, column=0, sticky="w", pady=(10,0))
        self.progress_bar = ttk.Progressbar(input_frame, orient="horizontal", mode="determinate", length=500)
        self.progress_bar.grid(row=5, column=0, sticky="we", pady=5)

        save_frame = tk.Frame(input_frame, bg="#f0f0f0")
        save_frame.grid(row=6, column=0, columnspan=2, sticky="w", pady=10)
        tk.Label(save_frame, text="Salvar em:", bg="#f0f0f0", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lbl_path = tk.Label(save_frame, text=self.download_path, bg="#f0f0f0", fg="blue", cursor="hand2")
        self.lbl_path.pack(side="left", padx=5)
        tk.Button(save_frame, text="Mudar pasta", font=("Segoe UI", 8), command=self._alterar_pasta).pack(side="left", padx=10)

        # --- TABELA DE PROGRESSO ---
        columns = ("titulo", "progresso", "status", "tamanho", "url")
        self.tree = ttk.Treeview(self.tab_downloader, columns=columns, show="headings")
        self.tree.heading("titulo", text="Título"); self.tree.heading("progresso", text="Progresso")
        self.tree.heading("status", text="Status"); self.tree.heading("tamanho", text="Tamanho")
        self.tree.heading("url", text="URL do Vídeo")
        self.tree.column("titulo", width=300); self.tree.column("progresso", width=100, anchor="center")
        self.tree.column("status", width=100, anchor="center"); self.tree.column("tamanho", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=5)

        # --- BARRA DE AÇÕES E RODAPÉ ---
        action_frame = tk.Frame(self.tab_downloader, bg="#f0f0f0")
        action_frame.pack(fill="x", padx=10, pady=10)
        tk.Button(action_frame, text="Abrir Pasta", width=12, command=self._abrir_pasta).pack(side="left", padx=2)
        tk.Button(action_frame, text="Limpar lista", width=18, command=self._limpar_lista).pack(side="left", padx=2)

        tk.Label(self, text="© 2026 Feito por Gabriel Levi · Uso interno · Todos os direitos reservados.", 
                 bg="#f0f0f0", fg="#666666", font=("Segoe UI", 8)).pack(side="bottom", pady=(5, 2))
        self.status_bar = tk.Label(self, text="Pronto!", bd=1, relief="sunken", anchor="w")
        self.status_bar.pack(side="bottom", fill="x")

    def _update_progress(self, v):
        self.progress_bar['value'] = v
        if self.active_row:
            self.tree.set(self.active_row, "progresso", f"{v}%")
        self.status_bar.config(text=f"Baixando... {v}%")

    def _start_thread(self):
        url = self.entry_url.get()
        if not url: return
        self.btn_download.config(state="disabled")
        threading.Thread(target=self._run_download, args=(url,), daemon=True).start()

    def _run_download(self, url):
        try:
            # Pega o título antes de começar para colocar na lista
            with yt_dlp.YoutubeDL({'quiet': True, 'noplaylist': True}) as ydl:
                info_dict = ydl.extract_info(url, download=False)
                titulo = info_dict.get('title', 'Baixando...')
            
            # Cria a linha na tabela imediatamente
            self.active_row = self.tree.insert("", 0, values=(titulo, "0%", "Baixando...", "---", url))
            
            downloader = DownloaderCore(self._update_progress, lambda t: self.status_bar.config(text=t))
            qualidade = self.combo_qualidade.get()
            kbps = "320" if "320" in qualidade else "192" if "192" in qualidade else "128"
            
            info = downloader.baixar(url, kbps, self.download_path)
            caminho = os.path.join(self.download_path, f"{info['title']}.mp3")
            tamanho = f"{(info.get('filesize') or 0)/1048576:.2f} MB"
            
            self.db.salvar_historico(info['title'], url, caminho)
            self.after(0, lambda: self._finalizar_ui(info['title'], tamanho))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Erro", str(e)))
            self.btn_download.config(state="normal")

    def _finalizar_ui(self, titulo, tamanho):
        self.tree.item(self.active_row, values=(titulo, "100%", "Concluído", tamanho, "Salvo"))
        self.progress_bar['value'] = 0
        self.btn_download.config(state="normal")
        self.status_bar.config(text="Download concluído!")

    def _carregar_historico(self):
        for row in self.db.obter_historico():
            self.tree.insert("", "end", values=(row[0], "100%", "Histórico", "---", row[2]))

    def _abrir_pasta(self): os.startfile(self.download_path)
    def _limpar_lista(self): 
        for i in self.tree.get_children(): self.tree.delete(i)
    def _alterar_pasta(self):
        p = filedialog.askdirectory()
        if p: self.download_path = p; self.lbl_path.config(text=p)