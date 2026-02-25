def crear_tabla_transferencia_pp(conn):
    cursor = conn.cursor()

    # Crear la tabla para PP - TRANSFERENCIA
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_transferencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            tipo_operacion TEXT,
            importe REAL,
            moneda TEXT,
            condicion_proveedor TEXT,
            importe_proveedor REAL,
            moneda_proveedor TEXT,
            condicion_cliente TEXT,
            importe_cliente REAL,
            moneda_cliente TEXT,
            beneficiario TEXT,
            ordenante TEXT,
            destino TEXT,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observaciones TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_transferencia' creada exitosamente.")

def insertar_operacion_transferencia_pp(conn, data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        tipo_operacion = detalles.get('tipoOperacion', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda = detalles.get('moneda', '')
        condicion_proveedor = detalles.get('condicionProveedor', '')
        importe_proveedor = float(detalles.get('importeProveedor', '0').replace(',', ''))
        moneda_proveedor = detalles.get('monedaProveedor', '')
        condicion_cliente = detalles.get('condicionCliente', '')
        importe_cliente = float(detalles.get('importeCliente', '0').replace(',', ''))
        moneda_cliente = detalles.get('monedaCliente', '')
        beneficiario = detalles.get('beneficiario', '')
        ordenante = detalles.get('ordenante', '')
        destino = detalles.get('destino', '')
        comisionista = detalles.get('comisionista', 'off') == 'on'
        cliente_comisionista = detalles.get('clienteComisionista', '')
        cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
        diferencia_mercado = float(detalles.get('diferenciaMercado', '0').replace(',', ''))
        semaforo = detalles.get('semaforo', '')
        observaciones = detalles.get('observaciones', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_transferencia (
                id_registro,operador, cliente, tipo_operacion, importe, moneda, condicion_proveedor,
                importe_proveedor, moneda_proveedor, condicion_cliente, importe_cliente,
                moneda_cliente, beneficiario, ordenante, destino, comisionista,
                cliente_comisionista, cotizacion_comisionista, diferencia_mercado,
                semaforo, observaciones
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro, operador, cliente, tipo_operacion, importe, moneda, condicion_proveedor,
            importe_proveedor, moneda_proveedor, condicion_cliente, importe_cliente,
            moneda_cliente, beneficiario, ordenante, destino, comisionista,
            cliente_comisionista, cotizacion_comisionista, diferencia_mercado,
            semaforo, observaciones
        ))

    conn.commit()
    print("Registro de 'PP - TRANSFERENCIA' insertado exitosamente.")
