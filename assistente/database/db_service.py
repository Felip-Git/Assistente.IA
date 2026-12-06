
import os
import sqlite3

from datetime import datetime


# Caminho do banco de dados
DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "data/assistente.db"
)


def get_connection():
    """
    Cria a conexão com o banco SQLite.
    """

    os.makedirs(
        os.path.dirname(DATABASE_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_db():
    """
    Cria a tabela de interações caso ela ainda não exista.
    """

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS interacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria TEXT NOT NULL,
                tamanho_mensagem INTEGER NOT NULL,
                tempo_resposta REAL NOT NULL,
                status TEXT NOT NULL,
                data_hora TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def classify_message(message):
    """
    Identifica a categoria principal da mensagem.
    """

    text = message.lower()

    categories = {
        "Segurança digital": [
            "golpe",
            "senha",
            "sms",
            "codigo",
            "seguranca",
            "fraude",
            "banco"
        ],

        "Celular": [
            "celular",
            "iphone",
            "android",
            "aplicativo",
            "tela",
            "letras",
            "telefone"
        ],

        "Serviços digitais": [
            "gov.br",
            "gov",
            "documento",
            "inss",
            "servico publico"
        ],

        "Computador": [
            "computador",
            "notebook",
            "windows",
            "teclado",
            "mouse",
            "internet",
            "navegador"
        ]
    }

    for category, keywords in categories.items():

        if any(keyword in text for keyword in keywords):
            return category

    return "Outros"


def save_interaction(
    message,
    response_time,
    status="respondido"
):
    """
    Registra os dados de uma interação.

    Por privacidade, o conteúdo da mensagem não é armazenado.
    """

    connection = get_connection()

    try:
        category = classify_message(message)

        connection.execute("""
            INSERT INTO interacoes (
                categoria,
                tamanho_mensagem,
                tempo_resposta,
                status,
                data_hora
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            category,
            len(message),
            round(response_time, 2),
            status,
            datetime.now().isoformat(timespec="seconds")
        ))

        connection.commit()

    finally:
        connection.close()


def get_interactions():
    """
    Retorna todas as interações registradas.
    """

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT *
            FROM interacoes
            ORDER BY id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_interaction_count():
    """
    Retorna a quantidade total de interações.
    """

    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT COUNT(*) AS total
            FROM interacoes
        """).fetchone()

        return result["total"]

    finally:
        connection.close()
