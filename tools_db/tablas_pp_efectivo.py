def crear_tabla_efectivo_pp(conn):
    cursor = conn.cursor()

    # Crear la tabla para PP - EFECTIVO
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_efectivo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            proveedor TEXT,
            tipo_operacion TEXT,
            importe REAL,
            moneda TEXT,
            condicion_proveedor TEXT,
            importe_proveedor REAL,
            moneda_proveedor TEXT,
            condicion_cliente TEXT,
            importe_cliente REAL,
            moneda_cliente TEXT,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observaciones TEXT,
            impasse_origen TEXT
        )
    ''')

    conn.commit()
    print("Tabla 'operaciones_efectivo' creada exitosamente.")

def insertar_operacion_efectivo_pp(conn,  data_json, id_registro):
    cursor = conn.cursor()

    operador = data_json.get('operador', '')
    cliente = data_json.get('cliente', '')
    impasse_origen = data_json.get('impasse', {}).get('origen', '')

    for comanda in data_json.get('comanda', []):
        detalles = comanda.get('detalles', {})

        proveedor = detalles.get('proveedor', '')
        tipo_operacion = detalles.get('tipoOperacion', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda = detalles.get('moneda', '')
        condicion_proveedor = detalles.get('condicionProveedor', '')
        importe_proveedor = float(detalles.get('importeProveedor', '0').replace(',', ''))
        moneda_proveedor = detalles.get('monedaProveedor', '')
        condicion_cliente = detalles.get('condicionCliente', '')
        importe_cliente = float(detalles.get('importeCliente', '0').replace(',', ''))
        moneda_cliente = detalles.get('monedaCliente', '')
        comisionista = detalles.get('comisionista', 'off') == 'on'
        cliente_comisionista = detalles.get('clienteComisionista', '')
        cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
        diferencia_mercado = float(detalles.get('diferenciaMercado', '0').replace(',', ''))
        semaforo = detalles.get('semaforo', '')
        observaciones = detalles.get('observaciones', '')

        # Insertar el registro en la tabla
        cursor.execute('''
            INSERT INTO operaciones_efectivo (
                id_registro, operador, cliente, proveedor, tipo_operacion, importe, moneda,
                condicion_proveedor, importe_proveedor, moneda_proveedor,
                condicion_cliente, importe_cliente, moneda_cliente, comisionista,
                cliente_comisionista, cotizacion_comisionista, diferencia_mercado,
                semaforo, observaciones, impasse_origen
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro, operador, cliente, proveedor, tipo_operacion, importe, moneda,
            condicion_proveedor, importe_proveedor, moneda_proveedor,
            condicion_cliente, importe_cliente, moneda_cliente, comisionista,
            cliente_comisionista, cotizacion_comisionista, diferencia_mercado,
            semaforo, observaciones, impasse_origen
        ))

    conn.commit()
    print("Registro de 'PP - EFECTIVO' insertado exitosamente.")
