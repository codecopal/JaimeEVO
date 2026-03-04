import telebot

# Importar variables de configuración desde config.py
from staging_routes.config import (
    TELEGRAM_TOKEN,
    TELEGRAM_TOKEN2,
    TELEGRAM_TOKEN3,
    TELEGRAM_TOKEN4,
    LINK_CHAT,
    LINK_CHAT2,
    LINK_CHAT3,
    CAMBIOS_GROUP_ID,
    CHEQUES_GROUP_ID,
    TURNOS_GROUP_ID,
    LOGISTICA_GROUP_ID,
    CRIPTO_GROUP_ID,
    COMEX_GROUP_ID,
    TESO_GROUP_ID,
    PROVEEDORES_GROUP_ID,
    PAGOS_ENTRE_CLIENTES_ARS,
    COMEX_4_GROUP_ID,
    BODY_GROUP_ID,
    STATS_ID,
    ALERTA_CUENTA_CORRIENTE_NUEVA_OPERACION,
    NOTIFICACIONES_CC_GROUP_ID,
    MONITOREO_ERRORES_GROUP_ID,
)

#Telegram API keys
token = TELEGRAM_TOKEN
token2 = TELEGRAM_TOKEN2
token3 = TELEGRAM_TOKEN3
token4 = TELEGRAM_TOKEN4

#Links de chats
link_chat = LINK_CHAT
link_chat2 = LINK_CHAT2
link_chat3 = LINK_CHAT3

#Rutas de grupos
cambio_unicamente_group_id = CAMBIOS_GROUP_ID
confirmaciones_group_id = ''
comisiones_group_id = '-840140966'  # Mantener si no está en config

#- Cheques
cheques_group_id = CHEQUES_GROUP_ID

#-Depositos
depositos_group_id = "-4827363852"


#-Turnos 
turno_rio2_lista_espera_group_id = '-4537773489'
turno_rio2_tesoreria_group_id = "-4730869889"
#-1turno_esmeralda_lista_espera_group_id = no hay, se centraliza todo en el mismo grupo
turno_esmeralda_tesoreria_group_id = "-1002685451611"

#-Turnos 
turno_rio400_group_id= "-1002685451611"  # Mantener si no está en config
turno_esmeralda_group_id = TURNOS_GROUP_ID  # Usar TURNOS_GROUP_ID como base
turno_mun_group_id = "-4639836102"

#-Logistica
logistica_group_id = LOGISTICA_GROUP_ID

#-Cripto
cripto_group_id = CRIPTO_GROUP_ID

#-TT nacional
tt_nacional_group_id = "-1002639511223"

#-TT internacional
tt_internacional_group_id = "-4691062933"

#- Proveedores
pedidos_proveedores_group_id = PROVEEDORES_GROUP_ID

#- Pagos entre clientes
pagos_entre_clientes_usd = "-628506370"  # Mantener si no está en config
pagos_entre_clientes_ars = PAGOS_ENTRE_CLIENTES_ARS

#- Comex
comex_4_group_id = COMEX_4_GROUP_ID





#Rutas stats telegram
body_group_id = BODY_GROUP_ID
stats_id = STATS_ID
alerta_cuenta_corriente_nueva_operacion = ALERTA_CUENTA_CORRIENTE_NUEVA_OPERACION
# ID del grupo NOTIFICACIONES CC (sin espacios); el bot debe ser miembro del grupo
notificaciones_cc_group_id = (NOTIFICACIONES_CC_GROUP_ID or "").strip()

# Monitoreo de errores (configurable por .env)
monitoreo_errores_group_id = (MONITOREO_ERRORES_GROUP_ID or "").strip() or "-5105182825"


bot = telebot.TeleBot(token)
bot2 = telebot.TeleBot(token2)

