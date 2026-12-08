import sqlite3
import pandas as pd

sqlite_path = r"C:\Users\User\Desktop\Python Scripts\Python ComfyUI Selector\backup_db\civitai_manager - copia.db"
sqlite_conn = sqlite3.connect(sqlite_path)


server = 'localhost\\MSSQLSERVER2'
database = 'CivitaiManager'

tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE"
    " 'sqlite_%';",
    sqlite_conn)

