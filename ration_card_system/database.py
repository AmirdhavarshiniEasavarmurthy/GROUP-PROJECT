import sqlite3
import json

def get_db_connection():
    conn = sqlite3.connect('ration_card.db')
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

# For Oracle SQL*Plus conversion (uncomment and modify for Oracle)
"""
import cx_Oracle

def get_db_connection():
    # Oracle connection parameters
    dsn = cx_Oracle.makedsn("localhost", 1521, service_name="orcl")
    connection = cx_Oracle.connect(
        user="ration_user",
        password="password",
        dsn=dsn
    )
    return connection
"""