operadores_jaime = {
    "Mariano cop (nuevo) - palco26": [5629086776,"palco26"],
    'Tomas Op - palco12': [1657975921, 'palco12'],
    'Manuel - palco24': [802463196, 'palco24'],
    'Pela - Palco01': [848772051, 'Palco01'],
    'Mauri Palco 10 - palco10': [994107908, 'palco10'],
    'Tomy - opencripto': [603769110, 'opencripto'],
    'Nico L - palco106': [5005020068, 'palco106'],
    'Nico - cryptography20': [928282296, 'cryptography20'],
    'CR Group - cryptography20': [928282296, 'cryptography20'],
    'Adrian - Adrican66': [905389677, 'Adrican66'],
    'A.c - Adrican66': [905389677, 'Adrican66'],
    'Marina - palco188': [1536003693, 'palco188'],
    'Toto - Palco13': [1192194997, 'Palco13'],
    'Daryl - Palco666': [313333974, 'Palco666'],
    'Dary Rospen Laboral - Palco666' : [313333974, 'Palco666'],
    'Karina - Palco06': [1493200516, 'Palco06'],
    'Orne - palco117': [5405044822, 'palco117'],
    'Nicof - Palco08': [893190436, 'Palco08'],
    'Nat - natlaboral':[6802249534, 'natycop'], # este es el nuevo
    'Naty - natycop': [556184851, 'natycop'], # este es el viejo que no se usa mas
    'Lorena - palco43': [1685209681, 'palco43'],
    'Logis✨ - Palco05': [835551049, 'Palco05'],
    'Cryptoqu4nt - cryptoqu4nt': [897309634, 'cryptoqu4nt'],
    'Nacho - palco51': [1452200593, 'palco51'],
    'Sergio - palco107': [5003515840, 'palco107'],
    'Mica 🇧🇷 - palco15': [1626073995, 'palco15'],
    'Tom - cryptography21': [993403626, 'cryptography21'],
    'Sebastian - palco28': [1547817634, 'palco28'],
    'Pam - Palco42': [1457934138, 'Palco42'],
    'Ro - Palco19': [1672020080, 'Palco19'],
    'Ivan - palco122': [5600462347, 'palco122'],
    'Lola - palco108': [2146742584, 'palco108'],
    'Milagros - palco33':[5801036025 , 'palco33'],
    'Andres - Palco133': [330169042, 'Palco133'],
    'Erk - ironman_67': [14367266, 'ironman_67'],
    'Santi - palco105': [5004290434, 'palco105'],
    'Ja-bb - Palco09': [615331840, 'Palco09'],
    'Ale cop - palco36': ['', 'palco36'],
    'Nic siste - palco29': [5680955215, 'palco29'],
    'Nico M - palco30': [5873132319, 'palco30'],
    'Alejandro - palco17': [1695573494, 'palco17'],
    'Mari - Palco0': ['', 'Palco0'],
    'Mica 🇧🇷 - garotinha_palco15': ['', 'garotinha_palco15'],
    'Ale - palco35': [6079853273, 'palco35'],
    'Juan Manuel - palco25':[6458552032,'palco25'],
    'Mariano - palco25':[6458552032,'palco25'],
    'Andrea - palco113':[5110949714,'palco113'],
    'Flor - palco109':[5029978257,'palco109'],   
    'Gaston - palco80':[7256715577,'palco80'],
    'Santiago L - palco40':[1677330523,'palco40'],
    'Mariano - palco62':[7282559120,'palco62'],
    'SIL👀 - Palco03':[819215431,'Palco03']
}      




#Rutas a confirmar
"""
ttusd_group_id = '-849441483'

copalcito_group_id = '-701669642'
pagos_clientes_group_id = '-776146095'
factura_group_id = '-647460490'
cheques_ara_group_id = '-790013058'
tesoreria_group_id = '-672067724'
test_group_id = '-869744378'
aprobacion_retiros = '-655080685'
aprobacion_tts = '-734168214'

lista_espera_premium_id = '-643317677'

aprobacion_retiros_prioridad = '-863940178'
loros = '-820052408'
validadores_cripto_group_id = '-776898336'

confirmaciones_automaticas = ''
tesoreria_lib_group_id = '-955025005'
pase_cuentas_group_id = '-968330046' #ES EL DE PRODUCCION
tesoreria_rio2_id = 
pagos_clientes_ars_group_id = "-4166665279"
lista_espera_rio2_id= ''

#--------- TURNOS -------------
turnos_libertador = '-4029616005'#staging
turnoRio2_group_id = '-4033200389'
turnos_group_id = '-608024770'
turnosEsmeralda_group_id = '-4032828364'
turnos296_group_id = '-728778425'
turnos_mun_id = '-4132368376'

marisa = '2120750211' # del laburo
matias =  '1547817634'# personal
sebita = "1547817634"
grupo_operadores = '-470834121'
"""