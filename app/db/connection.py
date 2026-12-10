import certifi
import pymysql

from pymysql.cursors import DictCursor

from app.core.config import *

def create_server_connection():
    return pymysql.connect(
        host=TIDB_HOST,
        port=TIDB_PORT,
        user=TIDB_USER,
        password=TIDB_PASSWORD,
        charset="utf8mb4",
        cursorclass=DictCursor,
        ssl={"ca": certifi.where()}
    )

def create_connection():
    return pymysql.connect(
        host=TIDB_HOST,
        port=TIDB_PORT,
        user=TIDB_USER,
        password=TIDB_PASSWORD,
        database=TIDB_DATABASE,
        charset="utf8mb4",
        cursorclass=DictCursor,
        ssl={"ca": certifi.where()}
    )