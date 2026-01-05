import yt_dlp
import os
import sys

class DownloaderCore:
    def __init__(self, callback_progresso, callback_status):
        self.callback_progresso = callback_progresso
        self.callback_status = callback_status

    def get_ffmpeg_path(self):
        # Encontra o caminho absoluto da pasta raiz do projeto
        base_path = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        
        if getattr(sys, 'frozen', False):
            # Caminho usado quando for um executável (.exe)
            return os.path.join(sys._MEIPASS, "ffmpeg")
        
        # Caminho absoluto para a pasta ffmpeg durante o desenvolvimento
        return os.path.join(base_path, "ffmpeg")

    def hook_progresso(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%', '').strip()
            try:
                self.callback_progresso(float(p))
                self.callback_status(f"Baixando: {d.get('_percent_str')}")
            except:
                pass

    def baixar(self, url, qualidade='192', destino='downloads'):
        if not os.path.exists(destino):
            os.makedirs(destino)

        ydl_opts = {
            'format': 'bestaudio/best',
            'noplaylist': True,
            'outtmpl': f'{destino}/%(title)s.%(ext)s',
            'progress_hooks': [self.hook_progresso],
            'ffmpeg_location': self.get_ffmpeg_path(), # Busca o executável portátil
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': qualidade,
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return info # Retorna metadados como título