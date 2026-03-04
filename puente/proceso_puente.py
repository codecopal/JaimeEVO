# Herramientas oara obtener rutas de prueba
from staging_routes.operaciones_op import *
from staging_routes.tgrm_routes import *
from staging_routes.vars import *
from staging_routes.db_routes import conn, img_dir
from telebot.apihelper import ApiTelegramException
# Herramientas para procesar informacion de strings
from tools.tools_puente import definir_encabezado, definir_necesita_aprobacion
from tools.tools_resumenes import (
    generar_resumen,
    generar_resumen_operacion_cambio,
    generar_resumen_operacion_turno,
    generar_resumen_lista_entrada,
    generar_resumen_operacion_logistica,
    generar_resumen_operacion_cripto,
    generar_resumen_operacion_transferencia_nacional,
    generar_resumen_operacion_transferencia_internacional,
    generar_instruccion_efectivo_proveedor,
    generar_instruccion_envio_proveedor,
    generar_instruccion_proveedor_deposita_efectivo,
    generar_instruccion_recibo_proveedor,
    generar_resumen_operacion_cruce_entre_clientes,
    generar_resumen_operacion_retiro_interno,
    generar_resumen_operacion_cheques,
    generar_resumen_operacion_deposito,
    generar_resumen_operacion_comision,
)
from tools.tools_datos import depurar_dict
from tools.tools_tgrm import define_inline_markup
from tools.tools_monitoreo import notificar_error_a_monitoreo
from tools.tools_tiempo import get_actual_time
from tools.tools_imagenes import convertir_base64_a_imagen, leer_texto_base64
from tools.tools_gpt import lectura_gpt_instrucciones_tt_ars

# Librerias de conexion a planillas
from tools_planillas.tools_cambio import cargar_op_cambio_planilla
from tools_planillas.tools_teso import (
    cargar_montos_logistica_teso_planilla,
    cargar_montos_turnos_planilla,
)
from tools_planillas.tools_logistica import cargar_op_logistica_planilla
from tools_planillas.tools_cripto import cargar_op_cripto_planilla
from tools_planillas.tools_comex import cargar_operacion_comex_planilla, cargar_operacion_cripto_comex_planilla
from tools_planillas.tools_proveedores import procesar_datos_y_cargar_proveedores
from tools_planillas.tools_cheques import enviar_a_endpoint
from tools_planillas.tools_ttars import (
    ordenar_datos_tt_ars,
    cargar_operacion_planilla_tt_ars,
)

from tools_planillas.tools_aprobaciones import subir_operacion_planilla_aprobaciones

# Core OOP: comandas y planillas
from core.comandas.models import Comanda, Operacion
from planillas.base import ContextoComanda
from planillas.registry import get_registry, necesita_aprobacion_comanda

# Librerias para conexion con db
from tools_db.tablas_imagenes import obtener_registro_imagen
from tools_db.tablas_cambio import insertar_registro_cambio


# MODULOS DE PROCESAMIENTO DE OPERACIONES
def procesar_operacion_cambio(operador, cuenta_cliente, operacion, data_json):
    # Se procesa siempre antes de la aprobacion
    bot.send_message(
        cambio_unicamente_group_id,
        generar_resumen_operacion_cambio(operador, cuenta_cliente, operacion),
        reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
    )
    cargar_op_cambio_planilla(cuenta_cliente, operacion)
    # insertar_registro_cambio(conn,data_json["ID REGISTRO"],data_json)


def procesar_operacion_cheques(operador, cuenta_cliente, operacion, data_json,necesita_aprobacion,esta_aprobado):
    # Se procesa siempre antes de la aprobacion
    texto_inicial = generar_resumen_operacion_cheques(operador, cuenta_cliente, operacion)
    mensaje_cheques = bot.send_message(
        cheques_group_id,
        texto_inicial
    )
    # Guardar el message_id y datos necesarios para poder editarlo después
    data_json["id_del_mensaje"] = mensaje_cheques.message_id
    data_json["grupo_id"] = cheques_group_id
    registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])

    if registros_imagenes:
        for registro_imagen in registros_imagenes:
            # print(registro_imagen)
            imagen_cheques = convertir_base64_a_imagen(
                registro_imagen[3], img_dir + "cheques.png"
            )
            with open(img_dir + "cheques.png", "rb") as image_file:
                bot.send_photo(cheques_group_id, image_file)
    if necesita_aprobacion != True or esta_aprobado == True:
        enviar_a_endpoint(data_json)

