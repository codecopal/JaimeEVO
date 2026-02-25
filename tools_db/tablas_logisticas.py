def crear_tabla_logistica_unificada(conn):
    cursor = conn.cursor()

    # Crear una tabla para las operaciones de logística
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_logistica (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            direccion TEXT,
            franja_horaria TEXT,
            de_parte_de TEXT,
            preguntar_por TEXT,
            tiene_cochera BOOLEAN,
            tipo_operacion TEXT,
            importe REAL,
            moneda TEXT,
            observaciones TEXT,
            impasse_origen TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_logistica' creada exitosamente.")

def insertar_operacion_logistica_unificada(conn, data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')
    impasse_origen = data_json.get('impasse', {}).get('origen', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        direccion = detalles.get('direccion', '')
        franja_horaria = detalles.get('franjaHoraria', '')
        de_parte_de = detalles.get('deParteDe', '')
        preguntar_por = detalles.get('preguntarPor', '')
        tiene_cochera = detalles.get('tieneCochera', '').lower() in ['sí', 'si', 'yes', 'true']
        observaciones = detalles.get('observaciones', '')

        # Insertar un registro por cada importe
        for importe in detalles.get('importes', []):
            tipo_operacion = importe.get('tipoOperacion', '')
            valor_importe = float(importe.get('importe', '0').replace(',', ''))
            moneda = importe.get('moneda', '')

            cursor.execute('''
                INSERT INTO operaciones_logistica (
                    id_registro, operador, cliente, direccion, franja_horaria, de_parte_de,
                    preguntar_por, tiene_cochera, tipo_operacion, importe, moneda, observaciones,
                    impasse_origen
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                id_registro, operador, cliente, direccion, franja_horaria, de_parte_de,
                preguntar_por, tiene_cochera, tipo_operacion, valor_importe, moneda,
                observaciones, impasse_origen
            ))

    conn.commit()
    print(f"Registros de logística insertados exitosamente con id_registro {id_registro}.")
