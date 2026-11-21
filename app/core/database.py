"""En este archivo se crea la conexion (session) a la bd"""

import pymysql
from pymysql.cursors import DictCursor
from app.core.config import settings #Para esto ocupaba el objeto con la info del .env


def get_connection():
    """Se conecta y crea una session con la bd, usando la info del .env"""
    return pymysql.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database=settings.DB_NAME,
        cursorclass=DictCursor,
    )


def fetch_all(sql, params=()):
    """Select * from ..."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def fetch_one(sql, params=()):
    """Select item1 from..."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()
    finally:
        conn.close()


def execute(sql, params=()):
    """Ejecuta DELETES, INSERTS, UPDATES"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()