def editar_mensaje_generico(data_json: dict, mensaje_adicional: str = ""):
    """
    Edita un mensaje previamente enviado por el bot en un grupo/supergrupo.

    Requiere en data_json:
      - grupo_id (int)
      - id_del_mensaje (int)
      - operacion (str)
      - operador (str)
      - cuenta_cliente (str)
      - otros campos usados por los generadores de resumen
    """
    # Validaciones mínimas
    msg_id = data_json.get("id_del_mensaje")
    chat_id = data_json.get("grupo_id")
    if not msg_id:
        print("No se encontró 'id_del_mensaje' en data_json")
        return
    if not chat_id:
        print("No se encontró 'grupo_id' en data_json")
        return

    try:
        print(f"DEBUG: data_json completo = {data_json}")
        
        # Extraer operación de la estructura comanda
        operacion = ""
        if "comanda" in data_json and len(data_json["comanda"]) > 0:
            operacion_raw = data_json["comanda"][0].get("operacion", "")
            print(f"DEBUG: operacion_raw = {operacion_raw}, tipo = {type(operacion_raw)}")
            
            # Convertir a string sin uppercase
            operacion = str(operacion_raw)
        else:
            # Fallback: buscar directamente en data_json
            operacion_raw = data_json.get("operacion", "")
            print(f"DEBUG: operacion_raw (fallback) = {operacion_raw}, tipo = {type(operacion_raw)}")
            operacion = str(operacion_raw)
        
        print(f"DEBUG: operacion final = {operacion}")
        
        operador = data_json.get("operador", "")
        cuenta_cliente = data_json.get("cliente", "")  # En el JSON se llama "cliente", no "cuenta_cliente"

        # Extraer el diccionario de operación de la comanda
        operacion_dict = {}
        if "comanda" in data_json and len(data_json["comanda"]) > 0:
            operacion_dict = data_json["comanda"][0]
        else:
            print("No se encontró comanda en data_json")
            return
        
        print(f"DEBUG: operacion_dict = {operacion_dict}")
        
        # Elegí el generador correcto según la operación (case-insensitive)
        operacion_lower = operacion.lower()
        if operacion_lower == "cheques":
            nuevo_texto = generar_resumen_operacion_cheques(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "cambio":
            nuevo_texto = generar_resumen_operacion_cambio(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "comision":
            nuevo_texto = generar_resumen_operacion_comision(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "cripto":
            nuevo_texto = generar_resumen_operacion_cripto(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "deposito":
            nuevo_texto = generar_resumen_operacion_deposito(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "retiro interno":
            nuevo_texto = generar_resumen_operacion_retiro_interno(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "turno":
            nuevo_texto = generar_resumen_operacion_turno(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "logistica":
            nuevo_texto = generar_resumen_operacion_logistica(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "transferencia nacional":
            nuevo_texto = generar_resumen_operacion_transferencia_nacional(operador, cuenta_cliente, operacion_dict)
        elif operacion_lower == "transferencia internacional":
            nuevo_texto = generar_resumen_operacion_transferencia_internacional(operador, cuenta_cliente, operacion_dict)
        else:
            print(f"Tipo de operación '{operacion}' no reconocido para edición")
            return

        # Mensaje adicional opcional
        if mensaje_adicional:
            # Si ya incluye saltos o bullets, respetalos; sino, agrego en nueva línea
            sep = "" if nuevo_texto.endswith("\n") else "\n"
            nuevo_texto = f"{nuevo_texto}{sep}{mensaje_adicional}"

        # (Opcional) Evitar edición si el texto no cambió
        # Podrías guardar el último texto en data_json["ultimo_texto"] cuando lo envías
        ultimo_texto = data_json.get("ultimo_texto")
        if ultimo_texto and ultimo_texto.strip() == nuevo_texto.strip():
            print("Texto idéntico: se evita editar para no disparar 'message is not modified'")
            return

        # Editar mensaje
        bot.edit_message_text(
            text=nuevo_texto,
            chat_id=chat_id,
            message_id=msg_id,
            parse_mode="HTML",
            disable_web_page_preview=True
        )

        # Guardar último texto (si manejás estado en memoria/DB)
        data_json["ultimo_texto"] = nuevo_texto

    except ApiTelegramException as e:
        # Casos comunes: message is not modified, message to edit not found, etc.
        print(f"[Telegram] No pude editar el mensaje ({chat_id}/{msg_id}): {e}")
    except Exception as e:
        print(f"Error al generar/editar mensaje: {e}")
def procesar_operacion_comision(operador, cuenta_cliente, operacion):

    # Extraer información relevante del encabezado y de la operación
    tipo_comision = operacion["detalles"].get("tipo", "N/A")
    importe = operacion["detalles"].get("importe", "N/A")
    moneda = operacion["detalles"].get("monedaA", "N/A")
    observacion = operacion["detalles"].get("observacion", "N/A")

    # Formatear el resumen
    resumen = (
        f"* Operador: {operador}\n"
        f"* Cuenta Cliente: {cuenta_cliente}\n\n"
        "------OPERACION COMISION------\n\n"
        f"* Tipo de comision: {tipo_comision}\n"
        f"* Cliente con comision: {cuenta_cliente}\n"
        f"* Pago/cobro: {importe} {moneda}\n"
        f"* Observaciones: {observacion}\n"
    )

    # Enviar resumen por bot
    bot.send_message(
        comisiones_group_id,
        resumen,
        reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
    )


def _enviar_cripto_telegram(chat_id, texto, reply_markup=None, enviar_foto_path=None):
    """Envía mensaje (y opcionalmente foto) al grupo cripto. Si el chat no existe, lanza error claro."""
    if not chat_id or str(chat_id).strip() == "":
        raise ValueError(
            "CRIPTO_GROUP_ID no está configurado o está vacío. "
            "Configura CRIPTO_GROUP_ID en tu archivo .env (staging/production) con el ID del grupo de Telegram "
            "donde el bot debe enviar las operaciones cripto, y asegúrate de que el bot esté agregado a ese grupo."
        )
    try:
        if texto:
            bot.send_message(chat_id, texto, reply_markup=reply_markup)
        if enviar_foto_path:
            with open(enviar_foto_path, "rb") as image_file:
                bot.send_photo(chat_id, image_file)
    except ApiTelegramException as e:
        if "chat not found" in (e.description or "").lower() or (e.result and "chat not found" in str(e.result).lower()):
            raise ValueError(
                f"Telegram: chat not found para CRIPTO_GROUP_ID={chat_id}. "
                "Comprueba que el ID del grupo en .env sea correcto y que el bot esté agregado al grupo."
            ) from e
        raise


def procesar_operacion_cripto(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        if operacion["detalles"]["tipo"] == "COMPRA":
            _enviar_cripto_telegram(
                cripto_group_id,
                generar_resumen_operacion_cripto(operador, cuenta_cliente, operacion),
                reply_markup=define_inline_markup(
                    ["CONFIRMAR OPERACION", "OPERACION CANCELADA"]
                ),
            )
            cargar_op_cripto_planilla(
                operador, cuenta_cliente, operacion, data_json, necesita_aprobacion
            )

    # Cuando viene de aprobaciones: cargar en planilla CRIPTO (REGISTROS) tanto COMPRA como VENTA
    elif necesita_aprobacion == True and esta_aprobado == True:
        cargar_op_cripto_planilla(
            operador, cuenta_cliente, operacion, data_json, True
        )
        if operacion["detalles"]["tipo"] == "VENTA":
            _enviar_cripto_telegram(
                cripto_group_id,
                generar_resumen_operacion_cripto(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                reply_markup=define_inline_markup(
                    ["CONTACTANDO AL CLIENTE", "OPERACION CANCELADA"]
                ),
            )

            registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
            if registros_imagenes:
                for registro_imagen in registros_imagenes:
                    print(registro_imagen)
                    imagen_cripto = convertir_base64_a_imagen(
                        registro_imagen[3], img_dir + "cripto.png"
                    )
                    _enviar_cripto_telegram(
                        cripto_group_id,
                        "",  # sin texto, solo foto
                        enviar_foto_path=img_dir + "cripto.png",
                    )

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        _enviar_cripto_telegram(
            cripto_group_id,
            generar_resumen_operacion_cripto(operador, cuenta_cliente, operacion),
            reply_markup=define_inline_markup(
                ["CONFIRMAR OPERACION", "OPERACION CANCELADA", "CANCELAR LOGISTICA"]
            ),
        )
        cargar_op_cripto_planilla(
            operador, cuenta_cliente, operacion, data_json, necesita_aprobacion
        )

    return data_json


def procesar_operacion_deposito(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json  # Como no tiene ningun agregado se devuelve a aprobaciones

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:
        bot.send_message(
            depositos_group_id,
            generar_resumen_operacion_deposito(operador, cuenta_cliente, operacion)
            + "\n- STATUS APROBACION CC ["
            + check
            + "]",
        )
        registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
        if registros_imagenes:
            for registro_imagen in registros_imagenes:
                # print(registro_imagen)
                imagen_depositos = convertir_base64_a_imagen(
                    registro_imagen[3], img_dir + "deposito.png"
                )
                with open(img_dir + "deposito.png", "rb") as image_file:
                    bot.send_photo(depositos_group_id, image_file)

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json  # Como no tiene ningun agregado se devuelve a aprobaciones

    return data_json


def procesar_operacion_retiro_interno(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        if operacion["detalles"]["sede"].upper() == "ESMERALDA":
            bot.send_message(
                turno_esmeralda_group_id,
                generar_resumen_operacion_retiro_interno(
                    operador, cuenta_cliente, operacion
                )
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
        elif operacion["detalles"]["sede"] == "400":
            bot.send_message(
                turno_rio2_tesoreria_group_id,
                generar_resumen_operacion_retiro_interno(
                    operador, cuenta_cliente, operacion
                )
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_turno(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    sucursal = operacion["detalles"]["sucursal"]

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:

        if operacion["detalles"]["sucursal"].upper() == "ESMERALDA":
            mensaje_grupo_turnos = bot.send_message(
                turno_esmeralda_group_id,
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + uncheck
                + "]",
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
            data_json["TURNO ID"] = mensaje_grupo_turnos.id

        elif operacion["detalles"]["sucursal"] == "400":
            mensaje_grupo_turnos = bot.send_message(
                turno_rio2_lista_espera_group_id,
                generar_resumen_lista_entrada(operador, cuenta_cliente, operacion),
            )
            mensaje_grupo_lista_entrada = bot.send_message(
                turno_rio2_lista_espera_group_id,
                generar_resumen_lista_entrada(operador, cuenta_cliente, operacion),
            )
            data_json["TURNO ID"] = mensaje_grupo_turnos.id

        elif operacion["detalles"]["sucursal"].upper() == "MUN":
            mensaje_grupo_turnos = bot.send_message(
                turno_mun_group_id,
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + uncheck
                + "]",
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
            data_json["TURNO ID"] = mensaje_grupo_turnos.id

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        if operacion["detalles"]["sucursal"].upper() == "ESMERALDA":
            mensaje_grupo_turnos = bot.edit_message_text(
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                turno_esmeralda_group_id,
                data_json["TURNO ID"],
            )
        elif operacion["detalles"]["sucursal"] == "400":
            mensaje_grupo_turnos = bot.edit_message_text(
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                turno_rio2_tesoreria_group_id,
                data_json["TURNO ID"],
            )
        elif operacion["detalles"]["sucursal"].upper() == "MUN":
            mensaje_grupo_turnos = bot.edit_message_text(
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion)
                + "\n- STATUS APROBACION CC ["
                + check
                + "]",
                turno_mun_group_id,
                data_json["TURNO ID"],
            )

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:

        if sucursal.upper() == "400":
            bot.send_message(
                turno_rio2_lista_espera_group_id,
                generar_resumen_lista_entrada(operador, cuenta_cliente, operacion),
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
            m = bot.send_message(
                turno_rio2_tesoreria_group_id,
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion),
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
            cargar_montos_turnos_planilla(
                operador, cuenta_cliente, operacion, data_json
            )
        elif sucursal.upper() == "ESMERALDA":
            m = bot.send_message(
                turno_esmeralda_tesoreria_group_id,
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion),
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
        elif sucursal.upper() == "MUN":
            m = bot.send_message(
                turno_mun_group_id,
                generar_resumen_operacion_turno(operador, cuenta_cliente, operacion),
                reply_markup=define_inline_markup(["HECHO", "NO HECHO"]),
            )
    return data_json


def procesar_operacion_logistica(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):
    """
    Procesa operaciones de logística según el estado de aprobación.
    
    Args:
        operador: Operador que realiza la operación
        cuenta_cliente: Cuenta del cliente
        operacion: Datos de la operación
        data_json: JSON con datos de la operación
        necesita_aprobacion: Si la operación requiere aprobación
        esta_aprobado: Si la operación ya fue aprobada
        
    Returns:
        data_json: JSON actualizado con los datos de la operación
    """
    
    # Generar resumen base
    resumen_base = generar_resumen_operacion_logistica(operador, cuenta_cliente, operacion)
    
    # Definir botones de respuesta
    botones = ["EN PROCESO", "NO HAY DISPONIBILIDAD HOY", "CANCELAR LOGISTICA"]
    
    # Caso 1: Necesita aprobación pero no está aprobado
    if necesita_aprobacion and not esta_aprobado:
        mensaje = resumen_base + '\n- STATUS APROBACION CC ["No requiere"]'
        id_grupo_logistica = bot.send_message(
            logistica_group_id,
            mensaje,
            reply_markup=define_inline_markup(botones)
        )
        data_json["ID_grupo_logistica"] = id_grupo_logistica.message_id
        return data_json
    
    # Caso 2: Necesita aprobación y está aprobado
    elif necesita_aprobacion and esta_aprobado:
        mensaje = resumen_base + f"\n- STATUS APROBACION CC [{check}]"
        id_grupo_logistica = bot.send_message(
            logistica_group_id,
            mensaje,
            reply_markup=define_inline_markup(botones)
        )
        
        # Cargar datos en planillas
        cargar_op_logistica_planilla(operador, cuenta_cliente, operacion, data_json)
        cargar_montos_logistica_teso_planilla(
            operador, cuenta_cliente, operacion, data_json
        )
        data_json["ID_grupo_logistica"] = id_grupo_logistica.message_id
    
    # Caso 3: No necesita aprobación (viene directamente del puente)
    else:
        id_grupo_logistica = bot.send_message(
            logistica_group_id,
            resumen_base,
            reply_markup=define_inline_markup(botones)
        )
        
        # Cargar datos en planillas
        cargar_op_logistica_planilla(operador, cuenta_cliente, operacion, data_json)
        cargar_montos_logistica_teso_planilla(
            operador, cuenta_cliente, operacion, data_json
        )
        data_json["ID_grupo_logistica"] = id_grupo_logistica.message_id
    
    return data_json


def procesar_operacion_transferencias_nacionales(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:
        bot.send_message(
            tt_nacional_group_id,
            generar_resumen_operacion_transferencia_nacional(
                operador, cuenta_cliente, operacion
            )
            + "\n- STATUS APROBACION CC ["
            + check
            + "]",
        )

        # PROCESO DE ENVIO DE IMAGENES
        registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
        if registros_imagenes:
            mensajes_instrucciones = "Mensajes con instrucciones:\n"
            for registro_imagen in registros_imagenes:
                # print(registro_imagen)
                imagen_tt_ars = convertir_base64_a_imagen(
                    registro_imagen[3], img_dir + "tt_ars.png"
                )
                with open(img_dir + "tt_ars.png", "rb") as image_file:
                    bot.send_photo(tt_nacional_group_id, image_file)

            # PROCESO DE LECTURA DE IMAGENES
            mensajes_instrucciones += f"{leer_texto_base64(registro_imagen[3])}\n\n"

        print(mensajes_instrucciones)
        # ARMADO DE PROMPT
        prompt = f"Mensaje cabecera:\n{generar_resumen_operacion_transferencia_nacional(operador,cuenta_cliente,operacion)}\n  {mensajes_instrucciones}"

        # CONSULTA DE GPT
        response = lectura_gpt_instrucciones_tt_ars(mensajes_instrucciones)
        rows = ordenar_datos_tt_ars(
            response,
            operacion["detalles"]["observacion"],
            cuenta_cliente,
            operador,
            operacion["detalles"]["importe"],
            "",
        )

        # CARGA HACIA PLANILLA DE TT ARS
        cargar_operacion_planilla_tt_ars(rows, prompt)

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_transferencias_internacionales(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        cargar_operacion_comex_planilla(operador, cuenta_cliente, operacion, data_json)

        bot.send_message(
            tt_internacional_group_id,
            generar_resumen_operacion_transferencia_internacional(
                operador, cuenta_cliente, operacion
            )
            + "\n- STATUS APROBACION CC ["
            + check
            + "]",
        )
        # PROCESO DE ENVIO DE IMAGENES
        registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
        if registros_imagenes:
            for registro_imagen in registros_imagenes:
                print(registro_imagen)
                imagen_cripto = convertir_base64_a_imagen(
                    registro_imagen[3], img_dir + "transferencia_internacional.png"
                )
                with open(img_dir + "transferencia_internacional.png", "rb") as image_file:
                    bot.send_photo(tt_internacional_group_id, image_file)

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_deposito_bancario_pp(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        codigo_validador = procesar_datos_y_cargar_proveedores(
            operador, cuenta_cliente, operacion, data_json, operacion["operacion"], ""
        )

        proveedor = operacion["detalles"]["proveedor"]
        bot.send_message(pedidos_proveedores_group_id, f"Enviar a: {proveedor}")
        bot.send_message(
            pedidos_proveedores_group_id,
            generar_instruccion_proveedor_deposita_efectivo(operacion["detalles"]),
        )

        # PROCESO DE ENVIO DE IMAGENES
        registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
        if registros_imagenes:
            for registro_imagen in registros_imagenes:
                print(registro_imagen)
                imagen_cripto = convertir_base64_a_imagen(
                    registro_imagen[3], img_dir + "deposito_pp.png"
                )
                with open(img_dir + "cripto.png", "rb") as image_file:
                    bot.send_photo(pedidos_proveedores_group_id, image_file)

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_cruce_entre_clientes(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        codigo_validador = procesar_datos_y_cargar_proveedores(
            operador, cuenta_cliente, operacion, data_json, operacion["operacion"], ""
        )

        bot.send_message(
            pedidos_proveedores_group_id,
            f"Cuentas corrientes ha {check}aprobado{check} la siguiente operacion:",
        )
        bot.send_message(
            pedidos_proveedores_group_id,
            generar_resumen_operacion_cruce_entre_clientes(
                operador, cuenta_cliente, operacion
            ),
        )
        bot.send_message(
            pedidos_proveedores_group_id,
            f"El identificador de la operacion es {codigo_validador}. Confirmar a tu validador cuando la operacion esta liquidada.",
        )

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_efectivo_pp(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        codigo_validador = procesar_datos_y_cargar_proveedores(
            operador, cuenta_cliente, operacion, data_json, operacion["operacion"], ""
        )

        proveedor = operacion["detalles"]["proveedor"]
        bot.send_message(pedidos_proveedores_group_id, f"Enviar a: {proveedor}")
        bot.send_message(
            pedidos_proveedores_group_id,
            generar_instruccion_efectivo_proveedor(operacion["detalles"])
            + "* ID: "
            + codigo_validador,
        )

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


def procesar_operacion_transferencia_internacional_pp(
    operador, cuenta_cliente, operacion, data_json, necesita_aprobacion, esta_aprobado
):

    # Antes de que pase por aprobaciones
    if necesita_aprobacion == True and esta_aprobado == False:
        return data_json

    # Cuando viene de aprobaciones
    elif necesita_aprobacion == True and esta_aprobado == True:

        codigo_validador = procesar_datos_y_cargar_proveedores(
            operador, cuenta_cliente, operacion, data_json, operacion["operacion"], ""
        )

        proveedor = operacion["detalles"]["proveedor"]
        bot.send_message(pedidos_proveedores_group_id, f"Enviar a: {proveedor}")

        if operacion["detalles"]["tipoOperacion"] == "ENVIO":
            bot.send_message(
                pedidos_proveedores_group_id,
                generar_instruccion_envio_proveedor(operacion["detalles"])
                + "* ID: "
                + codigo_validador,
            )
        elif operacion["detalles"]["tipoOperacion"] == "RECIBO":
            bot.send_message(
                pedidos_proveedores_group_id,
                generar_instruccion_recibo_proveedor(operacion["detalles"])
                + "* ID: "
                + codigo_validador,
            )

        registros_imagenes = obtener_registro_imagen(conn, data_json["ID REGISTRO"])
        if registros_imagenes:
            for registro_imagen in registros_imagenes:
                print(registro_imagen)
                imagen_cripto = convertir_base64_a_imagen(
                    registro_imagen[3], img_dir + "TT_PP.png"
                )
                with open(img_dir + "TT_PP.png", "rb") as image_file:
                    bot.send_photo(pedidos_proveedores_group_id, image_file)

    # Cuando viene directamente del puente
    elif necesita_aprobacion == False:
        return data_json

    return data_json


# MODULOS DE PROCESAMIENTO DE FLUJO
def start_puente(id_registro, data_json):
    data_json = depurar_dict(id_registro, data_json)
    comanda = Comanda.desde_data_json(id_registro, data_json)
    necesita_aprobacion = necesita_aprobacion_comanda(data_json)
    if necesita_aprobacion:
        procesar_preaprobacion(data_json, necesita_aprobacion, comanda=comanda)
    else:
        procesar_operaciones(data_json, necesita_aprobacion)


def procesar_operaciones(data_json, necesita_aprobacion):

    # Datos estandar
    operador = data_json["operador"]
    cuenta_cliente = data_json["cliente"]
    print(f"El cliente es {cuenta_cliente}")
    encabezado = definir_encabezado(data_json)
    print(f"El encabezado es {encabezado}")

    # Procesar las operaciones correspondientes
    for operacion in data_json["comanda"]:

        if operacion["operacion"] == "CAMBIO":
            procesar_operacion_cambio(operador, cuenta_cliente, operacion, data_json)
        if operacion["operacion"] == "CHEQUES":
            procesar_operacion_cheques(operador, cuenta_cliente, operacion, data_json,False,True)

        if operacion["operacion"] == "COMISION":
            procesar_operacion_comision(operador, cuenta_cliente, operacion)

        if operacion["operacion"] == "TURNO":
            procesar_operacion_turno(
                operador, cuenta_cliente, operacion, data_json, False, True
            )

        if operacion["operacion"] == "CRIPTO":
            procesar_operacion_cripto(
                operador, cuenta_cliente, operacion, data_json, False, True
            )


def procesar_preaprobacion(data_json, necesita_aprobacion, comanda=None):
    """
    Procesa las operaciones antes de la aprobación.
    Si se recibe comanda (Comanda), se usa para escritura OOP en planilla y seguimiento.

    Args:
        data_json: Diccionario con los datos de la operación
        necesita_aprobacion: Boolean indicando si necesita aprobación
        comanda: Opcional. Comanda (core) para seguimiento e escritura vía registry.

    Returns:
        data_json: Diccionario modificado con los datos procesados
    """
    import logging
    logger = logging.getLogger(__name__)

    if comanda is None:
        comanda = Comanda.desde_data_json(data_json.get("ID REGISTRO"), data_json)

    # Constantes para parámetros comunes
    NECESITA_APROBACION = True
    ESTA_APROBAD = False

    # Extraer datos estándar
    operador = data_json["operador"]
    cuenta_cliente = data_json["cliente"]
    logger.info(f"Procesando preaprobación - Cliente: {cuenta_cliente}")
    
    encabezado = definir_encabezado(data_json)
    logger.debug(f"Encabezado definido: {encabezado}")

    # Diccionario de mapeo: operación -> función procesadora
    # Las funciones que retornan data_json modificado están marcadas con retorna_data=True
    procesadores_operaciones = {
        "CAMBIO": {
            "funcion": procesar_operacion_cambio,
            "retorna_data": False,
            "args_adicionales": []
        },
        "CHEQUES": {
            "funcion": procesar_operacion_cheques,
            "retorna_data": False,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "TURNO": {
            "funcion": procesar_operacion_turno,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "RETIRO INTERNO": {
            "funcion": procesar_operacion_retiro_interno,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "LOGISTICA": {
            "funcion": procesar_operacion_logistica,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "TRANSFERENCIA NACIONAL": {
            "funcion": procesar_operacion_transferencias_nacionales,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "TRANSFERENCIA INTERNACIONAL": {
            "funcion": procesar_operacion_transferencias_internacionales,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "PP - DEPOSITO BANCARIO": {
            "funcion": procesar_operacion_deposito_bancario_pp,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "PP - CRUCE ENTRE CLIENTES": {
            "funcion": procesar_operacion_cruce_entre_clientes,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "PP - EFECTIVO": {
            "funcion": procesar_operacion_efectivo_pp,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "PP - TRANSFERENCIA": {
            "funcion": procesar_operacion_transferencia_internacional_pp,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
        "CRIPTO": {
            "funcion": procesar_operacion_cripto,
            "retorna_data": True,
            "args_adicionales": [NECESITA_APROBACION, ESTA_APROBAD]
        },
    }

    # Procesar todas las operaciones
    for operacion in data_json["comanda"]:
        tipo_operacion = operacion["operacion"]
            
        if tipo_operacion in procesadores_operaciones:
            procesador = procesadores_operaciones[tipo_operacion]
            try:
                logger.debug(f"Procesando operación: {tipo_operacion}")
                
                # Construir argumentos: base + adicionales
                args = [operador, cuenta_cliente, operacion, data_json] + procesador["args_adicionales"]
                
                # Llamar a la función procesadora
                resultado = procesador["funcion"](*args)
                
                # Si la función retorna data_json modificado, actualizarlo
                if procesador["retorna_data"] and resultado is not None:
                    data_json = resultado
                    logger.debug(f"data_json actualizado por operación {tipo_operacion}")
            except Exception as e:
                logger.error(f"Error al procesar operación {tipo_operacion}: {str(e)}")
                raise
        else:
            logger.warning(f"Tipo de operación no reconocido: {tipo_operacion}")

    # Escritura en planilla de aprobaciones vía registry (OOP) y seguimiento
    try:
        writer_aprobaciones = get_registry().get_writers_aprobaciones()
        primera_operacion = comanda.operaciones[0] if comanda.operaciones else Operacion(raw={"operacion": "", "detalles": {}})
        ctx = ContextoComanda(comanda=comanda, operacion=primera_operacion, necesita_aprobacion=True, esta_aprobado=False)
        celda = writer_aprobaciones.escribir(ctx)
        if celda:
            comanda.registrar_id_planilla("aprobaciones", celda)
            data_json["_ids_planillas"] = dict(comanda.ids_planillas)
        logger.info(f"Operación subida a planilla de aprobaciones. Celda ID: {celda}")

        bot.send_message(
            alerta_cuenta_corriente_nueva_operacion,
            "🚨NUEVA OPERACION EN PLANILLA🚨"
        )

        if comanda.tiene_operacion("CRIPTO"):
            data_json["CRIPTO ID"] = celda
            logger.debug(f"CRIPTO ID asignado: {celda}")
    except Exception as e:
        logger.error(f"Error al subir operación a planilla de aprobaciones: {str(e)}")
        raise

    return data_json


def procesar_aprobacion(data_json, adonde, comentario_cc, comentario_grupo):

    operador = data_json["operador"]
    cuenta_cliente = data_json["cliente"]

    for operacion in data_json["comanda"]:

        if operacion["operacion"] == "TURNO":
            data_json = procesar_operacion_turno(
                operador, cuenta_cliente, operacion, data_json, True, True
            )
            
        if operacion["operacion"] == "CHEQUES":
            editar_mensaje_generico(data_json, "• STATUS APROBACION CC [✅]")
            enviar_a_endpoint(data_json)

            #data_json = procesar_operacion_cheques(operador, cuenta_cliente, operacion, data_json, True, True)
            
            # Ejemplo: Si necesitas actualizar el mensaje después de la aprobación
            # editar_mensaje_generico(data_json, "STATUS APROBACION CC [APROBADO]")

        if operacion["operacion"] == "RETIRO INTERNO":
            data_json = procesar_operacion_retiro_interno(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "LOGISTICA":
            data_json = procesar_operacion_logistica(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "DEPOSITO BANCARIO":
            data_json = procesar_operacion_deposito(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "CRIPTO":
            data_json = procesar_operacion_cripto(
                operador, cuenta_cliente, operacion, data_json, True, True
            )
            # Una vez aprobada la operación CRIPTO, cargarla en la planilla COMEX
            cargar_operacion_cripto_comex_planilla(operador, cuenta_cliente, operacion, data_json)

        if operacion["operacion"] == "TRANSFERENCIA NACIONAL":
            data_json = procesar_operacion_transferencias_nacionales(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "TRANSFERENCIA INTERNACIONAL":
            data_json = procesar_operacion_transferencias_internacionales(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "PP - DEPOSITO BANCARIO":
            data_json = procesar_operacion_deposito_bancario_pp(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "PP - CRUCE ENTRE CLIENTES":
            data_json = procesar_operacion_cruce_entre_clientes(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "PP - EFECTIVO":
            data_json = procesar_operacion_efectivo_pp(
                operador, cuenta_cliente, operacion, data_json, True, True
            )

        if operacion["operacion"] == "PP - TRANSFERENCIA":
            data_json = procesar_operacion_transferencia_internacional_pp(
                operador, cuenta_cliente, operacion, data_json, True, True
            )


#def procesar_desaprobacion(data_json, comentario_cc):
    pass  # Código deshabilitado debajo
    # operador = data_json["operador"]
    # cuenta_cliente = data_json["cliente"]
    # print(f"El cliente es {cuenta_cliente}")
    #
    # for operacion in data_json["comanda"]:
    #     if operacion["operacion"] == "CHEQUES":
    #         try:
    #             editar_mensaje_generico(data_json, f"• STATUS APROBACION CC [DESAPROBADO{uncheck}]")
    #         except Exception as e:
    #             print(f"[procesar_desaprobacion] No se pudo editar mensaje CHEQUES: {e}")
    #             notificar_error_a_monitoreo(e, "procesar_desaprobacion CHEQUES")
    #
    #     if operacion["operacion"] == "TURNO":
    #         try:
    #             if operacion["detalles"]["sucursal"] == "Esmeralda":
    #                 bot.edit_message_text(
    #                     operacion["detalles"]["operacion"]["ID"],
    #                     turno_esmeralda_tesoreria_group_id,
    #                     generar_resumen_operacion_turno(
    #                         operador, cuenta_cliente, operacion["detalles"]
    #                     )
    #                     + "\n- STATUS APROBACION CC [ DESAPROBADO"
    #                     + uncheck
    #                     + "]",
    #                 )
    #             elif operacion["detalles"]["sucursal"] == "Rio 400":
    #                 bot.edit_message_text(
    #                     operacion["detalles"]["operacion"]["ID"],
    #                     turno_rio2_tesoreria_group_id,
    #                     generar_resumen_operacion_turno(
    #                         operador, cuenta_cliente, operacion["detalles"]
    #                     )
    #                     + "\n- STATUS APROBACION CC [ DESAPROBADO"
    #                     + uncheck
    #                     + "]",
    #                 )
    #         except Exception as e:
    #             print(f"[procesar_desaprobacion] No se pudo editar mensaje TURNO: {e}")
    #             notificar_error_a_monitoreo(e, "procesar_desaprobacion TURNO")
    #     else:
    #         print(data_json)
    #         try:
    #             bot.send_message(
    #                 body_group_id,
    #                 generar_resumen(operador, cuenta_cliente, data_json)
    #                 + "\n- STATUS APROBACION CC [ DESAPROBADO"
    #                 + uncheck
    #                 + "]",
    #             )
    #         except Exception as e:
    #             print(f"[procesar_desaprobacion] No se pudo enviar mensaje a body_group_id: {e}")
    #             notificar_error_a_monitoreo(e, "procesar_desaprobacion body_group_id")


def procesar_cancelacion(data_json, adonde, comentario_cc, comentario_grupo):

    operador = data_json["operador"]
    cuenta_cliente = data_json["cliente"]
    print(f"El cliente es {cuenta_cliente}")

    for operacion in data_json["comanda"]:
        if operacion["operacion"] == "CHEQUES":
            try:
                editar_mensaje_generico(data_json, f"• STATUS APROBACION CC [CANCELADO{uncheck}]")
            except Exception as e:
                print(f"[procesar_cancelacion] No se pudo editar mensaje CHEQUES: {e}")
                notificar_error_a_monitoreo(e, "procesar_cancelacion CHEQUES")
        if operacion["operacion"] == "TURNO":
            try:
                if operacion["detalles"]["sucursal"] == "Esmeralda":
                    bot.edit_message_text(
                        operacion["detalles"]["operacion"]["ID"],
                        turno_esmeralda_tesoreria_group_id,
                        generar_resumen_operacion_turno(
                            operador, cuenta_cliente, operacion["detalles"]
                        )
                        + "\n- STATUS APROBACION CC [ CANCELADO"
                        + uncheck
                        + "]",
                    )
                elif operacion["detalles"]["sucursal"] == "Rio 400":
                    bot.edit_message_text(
                        operacion["detalles"]["operacion"]["ID"],
                        turno_rio2_tesoreria_group_id,
                        generar_resumen_operacion_turno(
                            operador, cuenta_cliente, operacion["detalles"]
                        )
                        + "\n- STATUS APROBACION CC [ CANCELADO"
                        + uncheck
                        + "]",
                    )
            except Exception as e:
                print(f"[procesar_cancelacion] No se pudo editar mensaje TURNO: {e}")
                notificar_error_a_monitoreo(e, "procesar_cancelacion TURNO")

        else:
            try:
                bot.send_message(
                    body_group_id,
                    generar_resumen(operador, cuenta_cliente, data_json)
                    + "\n- STATUS APROBACION CC [ CANCELADO"
                    + uncheck
                    + "]",
                )
            except Exception as e:
                print(f"[procesar_cancelacion] No se pudo enviar mensaje a body_group_id: {e}")
                notificar_error_a_monitoreo(e, "procesar_cancelacion body_group_id")
