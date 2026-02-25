# Establecer ENIAC_ENV antes de cualquier importación para asegurar que config.py use el entorno correcto
import os
import sys

# ENIAC_ENV debe estar establecido antes de importar cualquier módulo que use config.py
if 'ENIAC_ENV' not in os.environ:
    print("=" * 60)
    print("ERROR: ENIAC_ENV no está establecido")
    print("=" * 60)
    print("Este script debe ejecutarse desde arranque.py con el entorno especificado")
    print("Ejemplo: python arranque.py production")
    print("=" * 60)
    sys.exit(1)

# Herramientas para procesar informacion de strings
import time
import requests

from tools.tools_tgrm import define_inline_markup
from tools.tools_tiempo import get_actual_time
from tools.tools_datos import convertir_string_a_dicc

from staging_routes.operaciones_op import *
from staging_routes.tgrm_routes import *
from staging_routes.vars import *

API_BASE_URL = "http://127.0.0.1:80"

# Herramientas para cargar operacion 
from tools_planillas.tools_aprobaciones import subir_operacion_planilla_aprobaciones,modificar_compra_id_aprobaciones

#Variables
#------------------------------------------------------------------------------------------------------------------------------------------------#

#Networking variables
TELEGRAM_TOKEN = token
TELEGRAM_TOKEN2 = token2
TELEGRAM_TOKEN3 = token3

bot = telebot.TeleBot(TELEGRAM_TOKEN)
bot2 = telebot.TeleBot(TELEGRAM_TOKEN2)
bot3 = telebot.TeleBot(TELEGRAM_TOKEN3)

#diccionario para determinar los status general del usuario en cuanto a sus instrucciones
userStep = {}

#diccionario para ver el correcto completado de los distintos campos
flow = {}
archivos = {}
operaciones = {}
last_command_time = {}
puntas = {}

initial_commands = ['E','e','Empezar','EMPEZAR','empezar','jaime','JAIME','Que onda jaime?','Que onda jaime','Que onda?','que haces chabon?','Que haces chabon?','QUE HACES CHABON?','Hola Jaime','Hola jaime','hola jaime','Jaime','hola','HOLA','Hola']
cancelar_commands = ['C','c','cancelar','CANCELAR','Cancelar']

print("Iniciando Jaime...")

#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#
#INTERACCIONES
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

#Poner los mensajes en
def listener(messages):
    for m in messages:
        if m.from_user.first_name != None: nombre = str(' ' + m.from_user.first_name + ' ')
        if m.from_user.first_name == None: nombre = ''
        if m.from_user.username != None: username = str(' ' + m.from_user.username + ' ')
        if m.from_user.username == None: username = ''
        if m.chat.title != None: nombreChat = str(' ' + m.chat.title + ' ')
        if m.chat.title == None: nombreChat = ''

        print (get_actual_time() + " " + nombre + username + "[" + nombreChat +  str(m.chat.id) + "]: " + str(m.text))


@bot.callback_query_handler(func=lambda call: str(call.message.json['chat']['id']) in [pagos_entre_clientes_usd,pagos_entre_clientes_ars,turno_esmeralda_tesoreria_group_id,turno_rio2_tesoreria_group_id,comisiones_group_id,cambio_unicamente_group_id])
def callback_query_hecho_no_hecho(call):
    cid = call.from_user.id

    if call.from_user.username != None:
        user = call.from_user.first_name + ' - ' + call.from_user.username
    else:
        user = call.from_user.first_name

    if call.data == "HECHO":
        bot.edit_message_text(call.message.text + '\n\nPASADO A SISTEMA POR ' + call.from_user.username,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['PASADO A SISTEMA']))

    elif call.data == "NO HECHO":
        bot.edit_message_text(call.message.text + '\n\n' + call.from_user.username + ' indico que este pase no se hizo.',call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['HECHO','NO HECHO']))

    elif call.data == "PASADO A SISTEMA":
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['HECHO','NO HECHO']))

    elif call.data == "PASADO":
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['HECHO','NO HECHO']))

@bot.callback_query_handler(func=lambda call: str(call.message.json['chat']['id']) in [turno_rio2_lista_espera_group_id])
def callback_query_recepciones(call):
    cid = call.from_user.id

    user = call.from_user.first_name


    if call.data == "LLEGO":
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False
        operadores = []

        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['SE FUE','<<LLEGO']))

    elif call.data == '<<LLEGO':
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['LLEGO','NO VINO A HORARIO','TURNO CANCELADO']))

    elif call.data == 'NO VINO A HORARIO':
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['NOTIFICADO: NO VINO HORARIO','SE FUE','<<LLEGO']))

    elif call.data == 'SE FUE':
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False

    elif call.data == 'NO VINO HOY':
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['NOTIFICADO: NO VINO HOY']))

    elif call.data in ['NOTIFICADO: SE FUE','NOTIFICADO: NO VINO A HORARIO','NOTIFICADO: NO VINO HOY','NOTIFICADO: TURNO CANCELADO']:
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['LLEGO','NO VINO A HORARIO','TURNO CANCELADO']))

    elif call.data in ['CANCELAR TURNO','TURNO CANCELADO']:
        texto = call.message.text
        quien_viene_raw = texto[texto.find('Quien viene:') + 12:texto.find('Hora:') -1].replace('\n','')
        quien_viene = quien_viene_raw.lower()
        confirmacion = False
        bot.edit_message_text(call.message.text,call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['NOTIFICADO: TURNO CANCELADO']))

