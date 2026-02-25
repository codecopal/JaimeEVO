import sqlite3

def crear_tabla_registro_cambio(conn):
    # Conectar a la base de datos (crea la base de datos si no existe)
    cursor = conn.cursor()
    
    # Crear la tabla registro_cambio con la nueva columna id_registro
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registro_cambio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            cliente TEXT,
            operacion TEXT,
            importe TEXT,
            archivos TEXT,
            btn_compra TEXT,
            btn_venta BOOLEAN,
            moneda1 TEXT,
            cotizacion REAL,
            cantidad REAL,
            moneda2 TEXT,
            com BOOLEAN,
            sugerencia_comisionista TEXT,
            cotizacion_comisionista REAL,
            ingreso_dif_mercado TEXT,
            semaforo_rojo BOOLEAN,
            semaforo_amarillo BOOLEAN,
            semaforo_verde TEXT,
            observaciones TEXT
        )
    ''')
    
    # Confirmar los cambios
    conn.commit()
    
    print("Tabla 'registro_cambio' creada exitosamente.")

def insertar_registro_cambio(conn,id_registro, registro):
    # Conectar a la base de datos
    cursor = conn.cursor()

    # Extraer datos del registro
    cliente = registro.get('cliente', '')
    comanda = registro.get('comanda', [])[0]  # Tomamos el primer elemento de la lista 'comanda'
    operacion = comanda.get('operacion', '')
    detalles = comanda.get('detalles', {})

    importe_valor = detalles.get('importe', '')
    archivos = ""
    btn_compra = detalles.get('btnCompraCambio', '')
    btn_venta = detalles.get('btnVentaCambio', 'off') == 'on'
    moneda1 = detalles.get('moneda1_', '')
    cotizacion = float(detalles.get('cotizacion', '0').replace(',', ''))
    # cantidad = float(detalles.get('cantidad', '0').replace(',', ''))
    cantidad_str = detalles.get('cantidad', '0')  # Obtener la cantidad como string
    cantidad_limpiada = cantidad_str.replace('.', '').replace(',', '.')  # Ajustar formato
    cantidad = float(cantidad_limpiada)  # Convertir a número flotante

    moneda2 = detalles.get('moneda2_', '')
    com = detalles.get('com', False)
    sugerencia_comisionista = detalles.get('sugerenciaClienteComisionistacom', '')
    cotizacion_comisionista = float(detalles.get('cotizacionComisionistacom', '0').replace(',', ''))
    ingreso_dif_mercado = detalles.get('IngresoDifMercado', '')
    semaforo_rojo = detalles.get('semaforoRojo', 'off') == 'on'
    semaforo_amarillo = detalles.get('semaforoAmarillo', 'off') == 'on'
    semaforo_verde = detalles.get('semaforoVerde', '')
    observaciones = detalles.get('observacionesGral', '')

    # Insertar los datos en la tabla, incluyendo id_registro
    cursor.execute('''
        INSERT INTO registro_cambio (
            id_registro, cliente, operacion, importe, archivos, btn_compra, btn_venta, moneda1,
            cotizacion, cantidad, moneda2, com, sugerencia_comisionista, cotizacion_comisionista,
            ingreso_dif_mercado, semaforo_rojo, semaforo_amarillo, semaforo_verde, observaciones
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        id_registro, cliente, operacion, importe_valor, archivos, btn_compra, btn_venta, moneda1,
        cotizacion, cantidad, moneda2, com, sugerencia_comisionista, cotizacion_comisionista,
        ingreso_dif_mercado, semaforo_rojo, semaforo_amarillo, semaforo_verde, observaciones
    ))
    
    # Confirmar los cambios
    conn.commit()
    
    print("Registro insertado exitosamente.")
