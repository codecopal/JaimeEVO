def crear_tabla_transferencia_internacional(conn):
    cursor = conn.cursor()

    # Crear la tabla para TRANSFERENCIA INTERNACIONAL
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_transferencia_internacional (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            tipo_operacion TEXT,
            importe REAL,
            moneda TEXT,
            comision REAL,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observaciones TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_transferencia_internacional' creada exitosamente.")


def insertar_operacion_transferencia_internacional(conn, data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        tipo_operacion = detalles.get('tipoOperacion', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda = detalles.get('moneda', '')
        comision = float(detalles.get('comision', '0').replace(',', ''))
        comisionista = detalles.get('comisionista', 'off') == 'on'
        cliente_comisionista = detalles.get('clienteComisionista', '')
        cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
        diferencia_mercado = float(detalles.get('diferenciaMercado', '0').replace(',', ''))
        semaforo = detalles.get('semaforo', '')
        observaciones = detalles.get('observaciones', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_transferencia_internacional (
                id_registro,operador, cliente, tipo_operacion, importe, moneda, comision,
                comisionista, cliente_comisionista, cotizacion_comisionista,
                diferencia_mercado, semaforo, observaciones
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro, operador, cliente, tipo_operacion, importe, moneda, comision,
            comisionista, cliente_comisionista, cotizacion_comisionista,
            diferencia_mercado, semaforo, observaciones
        ))

    conn.commit()
    print("Registro de 'TRANSFERENCIA INTERNACIONAL' insertado exitosamente.")
