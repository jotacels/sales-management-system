# Arquivo: database.py
import sqlite3
import logging
from contextlib import closing
from catalogo_config import ITENS_DE_ESTOQUE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

DB_FILE = "meu_negocio.db"

class InsufficientStockError(Exception): pass
class ItemNotFoundError(Exception): pass

def conectar():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    except sqlite3.Error as e:
        logger.exception("Erro ao conectar ao banco: %s", e)
        raise

def iniciar_banco():
    with conectar() as conn:
        with closing(conn.cursor()) as cursor:
            cursor.execute("CREATE TABLE IF NOT EXISTS estoque (nome_item TEXT PRIMARY KEY, quantidade INTEGER NOT NULL)")
            cursor.execute("CREATE TABLE IF NOT EXISTS vendas (id INTEGER PRIMARY KEY AUTOINCREMENT, item_vendido TEXT NOT NULL, preco_pago REAL NOT NULL, data_venda TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            
            for item in ITENS_DE_ESTOQUE:
                cursor.execute("INSERT OR IGNORE INTO estoque (nome_item, quantidade) VALUES (?, ?)", (item, 0))
            conn.commit()

def get_estoque():
    with conectar() as conn:
        return conn.execute("SELECT nome_item, quantidade FROM estoque ORDER BY nome_item").fetchall()

def atualizar_estoque(nome_item, nova_quantidade):
    with conectar() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM estoque WHERE nome_item = ?", (nome_item,))
        if cursor.fetchone()[0] == 0: raise ItemNotFoundError(f"Item '{nome_item}' não existe.")
        conn.execute("UPDATE estoque SET quantidade = ? WHERE nome_item = ?", (nova_quantidade, nome_item))
        conn.commit()

def registrar_venda_e_atualizar_estoque(item_vendido, preco_pago, regra_reducao):
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO vendas (item_vendido, preco_pago) VALUES (?, ?)", (item_vendido, preco_pago))
        
        if regra_reducao:
            itens_a_reduzir = [regra_reducao] if isinstance(regra_reducao, str) else regra_reducao
            for item in itens_a_reduzir:
                cursor.execute("SELECT quantidade FROM estoque WHERE nome_item = ?", (item,))
                res = cursor.fetchone()
                if not res: raise ItemNotFoundError(f"Erro Config: '{item}' não existe no estoque.")
                if res[0] <= 0: raise InsufficientStockError(f"Estoque insuficiente para '{item}'.")
                cursor.execute("UPDATE estoque SET quantidade = ? WHERE nome_item = ?", (res[0] - 1, item))
        conn.commit()

def get_historico_vendas_hoje():
    with conectar() as conn:
        return conn.execute("SELECT item_vendido, preco_pago, strftime('%H:%M:%S', data_venda) FROM vendas WHERE DATE(data_venda) = DATE('now', 'localtime') ORDER BY data_venda DESC").fetchall()