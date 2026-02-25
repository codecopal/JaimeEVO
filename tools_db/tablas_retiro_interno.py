def crear_tabla_retiro_interno(conn):
    cursor = conn.cursor()

    # Tabla para operaciones de retiro interno
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_retiro_interno (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            tipo TEXT,
            importe REAL,
            moneda TEXT,
            observacion TEXT,
            impasse_origen TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_retiro_interno' creada exitosamente.")

def insertar_operacion_retiro_interno(conn, data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')
    impasse_origen = data_json.get('impasse', {}).get('origen', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        tipo = detalles.get('tipo', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda = detalles.get('monedaA', '')
        observacion = detalles.get('observacion', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_retiro_interno (
                operador, cliente, tipo, importe, moneda, observacion, impasse_origen
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (operador, cliente, tipo, importe, moneda, observacion, impasse_origen))

    conn.commit()
    print("Operación de 'Retiro Interno' insertada exitosamente.")

import json

def consultar_operaciones_retiro_interno(conn):
    cursor = conn.cursor()

    # Consultar todas las operaciones de retiro interno
    cursor.execute('''
        SELECT id, operador, cliente, tipo, importe, moneda, observacion, impasse_origen
        FROM operaciones_retiro_interno
        ORDER BY id
    ''')

    resultados = cursor.fetchall()

    # Convertir resultados en JSON
    operaciones = []
    for fila in resultados:
        operaciones.append({
            "id": fila[0],
            "operador": fila[1],
            "cliente": fila[2],
            "tipo": fila[3],
            "importe": fila[4],
            "moneda": fila[5],
            "observacion": fila[6],
            "impasse_origen": fila[7]
        })

    return json.dumps(operaciones, indent=4)

