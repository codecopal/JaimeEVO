"""
Sistema de configuración por entorno usando archivos .env
REQUIERE que ENIAC_ENV esté establecido antes de importar este módulo
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Obtener el entorno desde variable de entorno - ES REQUERIDO
ENV = os.getenv('ENIAC_ENV')
if not ENV:
    print("=" * 60)
    print("ERROR: ENIAC_ENV no está establecido")
    print("=" * 60)
    print("Debes especificar el entorno al ejecutar el script:")
    print("  python arranque.py production")
    print("  python arranque.py staging")
    print("=" * 60)
    sys.exit(1)

# Limpiar espacios en blanco y convertir a minúsculas
ENV = ENV.strip().lower()

# Validar que el entorno sea válido
if ENV not in ['production', 'staging']:
    print("=" * 60)
    print(f"ERROR: Entorno '{ENV}' no es válido")
    print("=" * 60)
    print("Entornos válidos: 'production', 'staging'")
    print("=" * 60)
    sys.exit(1)

# Ruta base del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar el archivo .env correspondiente
env_file = BASE_DIR / f'.env.{ENV}'

if not env_file.exists():
    print("=" * 60)
    print(f"ERROR: No se encontró el archivo .env.{ENV}")
    print("=" * 60)
    print(f"Ruta esperada: {env_file}")
    print("Por favor, crea el archivo .env.{ENV} con las variables necesarias")
    print("=" * 60)
    sys.exit(1)

load_dotenv(env_file)
print(f"[OK] Cargando configuracion desde: .env.{ENV}")

# Función helper para variables de entorno requeridas
def get_required_env(key: str) -> str:
    """Obtiene una variable de entorno requerida o lanza error si no existe"""
    value = os.getenv(key)
    if not value:
        print("=" * 60)
        print(f"ERROR: {key} no está definido en el archivo .env.{ENV}")
        print("=" * 60)
        print(f"Por favor, configura esta variable en tu archivo .env.{ENV}")
        print("=" * 60)
        sys.exit(1)
    return value

# Función helper para variables de entorno opcionales
def get_optional_env(key: str, default: str = '') -> str:
    """Obtiene una variable de entorno opcional, retorna default si no existe. Elimina espacios."""
    value = os.getenv(key)
    if value is None or value == '':
        return default
    return value.strip()

# Variables de entorno
ENVIRONMENT = get_required_env('ENVIRONMENT')

# NGROK
NGROK_URL = get_required_env('NGROK_URL')
NGROK_PORT = int(get_required_env('NGROK_PORT'))
API_PORT = int(get_required_env('API_PORT'))

# Base de datos - Siempre relativa a la raíz del proyecto (back/) para que funcione igual desde conexion/ o back/
DATABASE_PATH_ENV = get_required_env('DATABASE_PATH')
if os.path.isabs(DATABASE_PATH_ENV):
    DATABASE_PATH = Path(DATABASE_PATH_ENV)
else:
    DATABASE_PATH = (BASE_DIR / DATABASE_PATH_ENV).resolve()
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

IMG_DIR_ENV = get_required_env('IMG_DIR')
if os.path.isabs(IMG_DIR_ENV):
    IMG_DIR = Path(IMG_DIR_ENV)
else:
    IMG_DIR = (BASE_DIR / IMG_DIR_ENV).resolve()
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Telegram Tokens
TELEGRAM_TOKEN = get_required_env('TELEGRAM_TOKEN')
TELEGRAM_TOKEN2 = get_required_env('TELEGRAM_TOKEN2')
TELEGRAM_TOKEN3 = get_required_env('TELEGRAM_TOKEN3')
TELEGRAM_TOKEN4 = get_required_env('TELEGRAM_TOKEN4')

# Telegram Links
LINK_CHAT = get_required_env('LINK_CHAT')
LINK_CHAT2 = get_required_env('LINK_CHAT2')
LINK_CHAT3 = get_required_env('LINK_CHAT3')

# Telegram Group IDs - Algunas son opcionales con valores por defecto
CAMBIOS_GROUP_ID = get_optional_env('CAMBIOS_GROUP_ID', '-1002642898066')
CHEQUES_GROUP_ID = get_optional_env('CHEQUES_GROUP_ID', '-1002694280600')
TURNOS_GROUP_ID = get_optional_env('TURNOS_GROUP_ID', '-1002550188403')
LOGISTICA_GROUP_ID = get_optional_env('LOGISTICA_GROUP_ID', '-1002686347915')
CRIPTO_GROUP_ID = get_optional_env('CRIPTO_GROUP_ID', '-1002383476222')
COMEX_GROUP_ID = get_optional_env('COMEX_GROUP_ID', '')
TESO_GROUP_ID = get_optional_env('TESO_GROUP_ID', '-1002685451611')
PROVEEDORES_GROUP_ID = get_optional_env('PROVEEDORES_GROUP_ID', '-1002599283725')
PAGOS_ENTRE_CLIENTES_ARS = get_optional_env('PAGOS_ENTRE_CLIENTES_ARS', '-4166665279')
COMEX_4_GROUP_ID = get_optional_env('COMEX_4_GROUP_ID', '-1002577316393')
BODY_GROUP_ID = get_optional_env('BODY_GROUP_ID', '-635784161')
STATS_ID = get_optional_env('STATS_ID', '-4640647412')
ALERTA_CUENTA_CORRIENTE_NUEVA_OPERACION = get_optional_env('ALERTA_CUENTA_CORRIENTE_NUEVA_OPERACION', '-4833739558')
NOTIFICACIONES_CC_GROUP_ID = get_optional_env('NOTIFICACIONES_CC_GROUP_ID', '')
MONITOREO_ERRORES_GROUP_ID = get_optional_env('MONITOREO_ERRORES_GROUP_ID', '-5105182825')

# Google Sheets - Service Account Directory
SERVICE_ACCOUNT_DIR_ENV = get_required_env('SERVICE_ACCOUNT_DIR')
service_account_path = Path(SERVICE_ACCOUNT_DIR_ENV)
if service_account_path.is_absolute():
    SERVICE_ACCOUNT_DIR_PATH = service_account_path.resolve()
else:
    SERVICE_ACCOUNT_DIR_PATH = (BASE_DIR / SERVICE_ACCOUNT_DIR_ENV).resolve()

SERVICE_ACCOUNT_DIR = str(SERVICE_ACCOUNT_DIR_PATH)

# Google Sheets IDs - Requeridos desde .env
SAMPLE_SPREADSHEET_ID_CAMBIO = get_required_env('SAMPLE_SPREADSHEET_ID_CAMBIO')
SAMPLE_SPREADSHEET_ID_APROBACIONES = get_required_env('SAMPLE_SPREADSHEET_ID_APROBACIONES')
SAMPLE_SPREADSHEET_ID_TURNOS = get_required_env('SAMPLE_SPREADSHEET_ID_TURNOS')
SAMPLE_SPREADSHEET_ID_LOGISTICAS = get_required_env('SAMPLE_SPREADSHEET_ID_LOGISTICAS')
SAMPLE_SPREADSHEET_ID_CRIPTO = get_required_env('SAMPLE_SPREADSHEET_ID_CRIPTO')
SAMPLE_SPREADSHEET_ID_COMEX = get_required_env('SAMPLE_SPREADSHEET_ID_COMEX')
SAMPLE_SPREADSHEET_ID_TESO = get_required_env('SAMPLE_SPREADSHEET_ID_TESO')
SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES = get_required_env('SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES')
SAMPLE_SPREADSHEET_ID_TTARS = get_required_env('SAMPLE_SPREADSHEET_ID_TTARS')
SAMPLE_SPREADSHEET_ID_BD = get_required_env('SAMPLE_SPREADSHEET_ID_BD')

# Service Account Files - Construir rutas absolutas
# En entorno staging, usar los service accounts DEMO en lugar de los específicos
if ENV == 'staging':
    print("Entrando a staging")
    # Para staging, usar los service accounts DEMO
    SERVICE_ACCOUNT_JAIME_EVO_DEMO1 = str(SERVICE_ACCOUNT_DIR_PATH / 'JaimeEvoDEMO1.json')
    SERVICE_ACCOUNT_JAIME_EVO_DEMO2 = str(SERVICE_ACCOUNT_DIR_PATH / 'JaimeEvoDEMO2.json')
    SERVICE_ACCOUNT_JAIME_EVO_DEMO3 = str(SERVICE_ACCOUNT_DIR_PATH / 'JaimeEvoDEMO3.json')
    
    BD_ENIAC_2 = SERVICE_ACCOUNT_JAIME_EVO_DEMO1
    SERVICE_ACCOUNT_JAIME_CAMBIO = SERVICE_ACCOUNT_JAIME_EVO_DEMO1
    SERVICE_ACCOUNT_JAIME_APROBACIONES_UPLOAD = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_APROBACIONES_REVIEW = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_TURNOS_UPLOAD = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_TURNOS_REVIEW = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_LOGISTICAS_UPLOAD = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
    SERVICE_ACCOUNT_JAIME_LOGISTICAS_REVIEW = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
    SERVICE_ACCOUNT_JAIME_CRIPTO_UPLOAD = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
    SERVICE_ACCOUNT_JAIME_CRIPTO_REVIEW = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
    SERVICE_ACCOUNT_JAIME_COMEX = SERVICE_ACCOUNT_JAIME_EVO_DEMO1
    SERVICE_ACCOUNT_JAIME_TESO_LOGIS = SERVICE_ACCOUNT_JAIME_EVO_DEMO1
    SERVICE_ACCOUNT_JAIME_PEDIDOPROVEEDORES_UPLOAD = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_PROVEEDORES_EFECTIVO = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_PROVEEDORES_CABLES = SERVICE_ACCOUNT_JAIME_EVO_DEMO2
    SERVICE_ACCOUNT_JAIME_TT_ARS = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
    SERVICE_ACCOUNT_JAIME_CUIT_REVIEW_FILE = SERVICE_ACCOUNT_JAIME_EVO_DEMO3
else:
    print("Entrando a producción")
    # Para producción, usar los service accounts específicos
    BD_ENIAC_2 = str(SERVICE_ACCOUNT_DIR_PATH / 'BD_ENIAC_2.json')
    SERVICE_ACCOUNT_JAIME_CAMBIO = str(SERVICE_ACCOUNT_DIR_PATH / 'COMPRA_Y_VENTA_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_APROBACIONES_UPLOAD = str(SERVICE_ACCOUNT_DIR_PATH / 'APROBACIONES_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_APROBACIONES_REVIEW = str(SERVICE_ACCOUNT_DIR_PATH / 'APROBACIONES_4.0_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_TURNOS_UPLOAD = str(SERVICE_ACCOUNT_DIR_PATH / 'JAIME_TURNOS_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_TURNOS_REVIEW = str(SERVICE_ACCOUNT_DIR_PATH / 'JAIME_TURNOS_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_LOGISTICAS_UPLOAD = str(SERVICE_ACCOUNT_DIR_PATH / 'LOGISTICA_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_LOGISTICAS_REVIEW = str(SERVICE_ACCOUNT_DIR_PATH / 'LOGISTICA_4.0_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_CRIPTO_UPLOAD = str(SERVICE_ACCOUNT_DIR_PATH / 'MARTINEZA_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_CRIPTO_REVIEW = str(SERVICE_ACCOUNT_DIR_PATH / 'MARTINEZA_4.0_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_COMEX = str(SERVICE_ACCOUNT_DIR_PATH / 'COMEX_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_TESO_LOGIS = str(SERVICE_ACCOUNT_DIR_PATH / 'CAJA_4.0_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_PEDIDOPROVEEDORES_UPLOAD = str(SERVICE_ACCOUNT_DIR_PATH / 'PROVEEDORES_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_PROVEEDORES_EFECTIVO = str(SERVICE_ACCOUNT_DIR_PATH / 'PROVEEDORES_4.0_REVIEW_2.json')
    SERVICE_ACCOUNT_JAIME_PROVEEDORES_CABLES = str(SERVICE_ACCOUNT_DIR_PATH / 'PROVEEDORES_4.0_REVIEW.json')
    SERVICE_ACCOUNT_JAIME_TT_ARS = str(SERVICE_ACCOUNT_DIR_PATH / 'COMPROBANTES_4.0_UPLOAD.json')
    SERVICE_ACCOUNT_JAIME_CUIT_REVIEW_FILE = str(SERVICE_ACCOUNT_DIR_PATH / 'COMPROBANTES_4.0_REVIEW_2.json')

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Variable base_dir para uso en otros módulos
base_dir = str(BASE_DIR)

# Log de configuración al iniciar
print("\n" + "*" * 60)
print(f"CONFIGURACION - Entorno: {ENVIRONMENT.upper()}")
print("*" * 60)
print(f"Base de datos: {DATABASE_PATH}")
print(f"Directorio de imágenes: {IMG_DIR}")
print(f"Service Accounts: {SERVICE_ACCOUNT_DIR}")
print("*" * 60 + "\n")
