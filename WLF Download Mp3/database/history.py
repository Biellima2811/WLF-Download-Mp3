import sqlite3
import os
from datetime import datetime

class HistoryDB:
    def __init__(self):
        base_dir = os.path.join(os.path.expanduser("~"), ".wlf_downloader")
        if not os.path.exists(base_dir):
            os.makedirs(base_dir)
            
        self.db_path = os.path.join(base_dir, "history.db")
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        # Adicionamos a coluna 'caminho' para saber onde o arquivo está
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT,
                url TEXT,
                data TEXT,
                caminho TEXT
            )
        ''')
        self.conn.commit()

    def salvar_historico(self, titulo, url, caminho):
        cursor = self.conn.cursor()
        data_atual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        cursor.execute('INSERT INTO downloads (titulo, url, data, caminho) VALUES (?, ?, ?, ?)', 
                       (titulo, url, data_atual, caminho))
        self.conn.commit()

    def obter_historico(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT titulo, data, caminho FROM downloads ORDER BY id DESC')
        return cursor.fetchall()