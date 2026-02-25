import sqlite3

def crear_tabla_registro_comision(conn):
    # Crear una tabla para almacenar registros de comisiones
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registro_comision (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            cliente TEXT,
            tipo TEXT,
            importe REAL,
            monedaA TEXT,
            observacion TEXT
        )
    ''')
    
    # Confirmar los cambios
    conn.commit()
    
    print("Tabla 'registro_comision' creada exitosamente.")


def insertar_registro_comision(conn, id_registro, registro):
    # Conectar a la base de datos
    cursor = conn.cursor()

    # Extraer datos del registro de comisiones
    cliente = registro.get('cliente', '')
    detalles = registro.get('detalles', {})
    
    tipo = detalles.get('tipo', '')
    importe = float(detalles.get('importe', '0').replace(',', ''))
    monedaA = detalles.get('monedaA', '')
    observacion = detalles.get('observacion', '')

    # Insertar los datos en la tabla registro_comision
    cursor.execute('''
        INSERT INTO registro_comision (
            id_registro, cliente, tipo, importe, monedaA, observacion
        ) VALUES (?, ?, ?, ?, ?, ?)
    ''', (id_registro, cliente, tipo, importe, monedaA, observacion))
    
    # Confirmar los cambios
    conn.commit()
    
    print("Registro de comision insertado exitosamente.")