@bot.callback_query_handler(func=lambda call: str(call.message.json['chat']['id']) == cripto_group_id)
def callback_query_cripto(call):
    cid = call.from_user.id

    if call.from_user.username != None:
        user = call.from_user.first_name + ' - ' + call.from_user.username
    else:
        user = call.from_user.first_name

    # Inicializar para evitar UnboundLocalError si el mensaje no contiene el texto esperado
    tipo_operacion_cripto = None
    accion_cripto = None
    # Detectar tipo por texto del mensaje (resumen incluye "COMPRA CRIPTO", "VENTA CRIPTO" o "* Tipo: COMPRA"/"* Tipo: VENTA")
    if COMPRA_CRIPTO_OP in call.message.text:
        tipo_operacion_cripto = COMPRA_CRIPTO_OP
        accion_cripto = 'recibo'
    elif VENTA_CRIPTO_OP in call.message.text:
        tipo_operacion_cripto = VENTA_CRIPTO_OP
        accion_cripto = 'pago'
    elif '* Tipo: COMPRA' in call.message.text or 'Tipo: COMPRA' in call.message.text:
        tipo_operacion_cripto = COMPRA_CRIPTO_OP
        accion_cripto = 'recibo'
    elif '* Tipo: VENTA' in call.message.text or 'Tipo: VENTA' in call.message.text:
        tipo_operacion_cripto = VENTA_CRIPTO_OP
        accion_cripto = 'pago'


    if call.data in ['CONFIRMAR RECEPCION','CONFIRMAR RECEPECION']:

        current_message_text = (call.message.text).replace(uncheck,check)

        bot.edit_message_text(current_message_text + " \n\n" + user + " confirmo que se recibio.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['FINALIZADO']))

        """
        if "COMPRA ID" in current_message_text:
            compra_id = buscar_compra_id_cripto(current_message_text)
            modificar_compra_id_aprobaciones(compra_id)
        """
    elif call.data == 'CONTACTANDO AL CLIENTE':
        bot.edit_message_text(call.message.text + " \n\n" + user + " contactó al cliente.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['MARCAR COMO FINALIZADO']))

    elif call.data == 'MARCAR COMO FINALIZADO':
        bot.edit_message_text(call.message.text + " \n" + user + " completó este pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['FINALIZADO']))

    elif call.data == 'OPERACION CANCELADA':
        bot.edit_message_text(call.message.text + " \n" + user + " canceló este pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['CANCELADA']))

    elif call.data == 'FINALIZADO':

        current_message_text = (call.message.text).replace(check,uncheck)

        if tipo_operacion_cripto == COMPRA_CRIPTO_OP:
            bot.edit_message_text(current_message_text + " \n\n" + user + " reinició el pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['CONFIRMAR RECEPCION','OPERACION CANCELADA']))
        else:
            bot.edit_message_text(current_message_text + " \n\n" + user + " reinició el pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['CONTACTANDO AL CLIENTE','OPERACION CANCELADA']))

    elif call.data == 'CANCELADA':

        current_message_text = (call.message.text).replace(check,uncheck)

        if tipo_operacion_cripto == COMPRA_CRIPTO_OP:
            bot.edit_message_text(current_message_text + " \n\n" + user + " reinició el pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['CONFIRMAR RECEPCION','OPERACION CANCELADA']))
        else:
            bot.edit_message_text(current_message_text + " \n\n" + user + " reinició el pedido.",call.message.json['chat']['id'],call.message.message_id,reply_markup=define_inline_markup(['CONTACTANDO AL CLIENTE','OPERACION CANCELADA']))

@bot.callback_query_handler(func=lambda call: call.data and call.data.startswith("REINT:"))
def callback_reintentar_operacion(call):
    """Reintenta procesar un registro fallido llamando al endpoint de la API."""
    try:
        id_registro = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        bot.answer_callback_query(call.id, "Error: ID inválido")
        return

    try:
        resp = requests.post(f"{API_BASE_URL}/reintentar_operacion?id={id_registro}", timeout=5)
        if resp.status_code == 200:
            bot.answer_callback_query(call.id, "Reintentando...")
        else:
            bot.answer_callback_query(call.id, resp.json().get("error", "Error al reintentar"))
    except requests.RequestException as e:
        bot.answer_callback_query(call.id, "Error de conexión con la API")


# CONFIGURACIONES DEL BOT PARA QUE SIGA CORRIENDO
bot.set_update_listener(listener)

#bot.set_my_commands([BotCommand("start","inicio de los comandos"),BotCommand("listado","listado de los comandos")])

print('Listener cargado.')
print("Jaime inició!")
bot.infinity_polling()