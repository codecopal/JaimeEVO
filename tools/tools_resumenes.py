# Exportar variables comunes
from staging_routes.vars import *
from tools.tools_general import imprimir_comanda_desde_string


def generar_resumen(operador, cuenta_cliente, data_json):
    """
    Genera un resumen de cliente y operaciones basado en los datos del diccionario proporcionado.

    :param diccionario: Diccionario con los datos de las operaciones.
    :return: Cadena formateada con el resumen.
    """

    cliente = data_json.get("cliente", "N/A")
    comanda = data_json.get("comanda", [])

    resumen = ""

    for operacion in comanda:
        if operacion["operacion"] == "COMISION":
            resumen += generar_resumen_operacion_comision(
                operador, cuenta_cliente, operacion
            )  #

        if operacion["operacion"] == "CAMBIO":
            resumen += generar_resumen_operacion_cambio(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "CHEQUES":
            resumen += generar_resumen_operacion_cheques(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "TURNO":
            resumen += generar_resumen_operacion_turno(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "RETIRO INTERNO":
            resumen += generar_resumen_operacion_retiro_interno(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "LOGISTICA":
            resumen += generar_resumen_operacion_logistica(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "DEPOSITO BANCARIO":
            resumen += generar_resumen_operacion_deposito(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "CRIPTO":
            resumen += generar_resumen_operacion_cripto(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "TRANSFERENCIA NACIONAL":
            resumen += generar_resumen_operacion_transferencia_nacional(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "TRANSFERENCIA INTERNACIONAL":
            resumen += generar_resumen_operacion_transferencia_internacional(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "PP - DEPOSITO BANCARIO":
            resumen += generar_resumen_proveedor_deposita_efectivo(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "PP - CRUCE ENTRE CLIENTES":
            resumen += generar_resumen_operacion_cruce_entre_clientes(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "PP - EFECTIVO":
            resumen += generar_resumen_efectivo_proveedor(
                operador, cuenta_cliente, operacion
            )

        if operacion["operacion"] == "PP - TRANSFERENCIA":
            resumen += generar_resumen_operacion_transferencia_internacional_pp(
                operador, cuenta_cliente, operacion
            )

    # return f"* Operador: {operador}\n" + f"* Cuenta Cliente: {cliente}\n\n" + resumen
    return resumen


def generar_resumen_operacion_cambio(operador, cuenta_cliente, operacion):
    # Extraer los detalles del diccionario
    detalles = operacion["detalles"]
    titulo = operacion.get("operacion", {})

    tipo_operacion = detalles.get("tipo", "No especificado")
    importe = detalles.get("importe", "No especificado")
    monedaA = detalles.get("monedaA", "No especificado")
    cotizacion = detalles.get("cotizacion", "No especificado")
    cantidad = detalles.get("cantidad", "No especificado")
    monedaB = detalles.get("monedaB", "No especificado")
    cliente_comisionista = detalles.get("clienteComisionista", "No especificado")
    cotizacion_comisionista = detalles.get("cotizacionComisionista", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = detalles.get("observacion") or detalles.get("observaciones") or "NO"

    header = f"\n------ OPERACION {titulo.upper()}------\n"

    # Formato base del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"{header}"
        f"* Compramos: {monedaA} {importe}\n"
        f"* Cotizacion cliente: {cotizacion}\n"
        f"* Cantidad pago: {monedaB} {cantidad}\n"
        f"* Comisionista: {'SI' if comisionista == 'on' else 'NO'}\n"
    )

    # Agregar detalles de comisionista si corresponde
    if comisionista == "on":
        resumen += (
            f"* Cliente comisionista: {cliente_comisionista}\n"
            f"* Cotizacion comisionista: {cotizacion_comisionista}\n"
        )

    # Agregar observación al final
    resumen += f"* Observaciones: {observacion}\n"
    resumen += f"{comisionista(operacion)}"
    resumen += f"{semaforo(operacion)}"

    return resumen


def generar_resumen_operacion_cheques(operador, cliente, operacion):
    """
    {'operador': 'SISTEMAS', 'cliente': '2 - GILAD AZUL', 'comanda': [{'operacion': 'CHEQUES', 'detalles': {'tipo': 'VENTA', 'gestionPecho': 'GESTION', 'aldiaDiferido': 'AL DIA', 'comoPago': '', 'comoMePagan': 'PESOS', 'importe': '11.00', 'moneda': 'ARS', 'comision': '1.00 porcentaje ARS', 'dondeEsta': 'ESMERALDA', 'tasa': '% ARS', 'gasto': '% ARS', 'pagoCobro': 'PAGAMOS', 'comisionista': '', 'clienteComisionista': '', 'cotizacionComisionista': '  ', 'observaciones': 'Esta operacion es de prueba'}}], 'impasse': {'origen': 'SALDO_EN_CUENTA', 'detalle': '-'}, 'ID REGISTRO': 444, 'id_del_mensaje': 469, 'grupo_id': '-1002694280600'}
    """
    detalles = operacion.get("detalles", {})
    titulo = operacion.get("operacion", {})
    tipo = detalles.get("tipo", "No especificado")
    gestion_pecho = detalles.get("gestionPecho", "No especificado")
    importe = detalles.get("importe", "No especificado")
    moneda = detalles.get("moneda", "No especificado")
    comision = detalles.get("comision", "No especificado")
    pago_cobro = detalles.get("pagoCobro", "No especificado")
    donde_esta = detalles.get("dondeEsta", "No especificado")
    cliente_comisionista = detalles.get("clienteComisionista", "No especificado")
    cotizacion_comisionista = detalles.get("cotizacionComisionista", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = detalles.get("observaciones") or detalles.get("observacion") or "NO"
    aldiaDiferido = detalles.get("aldiaDiferido", "No especificado")
    # como_pago = detalles.get("comoPago") or None
    # como_me_pagan = detalles.get("comoMePagan") or None

    header = f"\n------ OPERACION {titulo.upper()}------\n"

    resumen = (
        f"* Operador: {operador}\n"
        f"* Cliente: {cliente}\n"
        # f"\n      \n"
        f"{header}"
        f"* Tipo: {tipo}\n"
        f"* Gestión/Pecho: {gestion_pecho}\n"
        f"* Cheque: {aldiaDiferido}\n"
        f"* Donde esta: {donde_esta}\n"
        f"* Importe: {moneda} {importe}\n"
    )

    # if como_pago:
    #     resumen += f"* Cómo pago: {como_pago}\n"
    # if como_me_pagan:
    #     resumen += f"* Cómo me pagan: {como_me_pagan}\n"

    resumen += (
        f"* Comisión: {comision}\n"
        # f"* Tasa: {tasa}\n"
        #f"* Pago/Cobro: {pago_cobro}\n"
    )

    # Agregar observación al final
    resumen += f"* Observaciones: {observacion}\n"
    resumen += f"{comisionista(operacion)}"
    resumen += f"{semaforo(operacion)}"

    return resumen


def generar_resumen_operacion_turno(operador, cuenta_cliente, operacion):
    """
    Genera un mensaje formateado basado en los datos del diccionario proporcionado.

    :param diccionario: Diccionario con los datos de la operación.
    :return: Cadena formateada.
    """

    detalles = operacion["detalles"]

    sucursal = detalles["sucursal"]
    quien_va = detalles["quienVa"]
    dni = detalles["dni"]
    fecha = detalles["fecha"]
    hora = detalles["hora"]
    importes = detalles["importes"]

    trae_items = [
        f"{i.get('importe', 'nada')} {i.get('moneda', 'N/A')}"
        + (" en cheques" if i.get("cheques") else "")
        for i in importes
        if i["tipoOperacion"] == "TRAE"
    ]
    retira_items = [
        f"{i.get('importe', 'nada')} {i.get('moneda', 'N/A')}"
        + (" en cheques" if i.get("cheques") else "")
        for i in importes
        if i["tipoOperacion"] == "RETIRA"
    ]

    trae = "\n".join(trae_items) if trae_items else "Nada"
    retira = "\n".join(retira_items) if retira_items else "Nada"

    cochera = detalles.get("cochera", {})
    # print(f":::::::::::::>{cochera}")
    if cochera is None or cochera == {} or cochera == "":
        patente = "-"
        ubicacion = "-"
    else:
        patente = cochera.get("patente", "N/A")
        ubicacion = cochera.get("ubicacion", "N/A")

    comisionista = detalles.get("comisionista", "N/A")
    cliente_comisionista = detalles.get("clienteComisionista", "N/A")
    cotizacion = detalles.get("cotizacionComisionista", "N/A")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = detalles.get("observaciones") or detalles.get("observacion") or "N/A"

    # Creación del mensaje
    # mensaje = (
    #     f"* Operador: {operador} \n"
    #     f"* Cuenta Cliente: {cuenta_cliente} \n\n"
    #     f"-------OPERACION TURNO {sucursal.upper()}-------\n\n"
    #     f"* Quien viene: {quien_va} {dni}\n"
    #     f"* Fecha y hora: {fecha} {hora}\n"
    #     f"* Trae: {trae if "nada" not in trae else "Nada\n"}"
    #     f"* Retira: {retira if "nada" not in retira else "Nada\n"}"
    #     f"* Cochera: Patente {patente} - Ubicación {ubicacion}\n"
    #     f"* Observaciones: {observaciones}\n"
    # )
    mensaje = (
        f"* Operador: {operador} \n"
        f"* Cuenta Cliente: {cuenta_cliente} \n\n"
        f"-------OPERACION TURNO {sucursal.upper()}-------\n\n"
        f"* Quien viene: {quien_va} {dni}\n"
        f"* Fecha y hora: {fecha} {hora}\n"
        f"* Trae: {trae}\n"
        f"* Retira: {retira}\n"
        f"* Cochera: Patente {patente} - Ubicación {ubicacion}\n"
        f"* Observaciones: {observaciones}\n"
    )

    return mensaje


def generar_resumen_lista_entrada(operador, cuenta_cliente, operacion):
    """
    Genera un mensaje formateado basado en los datos del diccionario proporcionado.

    :param diccionario: Diccionario con los datos de la operación.
    :return: Cadena formateada.
    """
    detalles = operacion.get("detalles", {})

    sucursal = detalles.get("sucursal", "N/A")
    quien_va = detalles.get("quienVa", "N/A")
    dni = detalles.get("dni", "N/A")
    fecha = detalles.get("fecha", "N/A")
    hora = detalles.get("hora", "N/A")
    importes = detalles.get("importesAdicionales", [])

    trae_items = [
        f"* Trae: {i.get('importe', 'N/A')} {i.get('moneda', 'N/A')}\n"
        for i in importes
        if i["tipoOperacion"] == "TRAE"
    ]
    retira_items = [
        f"* Retira: {i.get('importe', 'N/A')} {i.get('moneda', 'N/A')}\n"
        for i in importes
        if i["tipoOperacion"] == "RETIRA"
    ]
    importe_linea = "".join(trae_items + retira_items)

    cochera = detalles.get("cochera", {})
    if cochera is None or cochera == {} or cochera == "":
        patente = "-"
        ubicacion = "-"
    else:
        patente = cochera.get("patente", "N/A")
        ubicacion = cochera.get("ubicacion", "N/A")

    comisionista = detalles.get("comisionista", "N/A")
    cliente_comisionista = detalles.get("clienteComisionista", "N/A")
    cotizacion = detalles.get("cotizacionComisionista", "N/A")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = detalles.get("observaciones") or detalles.get("observacion") or "N/A"

    # Creación del mensaje
    mensaje = (
        f"-------OPERACION TURNO {sucursal.upper()}-------\n\n"
        f"* Quien viene: {quien_va} {dni}\n"
        f"* Fecha y hora: {fecha} {hora}\n"
        f"* Observaciones: {observaciones}\n"
        f"* Cochera: Patente {patente} - Ubicación {ubicacion}\n\n"
    )

    return mensaje


def generar_resumen_operacion_deposito(operador, cliente, operacion):

    # Extraer los detalles del diccionario
    detalles = operacion.get("detalles", {})
    titulo = operacion.get("operacion", {})

    tipo_operacion = detalles.get("tipoOperacion", "No especificado")
    importe = detalles.get("importe", "No especificado")
    moneda = detalles.get("moneda", "No especificado")
    comision = detalles.get("comision", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = detalles.get("observaciones") or detalles.get("observacion") or "NO"
    header = f"\n------ OPERACION {titulo.upper()}------\n"
    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cliente: {cliente}\n\n"
        f"{header}"
        f"* Tipo: {tipo_operacion}\n"
        f"* Importe: {moneda} {importe}\n"
        f"* Comisión: {comision}\n"
    )
    # Agregar observación al final
    resumen += f"* Observaciones: {observaciones}\n"
    resumen += f"{comisionista(operacion)}"
    resumen += f"{semaforo(operacion)}"

    return resumen


def generar_resumen_operacion_retiro_interno(operador, cuenta_cliente, operacion):

    # Extraer los detalles del diccionario
    titulo = operacion.get("operacion", {})

    tipo_operacion = operacion.get("operacion", "No especificado")
    tipo_detalles = operacion["detalles"].get("tipo", "No especificado")
    importe = operacion["detalles"].get("importe", "No especificado")
    monedaA = operacion["detalles"].get("monedaA", "No especificado")
    sede = operacion["detalles"].get("sede", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Operacion: {tipo_detalles} {importe} {monedaA}\n"
        f"* Sede: {sede}\n"
        f"* Observaciones: {observacion}\n"
    )

    return resumen


def generar_resumen_operacion_transferencia_nacional(
    operador, cuenta_cliente, operacion):

    # Extraer los detalles del diccionario
    titulo = operacion.get("operacion", {})

    tipo_operacion = operacion.get("operacion", "No especificado")
    tipo_detalles = operacion["detalles"].get("tipo", "No especificado")
    importe = operacion["detalles"].get("importe", "No especificado")
    monedaA = operacion["detalles"].get("monedaA", "No especificado")
    comision = operacion["detalles"].get("comision", "No especificado")
    comision_fija = operacion["detalles"].get("comisionFija", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Tipo: {tipo_detalles}\n"
        f"* Importe: {importe} {monedaA}\n"
        f"* Comision: {comision}\n"
        f"* Comision Fija: {comision_fija}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_resumen_operacion_transferencia_internacional(
    operador, cuenta_cliente, operacion):

    # Extraer los detalles del diccionario
    titulo = operacion.get("operacion", {})

    tipo_detalles = operacion["detalles"].get("tipoOperacion", "No especificado")
    tipo_operacion = f"{operacion.get('operacion', 'No especificado')} ({operacion["detalles"]["tipoOperacion"]})"
    origenFondos = operacion["detalles"].get("origenFondos", "No especificado")
    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")
    comision = operacion["detalles"].get("comision", "No especificado")
    cobramosPagamos = operacion["detalles"].get("cobramosPagamos", "No especificado")
    ordenante = operacion["detalles"].get("ordenante", "No especificado")
    beneficiario = operacion["detalles"].get("beneficiario", "No especificado")
    destino = operacion["detalles"].get("destino", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    if tipo_detalles == "RECIBO":
        # Formato del resumen
        resumen = (
            f"* Operador: {operador}\n"
            f"* Cuenta Cliente: {cuenta_cliente}\n\n"
            f"------OPERACION {titulo.upper()}------\n\n"
            f"* Origen Fondos: {origenFondos}\n"
            f"* Importe: {importe} {moneda}\n"
            f"* Comision: {cobramosPagamos} {comision}\n"
            # f"* Comision Fija: {comision_fija}\n"
            f"* Beneficiario: {beneficiario}\n"
            f"* Destino: {destino}\n"
            f"* Observaciones: {observacion}\n"
            f"{comisionista(operacion)}"
            f"{semaforo(operacion)}"
        )
    else:
        # Formato del resumen
        resumen = (
            f"* Operador: {operador}\n"
            f"* Cuenta Cliente: {cuenta_cliente}\n\n"
            f"------OPERACION {titulo.upper()}------\n\n"
            f"* Origen Fondos: {origenFondos}\n"
            f"* Importe: {importe} {moneda}\n"
            f"* Comision: {cobramosPagamos} {comision}\n"
            # f"* Comision Fija: {comision_fija}\n"
            f"* Ordenante: {ordenante}\n"
            f"* Observaciones: {observacion}\n"
            f"{comisionista(operacion)}"
            f"{semaforo(operacion)}"
        )

    return resumen


def generar_resumen_operacion_transferencia_internacional_pp(
    operador, cuenta_cliente, operacion):

    # Extraer los detalles del diccionario
    titulo = operacion.get("operacion", {})

    tipo_operacion = operacion.get("operacion", "No especificado")

    tipo_detalles = operacion["detalles"].get("tipoOperacion", "No especificado")

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    condicionCliente = operacion["detalles"].get("condicionCliente", "No especificado")
    importeCliente = operacion["detalles"].get(
        "importeCliente", "No especificado"
    )  # comision cliente
    monedaCliente = operacion["detalles"].get("cobramosPagamos", "No especificado")

    condicionProveedor = operacion["detalles"].get(
        "condicionProveedor", "No especificado"
    )
    importeProveedor = operacion["detalles"].get("importeProveedor", "No especificado")
    monedaProveedor = operacion["detalles"].get("monedaProveedor", "No especificado")

    ordenante = operacion["detalles"].get("ordenante", "No especificado")
    beneficiario = operacion["detalles"].get("beneficiario", "No especificado")
    destino = operacion["detalles"].get("destino", "No especificado")

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Tipo: {tipo_detalles}\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Comision Cliente: {condicionCliente} {importeCliente} {monedaCliente}\n"
        f"* Comision Proveedor: {condicionProveedor} {importeProveedor} {monedaProveedor}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_resumen_operacion_efectivo_pp(operador, cuenta_cliente, operacion):

    # Extraer los detalles del diccionario
    titulo = operacion.get("operacion", {})

    tipo_operacion = operacion.get("operacion", "No especificado")

    tipo_detalles = operacion["detalles"].get("tipoOperacion", "No especificado")

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    condicionCliente = operacion["detalles"].get("condicionCliente", "No especificado")
    importeCliente = operacion["detalles"].get(
        "importeCliente", "No especificado"
    )  # comision cliente
    monedaCliente = operacion["detalles"].get("cobramosPagamos", "No especificado")

    condicionProveedor = operacion["detalles"].get(
        "condicionProveedor", "No especificado"
    )
    importeProveedor = operacion["detalles"].get("importeProveedor", "No especificado")
    monedaProveedor = operacion["detalles"].get("monedaProveedor", "No especificado")

    ordenante = operacion["detalles"].get("ordenante", "No especificado")
    beneficiario = operacion["detalles"].get("beneficiario", "No especificado")
    destino = operacion["detalles"].get("destino", "No especificado")

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Tipo: {tipo_detalles}\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Comision Cliente: {condicionCliente} {importeCliente} {monedaCliente}\n"
        f"* Comision Proveedor: {condicionProveedor} {importeProveedor} {monedaProveedor}\n"
        f"* {'Ordenante' if tipo_detalles == 'ENVIO' else 'Beneficiario'}: {ordenante if tipo_detalles == 'ENVIO' else beneficiario}\n"
        f"* Destino: {destino}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_resumen_operacion_cruce_entre_clientes(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = operacion.get("operacion", "No especificado")

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    tipoAcredita = operacion["detalles"].get("tipoAcredita", "No especificado")
    acredita = operacion["detalles"].get(
        "acredita", "No especificado"
    )  # comision cliente
    comisionA = operacion["detalles"].get("comisionA", "No especificado")

    tipoDebita = operacion["detalles"].get("tipoDebita", "No especificado")
    debita = operacion["detalles"].get("debita", "No especificado")  # comision cliente
    comisionB = operacion["detalles"].get("comisionB", "No especificado")

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        # f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Cliente que Paga: {acredita}\n"
        f"* Comision A: {tipoAcredita} {comisionA}\n"
        f"* Cliente que Cobra: {debita}\n"
        f"* Comision B: {tipoDebita} {comisionB}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_resumen_operacion_logistica(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = operacion.get("operacion", "No especificado")

    direccion = operacion["detalles"].get("direccion", "No especificado")
    franjaHorario = operacion["detalles"].get("franjaHoraria", "No especificado")

    deParteDe = operacion["detalles"].get("deParteDe", "No especificado")
    preguntarPor = operacion["detalles"].get(
        "preguntarPor", "No especificado"
    )  # comision cliente
    tieneCochera = operacion["detalles"].get("tieneCochera", "No especificado")

    importes = " + ".join(
        [
            f"{item['tipoOperacion']} {item['importe']} {item['moneda']}"
            for item in operacion["detalles"]["importes"]
        ]
    )

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = operacion["detalles"].get("observaciones") or operacion["detalles"].get("observacion") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Direccion: {direccion}\n"
        f"* Franja Horaria: {franjaHorario}\n"
        f"* Importes: {importes}\n"
        f"* De parte de: {deParteDe}\n"
        f"* Preguntar por: {preguntarPor}\n"
        f"* Cochera: {tieneCochera}\n"
        f"{comisionista(operacion)}"
        f"* Observaciones: {observaciones}\n"
    )

    return resumen


def generar_resumen_operacion_cripto(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = operacion.get("operacion", "No especificado")

    tipo_detalles = operacion["detalles"].get("tipo", "No especificado")
    importe = operacion["detalles"].get("importe", "No especificado")
    monedaA = operacion["detalles"].get("monedaA", "No especificado")
    cantidad = operacion["detalles"].get(
        "cantidad", "No especificado"
    )  # comision cliente
    monedaB = operacion["detalles"].get("monedaB", "No especificado")

    comision = operacion["detalles"].get("comision", "No especificado")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = operacion["detalles"].get("observaciones") or operacion["detalles"].get("observacion") or "NO"

    wallet = operacion["detalles"].get("wallet", "NO especificado")

    if tipo_detalles == "COMPRA":
        # Formato del resumen
        resumen = (
            f"* Operador: {operador}\n"
            f"* Cuenta Cliente: {cuenta_cliente}\n\n"
            f"------OPERACION {titulo.upper()}------\n\n"
            f"* Tipo: {tipo_detalles}\n"
            f"* Cripto: {importe} {monedaA} \n"
            f"* Fiat: {cantidad} {monedaB}\n"
            f"* Wallet: {wallet}\n"
            f"* Comision: {comision}\n"
            f"* Observaciones: {observaciones}\n"
            f"{comisionista(operacion)}"
            f"{semaforo(operacion)}"
        )
    else:
        resumen = (
            f"* Operador: {operador}\n"
            f"* Cuenta Cliente: {cuenta_cliente}\n\n"
            f"------OPERACION {titulo.upper()}------\n\n"
            f"* Tipo: {tipo_detalles}\n"
            f"* Cripto: {importe} {monedaA} \n"
            f"* Fiat: {cantidad} {monedaB}\n"
            f"* Comision: {comision}\n"
            f"* Wallet: {wallet}\n"
            f"* Observaciones: {observaciones}\n"
            f"{comisionista(operacion)}"
            f"{semaforo(operacion)}"
        )

    return resumen


def generar_instruccion_proveedor_deposita_efectivo(operacion):
    titulo = operacion.get("operacion", {})

    importe = operacion["importe"]
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = operacion.get("observaciones") or operacion.get("observacion") or "N/A"
    banco = operacion["banco"]

    texto_salida = f"Depositar:\n\n"
    texto_salida += f"* Importe: {importe}\n"
    texto_salida += f"* Banco: {banco}\n"
    texto_salida += f"* Observaciones: {observaciones}\n"

    return texto_salida


def generar_resumen_proveedor_deposita_efectivo(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = operacion.get("operacion", "No especificado")

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    proveedor = operacion["detalles"].get("proveedor", "No especificado")
    comision_proveedor = f"{operacion['detalles']["condicionProveedor"]} {operacion['detalles']["importeProveedor"]} {operacion['detalles']["monedaProveedor"]}"

    comision_cliente = f"{operacion['detalles']["condicionCliente"]} {operacion['detalles']["importeCliente"]} {operacion['detalles']["monedaCliente"]}"

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Proveedor: {proveedor}\n"
        f"* Comision Proveedor: {comision_proveedor}\n"
        f"* Comision Cliente: {comision_cliente}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_instruccion_efectivo_proveedor(operacion):
    titulo = operacion.get("operacion", {})

    tipoOperacion = operacion["tipoOperacion"]
    quien_va = operacion["quienVa"]
    importe = operacion["importe"] + " " + operacion["moneda"]
    horario = operacion["hora"]

    texto_salida = f"{"Pagar a" if tipoOperacion != "COBRO" else "Recibimos de "}\n-----------------------\n"
    texto_salida += f"* Quien va: {quien_va}\n"
    texto_salida += f"* Importe: {importe}\n"
    texto_salida += f"* Horario: {horario}\n"

    return texto_salida


def generar_resumen_efectivo_proveedor(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    if operacion["detalles"]["tipoOperacion"] == "PAGO":
        tipo_operacion = "PAGO EFECTIVO X PROVEEDOR"
    else:
        tipo_operacion = "COBRO EFECTIVO X PROVEEDOR"

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    proveedor = operacion["detalles"].get("proveedor", "No especificado")
    comision_proveedor = f"{operacion['detalles']["condicionProveedor"]} {operacion['detalles']["importeProveedor"]} {operacion['detalles']["monedaProveedor"]}"

    comision_cliente = f"{operacion['detalles']["condicionCliente"]} {operacion['detalles']["importeCliente"]} {operacion['detalles']["monedaCliente"]}"

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Proveedor: {proveedor}\n"
        f"* Comision Proveedor: {comision_proveedor}\n"
        f"* Comision Cliente: {comision_cliente}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )
    return resumen


def generar_instruccion_envio_proveedor(operacion):
    titulo = operacion.get("operacion", {})

    beneficiario = operacion["beneficiario"]
    importe = operacion["importe"]
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = operacion.get("observaciones") or operacion.get("observacion") or "N/A"

    texto_salida = f"Transferencia {beneficiario}\n-----------------------------\n"
    texto_salida += f"* Beneficiario: {beneficiario}\n"
    texto_salida += f"* Importe: {importe}\n"
    texto_salida += f"* Observaciones: {observaciones}\n"

    return texto_salida


def generar_resumen_envio_proveedor(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = (
        operacion["detalles"]["tipoOperacion"] + " INTERNACIONAL X PROVEEDOR"
    )
    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    proveedor = operacion["detalles"].get("proveedor", "No especificado")
    comision_proveedor = f"{operacion['detalles']["condicionProveedor"]} {operacion['detalles']["importeProveedor"]} {operacion['detalles']["monedaProveedor"]}"

    comision_cliente = f"{operacion['detalles']["condicionCliente"]} {operacion['detalles']["importeCliente"]} {operacion['detalles']["monedaCliente"]}"

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Importe: {importe} {moneda}\n"
        f"* Proveedor: {proveedor}\n"
        f"* Comision Proveedor: {comision_proveedor}\n"
        f"* Comision Cliente: {comision_cliente}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_instruccion_recibo_proveedor(operacion):
    titulo = operacion.get("operacion", {})

    ordenante = operacion["ordenante"]
    importe = operacion["importe"]
    destino = operacion["destino"]
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observaciones = operacion.get("observaciones") or operacion.get("observacion") or "N/A"

    texto_salida = f"Transferencia {ordenante}\n-------------------------\n"
    texto_salida += f"* Ordenante: {ordenante}\n"
    texto_salida += f"* Importe: {importe}\n"
    texto_salida += f"* Destino: {destino}\n"
    texto_salida += f"* Observaciones: {observaciones}\n"

    return texto_salida


def generar_resumen_recibo_proveedor(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer los detalles del diccionario
    tipo_operacion = (
        operacion["detalles"]["tipoOperacion"] + " INTERNACIONAL X PROVEEDOR"
    )

    importe = operacion["detalles"].get("importe", "No especificado")
    moneda = operacion["detalles"].get("moneda", "No especificado")

    proveedor = operacion["detalles"].get("proveedor", "No especificado")
    comision_proveedor = f"{operacion['detalles']["condicionProveedor"]} {operacion['detalles']["importeProveedor"]} {operacion['detalles']["monedaProveedor"]}"

    comision_cliente = f"{operacion['detalles']["condicionCliente"]} {operacion['detalles']["importeCliente"]} {operacion['detalles']["monedaCliente"]}"

    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "NO"

    # Formato del resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        f"------OPERACION {titulo.upper()}------\n\n"
        f"* Importe: {importe} {moneda}\n"  
        f"* Proveedor: {proveedor}\n"
        f"* Comision Proveedor: {comision_proveedor}\n"
        f"* Comision Cliente: {comision_cliente}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    return resumen


def generar_resumen_operacion_comision(operador, cuenta_cliente, operacion):
    titulo = operacion.get("operacion", {})

    # Extraer información relevante del encabezado y de la operación
    tipo_comision = operacion["detalles"].get("tipo", "N/A")
    importe = operacion["detalles"].get("importe", "N/A")
    moneda = operacion["detalles"].get("monedaA", "N/A")
    # Buscar tanto "observacion" como "observaciones" para compatibilidad
    observacion = operacion["detalles"].get("observacion") or operacion["detalles"].get("observaciones") or "N/A"

    # Formatear el resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        "------OPERACION COMISION------\n\n"
        f"* Tipo de comision: {tipo_comision}\n"
        f"* Cliente con comision: {cuenta_cliente}\n"
        f"* Pago/cobro: {importe} {moneda}\n"
        f"* Observaciones: {observacion}\n"
        f"{comisionista(operacion)}"
        f"{semaforo(operacion)}"
    )

    # Enviar resumen por bot
    return resumen


def comisionista(operacion):
    mensaje = ""
    comisionista = operacion["detalles"].get("comisionista", "No especificado")
    if comisionista != "":
        clienteComisionista = operacion["detalles"].get(
            "clienteComisionista", "No especificado"
        )
        cotizacionComisionista = operacion["detalles"].get(
            "cotizacionComisionista", "No especificado"
        )
        if comisionista == "on":
            mensaje += f"* Comisionista: Si\n"
        mensaje += f"* Cliente Comisionista: {clienteComisionista}\n"
        mensaje += f"* Cotizacion Comisionista: {cotizacionComisionista}\n"

    return mensaje


def semaforo(operacion):
    mensaje = ""
    detalles = operacion.get("detalles", {})

    btnSemaforo = detalles.get("btnSemaforo", "").strip()
    if btnSemaforo:
        simbolos = {"ROJO": "🔴", "AMARILLO": "🟡", "VERDE": "🟢"}
        simbolo = simbolos.get(btnSemaforo.upper(), "")
        if simbolo:
            mensaje += f"* Semaforo mercado: {simbolo}\n"

            diferenciaMercado = detalles.get("diferenciaMercado", "").strip()
            if diferenciaMercado:
                mensaje += f"* Diferencia de mercado: {diferenciaMercado}\n"

    return mensaje
