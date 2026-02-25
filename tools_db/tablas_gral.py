import sqlite3
from datetime import datetime


def crear_tabla_registro_gral(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registro_gral (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            comanda TEXT,
            status TEXT,
            last_step TEXT,
            error_message TEXT,
            error_at TEXT,
            intentos INTEGER DEFAULT 1
        )
    ''')
    conn.commit()
    _migrar_columnas_registro_gral(conn)
    print("Tabla 'registro_gral' creada exitosamente.")


def _migrar_columnas_registro_gral(conn):
    """Añade columnas nuevas si no existen (migración para BDs existentes)."""
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(registro_gral)")
    columnas = {row[1] for row in cursor.fetchall()}
    nuevas = [
        ("last_step", "TEXT"),
        ("error_message", "TEXT"),
        ("error_at", "TEXT"),
        ("intentos", "INTEGER DEFAULT 1"),
    ]
    for col, tipo in nuevas:
        if col not in columnas:
            cursor.execute(f"ALTER TABLE registro_gral ADD COLUMN {col} {tipo}")
    conn.commit()

def insertar_registro_gral(conn,date,data_json,status):
    # Conectar a la base de datos
    cursor = conn.cursor()

    # Extraer datos del registro

    # Insertar los datos en la tabla, incluyendo id_registro
    cursor.execute('''
        INSERT INTO registro_gral (
            date, comanda, status 
        ) VALUES (?, ?, ?)
    ''', (date, str(data_json), status))

    # Confirmar los cambios
    conn.commit()
    
    # Obtener el id del registro recién insertado
    last_id = cursor.lastrowid
    
    print(f"Registro insertado exitosamente con id: {last_id}")
    
    # Retornar el id del registro
    return last_id

def obtener_registros_gral_pendientes(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM registro_gral WHERE status = '-';")
        records = cursor.fetchall()
        return records
    except sqlite3.Error as e:
        print(f"Error retrieving records: {e}")
        return []

def actualizar_registro_gral_a_grupos(conn, record_id):
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE registro_gral SET status = 'GRUPOS', last_step = NULL, error_message = NULL, error_at = NULL WHERE id = ?;",
            (record_id,),
        )
        conn.commit()
        print(f" id {record_id} updated to 'GRUPOS'.")
    except sqlite3.Error as e:
        print(f"Error updating record: {e}")


def actualizar_last_step(conn, record_id, step_name):
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE registro_gral SET last_step = ? WHERE id = ?;", (step_name, record_id))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error actualizando last_step: {e}")


def marcar_error_registro(conn, record_id, step_name, error_msg):
    cursor = conn.cursor()
    try:
        now = datetime.now().isoformat()
        cursor.execute(
            "UPDATE registro_gral SET status = 'ERROR', last_step = ?, error_message = ?, error_at = ? WHERE id = ?;",
            (step_name, str(error_msg)[:500], now, record_id),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error marcando error: {e}")


def obtener_registro_por_id(conn, record_id):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM registro_gral WHERE id = ?;", (record_id,))
        return cursor.fetchone()
    except sqlite3.Error as e:
        print(f"Error obteniendo registro: {e}")
        return None


def resetear_registro_para_reintento(conn, record_id):
    """Resetea status a '-' para permitir reprocesamiento."""
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE registro_gral SET status = '-', error_message = NULL, error_at = NULL, "
            "intentos = COALESCE(intentos, 1) + 1 WHERE id = ?;",
            (record_id,),
        )
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error reseteando registro: {e}")



