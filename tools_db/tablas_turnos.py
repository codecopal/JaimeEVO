import json

def crear_tabla_operaciones_turnos(conn):
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operaciones_turnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_registro INTEGER,
            cliente TEXT,
            sucursal TEXT,
            quien_va TEXT,
            dni TEXT,
            fecha TEXT,
            hora TEXT,
            tipo_operacion TEXT,
            importe_adicional REAL,
            moneda_adicional TEXT,
            cochera_patente TEXT,
            cochera_ubicacion TEXT,
            comisionista BOOLEAN,
            cliente_comisionista TEXT,
            cotizacion_comisionista REAL,
            observaciones TEXT
        )
    ''')
    conn.commit()
    print("Tabla 'operaciones_turnos' creada exitosamente.")

def insertar_operacion_turno(conn,  data_json, id_registro):
    cursor = conn.cursor()

    cliente = data_json.get('cliente', '')
    comanda = data_json.get('comanda', [])[0]
    detalles = comanda.get('detalles', {})

    sucursal = detalles.get('sucursal', '')
    quien_va = detalles.get('quienVa', '')
    dni = detalles.get('dni', '')
    fecha = detalles.get('fecha', '')
    hora = detalles.get('hora', '')

    cochera_patente = detalles.get('cochera', {}).get('patente', '')
    cochera_ubicacion = detalles.get('cochera', {}).get('ubicacion', '')

    comisionista = detalles.get('comisionista', 'off') == 'on'
    cliente_comisionista = detalles.get('clienteComisionista', '')
    cotizacion_comisionista = float(detalles.get('cotizacionComisionista', '0').replace(',', ''))
    observaciones = detalles.get('observaciones', '')

    # Recorrer la lista de importes adicionales e insertar un registro por cada uno
    for importe_adicional in detalles.get('importesAdicionales', []):
        tipo_operacion = importe_adicional.get('tipoOperacion', '')
        importe = float(importe_adicional.get('importe', '0').replace(',', ''))
        moneda = importe_adicional.get('moneda', '')

        cursor.execute('''
            INSERT INTO operaciones_turnos (
                id_registro,cliente, sucursal, quien_va, dni, fecha, hora, tipo_operacion, importe_adicional,
                moneda_adicional, cochera_patente, cochera_ubicacion, comisionista, cliente_comisionista,
                cotizacion_comisionista, observaciones
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            id_registro,cliente, sucursal, quien_va, dni, fecha, hora, tipo_operacion, importe,
            moneda, cochera_patente, cochera_ubicacion, comisionista, cliente_comisionista,
            cotizacion_comisionista, observaciones
        ))

    # Confirmar los cambios
    conn.commit()
    print(f"Registros de turno insertados exitosamente para {len(detalles.get('importesAdicionales', []))} importes adicionales.")

def contar_turnos_por_sede_y_horario(conn):
    cursor = conn.cursor()

    # Contar turnos únicos agrupados por sede y horario
    cursor.execute('''
        SELECT sucursal, hora, COUNT(DISTINCT cliente || fecha || hora) AS cantidad_turnos
        FROM operaciones_turnos
        GROUP BY sucursal, hora
        ORDER BY sucursal, hora
    ''')

    resultados = cursor.fetchall()
    return resultados

def generar_json_turnos_por_sede(resultados):
    # Convertir los resultados a un formato JSON
    turnos_por_sede = {}
    for sucursal, hora, cantidad in resultados:
        if sucursal not in turnos_por_sede:
            turnos_por_sede[sucursal] = []
        turnos_por_sede[sucursal].append({
            "hora": hora,
            "cantidad_turnos": cantidad
        })
    return json.dumps(turnos_por_sede, indent=4)

"""
#resultados = contar_turnos_por_sede_y_horario(conn)  # Ejecuta la función en la base de datos
json_turnos = generar_json_turnos_por_sede(resultados)

# Imprimir el JSON generado
print(json_turnos)
"""