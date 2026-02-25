def crear_tablas_cripto(conn):
    cursor = conn.cursor()

    # Tabla para operaciones de compra
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_compra_cripto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            cliente TEXT,
            importe REAL,
            moneda_a TEXT,
            cantidad REAL,
            moneda_b TEXT,
            comision REAL,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observacion TEXT,
            wallet TEXT,
            impasse_origen TEXT
        )
    ''')

    # Tabla para operaciones de venta
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_venta_cripto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            operador TEXT,
            cliente TEXT,
            importe REAL,
            moneda_a TEXT,
            cantidad REAL,
            moneda_b TEXT,
            comision REAL,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            diferencia_mercado REAL,
            semaforo TEXT,
            observacion TEXT,
            wallet TEXT,
            impasse_origen TEXT
        )
    ''')

    conn.commit()
    print("Tablas 'operaciones_compra_cripto' y 'operaciones_venta_cripto' creadas exitosamente.")

def insertar_operacion_cripto(conn,  data_json, id_registro):
    cursor = conn.cursor()

    operador = id_registro.get('operador', '')
    cliente = id_registro.get('cliente', '')
    impasse_origen = id_registro.get('impasse', {}).get('origen', '')

    for comanda in id_registro.get('comanda', []):
        detalles = comanda.get('detalles', {})

        tipo_operacion = detalles.get('tipo', '')
        importe = float(detalles.get('importe', '0').replace(',', ''))
        moneda_a = detalles.get('monedaA', '')
        cantidad = float(detalles.get('cantidad', '0').replace(',', ''))
        moneda_b = detalles.get('monedaB', '')
        comision = float(detalles.get('comision', '0').replace(',', ''))
        comisionista = detalles.get('comisionista', 'off') == 'on'
        cliente_comisionista = detalles.get('clienteComisionista', '')
        cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
        diferencia_mercado = float(detalles.get('diferenciaMercado', '0').replace(',', ''))
        semaforo = detalles.get('btnSemaforo', '')
        observacion = detalles.get('observacion', '')
        wallet = detalles.get('wallet', '')

        # Insertar en la tabla correspondiente
        if tipo_operacion == "COMPRA":
            cursor.execute('''
                INSERT INTO operaciones_compra_cripto (
                    operador, cliente, importe, moneda_a, cantidad, moneda_b, comision,
                    comisionista, cliente_comisionista, cotizacion_comisionista,
                    diferencia_mercado, semaforo, observacion, wallet, impasse_origen
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                operador, cliente, importe, moneda_a, cantidad, moneda_b, comision,
                comisionista, cliente_comisionista, cotizacion_comisionista,
                diferencia_mercado, semaforo, observacion, wallet, impasse_origen
            ))
            operacion_id = cursor.lastrowid

        elif tipo_operacion == "VENTA":
            cursor.execute('''
                INSERT INTO operaciones_venta_cripto (
                    id_registro,operador, cliente, importe, moneda_a, cantidad, moneda_b, comision,
                    comisionista, cliente_comisionista, cotizacion_comisionista,
                    diferencia_mercado, semaforo, observacion, wallet, impasse_origen
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                id_registro, operador, cliente, importe, moneda_a, cantidad, moneda_b, comision,
                comisionista, cliente_comisionista, cotizacion_comisionista,
                diferencia_mercado, semaforo, observacion, wallet, impasse_origen
            ))
            operacion_id = cursor.lastrowid


    conn.commit()
    print(f"Operación(es) de tipo '{tipo_operacion}' insertada(s) exitosamente.")
