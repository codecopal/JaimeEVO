def crear_tabla_transferencia_nacional(conn):
    cursor = conn.cursor()

    # Crear la tabla para TRANSFERENCIA NACIONAL
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_transferencia_nacional (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            tipo TEXT,
            importe REAL,
            moneda_a TEXT,
            comision REAL,
            comision_fija REAL,
            moneda_b TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_transferencia_nacional' creada exitosamente.")

def insertar_operacion_transferencia_nacional(conn, data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        tipo = detalles.get('tipo', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda_a = detalles.get('monedaA', '')
        comision = float(detalles.get('comision', '0').replace(',', ''))
        comision_fija = float(detalles.get('comisionFija', '0').replace(',', ''))
        moneda_b = detalles.get('monedaB', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_transferencia_nacional (
                id_registro, operador, cliente, tipo, importe, moneda_a, comision, comision_fija, moneda_b
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro,operador, cliente, tipo, importe, moneda_a, comision, comision_fija, moneda_b
        ))

    conn.commit()
    print("Registro de 'TRANSFERENCIA NACIONAL' insertado exitosamente.")
