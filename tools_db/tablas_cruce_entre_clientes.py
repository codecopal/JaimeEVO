def crear_tabla_cruce_clientes(conn):
    cursor = conn.cursor()

    # Crear la tabla para PP CRUCE ENTRE CLIENTES
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_cruce_clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            importe REAL,
            moneda TEXT,
            tipo_acredita TEXT,
            acredita TEXT,
            comision_a REAL,
            tipo_debita TEXT,
            debita TEXT,
            comision_b REAL,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observaciones TEXT,
            impasse_origen TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_cruce_clientes' creada exitosamente.")

def insertar_cruce_clientes(conn,  data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')
    impasse_origen = data_json.get('impasse', {}).get('origen', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda = detalles.get('moneda', '')
        tipo_acredita = detalles.get('tipoAcredita', '')
        acredita = detalles.get('acredita', '')
        comision_a = float(detalles.get('comisionA', '0').replace(',', ''))
        tipo_debita = detalles.get('tipoDebita', '')
        debita = detalles.get('debita', '')
        comision_b = float(detalles.get('comisionB', '0').replace(',', ''))
        cliente_comisionista = detalles.get('clienteComisionista', '')
        cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
        diferencia_mercado = float(detalles.get('diferenciaMercado', '0').replace(',', ''))
        semaforo = detalles.get('semaforo', '')
        observaciones = detalles.get('observaciones', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_cruce_clientes (
                id_registro,operador, cliente, importe, moneda, tipo_acredita, acredita, comision_a,
                tipo_debita, debita, comision_b, cliente_comisionista, cotizacion_comisionista,
                diferencia_mercado, semaforo, observaciones, impasse_origen
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro, operador, cliente, importe, moneda, tipo_acredita, acredita, comision_a,
            tipo_debita, debita, comision_b, cliente_comisionista, cotizacion_comisionista,
            diferencia_mercado, semaforo, observaciones, impasse_origen
        ))

    conn.commit()
    print("Registro de 'PP CRUCE ENTRE CLIENTES' insertado exitosamente.")
