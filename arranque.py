import os
import sys
import subprocess

def abrir_consola(comando, directorio=None):
    cmd = f'start cmd /k "{comando}"'
    subprocess.Popen(cmd, cwd=directorio, shell=True)

# Obtener el entorno desde argumento o menú interactivo
if len(sys.argv) < 2:
    # Mostrar menú interactivo
    print("\n" + "=" * 60)
    print("  SELECCIONAR ENTORNO")
    print("=" * 60)
    print("  1 - Production")
    print("  2 - Staging")
    print("=" * 60)
    
    while True:
        try:
            opcion = input("\nSelecciona una opción (1 o 2): ").strip()
            
            if opcion == '1':
                entorno = 'production'
                break
            elif opcion == '2':
                entorno = 'staging'
                break
            else:
                print("Opción inválida. Por favor, ingresa 1 o 2.")
        except KeyboardInterrupt:
            print("\n\nOperación cancelada.")
            sys.exit(0)
        except EOFError:
            print("\n\nOperación cancelada.")
            sys.exit(0)
else:
    # Obtener el entorno desde argumento
    entorno = sys.argv[1].strip().lower()
    
    # Validar que el entorno sea válido
    if entorno not in ['production', 'staging']:
        print("=" * 60)
        print(f"ERROR: Entorno '{entorno}' no es válido")
        print("=" * 60)
        print("Entornos válidos: 'production', 'staging'")
        print("=" * 60)
        sys.exit(1)

# Establecer ENIAC_ENV antes de importar config (asegurarse de que no tenga espacios)
os.environ['ENIAC_ENV'] = entorno.strip()

# Importar configuración según el entorno (debe hacerse después de setear ENIAC_ENV)
from staging_routes.config import (
    NGROK_URL, NGROK_PORT, API_PORT, ENVIRONMENT, base_dir,
    SAMPLE_SPREADSHEET_ID_CAMBIO,
    SAMPLE_SPREADSHEET_ID_APROBACIONES,
    SAMPLE_SPREADSHEET_ID_TURNOS,
    SAMPLE_SPREADSHEET_ID_LOGISTICAS,
    SAMPLE_SPREADSHEET_ID_CRIPTO,
    SAMPLE_SPREADSHEET_ID_COMEX,
    SAMPLE_SPREADSHEET_ID_TESO,
    SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES,
    SAMPLE_SPREADSHEET_ID_TTARS,
    SAMPLE_SPREADSHEET_ID_BD
)

# Directorios base
base_dir = os.path.dirname(os.path.abspath(__file__))
procesos_dir = os.path.join(base_dir, "procesos")
conexion_dir = os.path.join(base_dir, "conexion")

# Comandos a ejecutar usando la configuración del entorno
gcomando1 = f"ngrok http --url={NGROK_URL} {NGROK_PORT}"
gcomando2 = f"set PYTHONPATH={base_dir} && set ENIAC_ENV={entorno} && python api.py"
gcomando3 = f"set ENIAC_ENV={entorno} && python main.py"
gcomando4 = f"set PYTHONPATH={base_dir} && set ENIAC_ENV={entorno}"  # Para procesos

print(f"\n{'='*60}")
print(f"  Iniciando entorno: {ENVIRONMENT.upper()}")
print(f"  NGROK URL: {NGROK_URL}")
print(f"  NGROK PORT: {NGROK_PORT}")
print(f"  API PORT: {API_PORT}")
if NGROK_PORT != API_PORT:
    print(f"  ⚠️  ADVERTENCIA: NGROK_PORT ({NGROK_PORT}) != API_PORT ({API_PORT})")
    print(f"     Ngrok debe apuntar al mismo puerto donde Flask escucha")
print(f"{'='*60}")

# Mostrar IDs de Google Sheets
print(f"\n{'='*60}")
print(f"  GOOGLE SHEETS IDs - Entorno: {ENVIRONMENT.upper()}")
print(f"{'='*60}")
print(f"  CAMBIO:              {SAMPLE_SPREADSHEET_ID_CAMBIO}")
print(f"  APROBACIONES:        {SAMPLE_SPREADSHEET_ID_APROBACIONES}")
print(f"  TURNOS:              {SAMPLE_SPREADSHEET_ID_TURNOS}")
print(f"  LOGISTICAS:          {SAMPLE_SPREADSHEET_ID_LOGISTICAS}")
print(f"  CRIPTO:              {SAMPLE_SPREADSHEET_ID_CRIPTO}")
print(f"  COMEX:               {SAMPLE_SPREADSHEET_ID_COMEX}")
print(f"  TESO:                {SAMPLE_SPREADSHEET_ID_TESO}")
print(f"  PEDIDOPROVEEDORES:   {SAMPLE_SPREADSHEET_ID_PEDIDOPROVEEDORES}")
print(f"  TTARS:               {SAMPLE_SPREADSHEET_ID_TTARS}")
print(f"  BD:                  {SAMPLE_SPREADSHEET_ID_BD}")
print(f"{'='*60}\n")

# Abrir consolas: ngrok + API (la API incluye workers que procesan la cola)
abrir_consola(gcomando1, conexion_dir)
abrir_consola(gcomando2, conexion_dir)
# main.py ya no se usa: el procesamiento es vía cola en la API

# Ejecutar los scripts de procesos
scripts = [
    "jaime_aprobaciones.py",
    "jaime_polling.py",
]

"""
    "jaime_proveedores_cables.py",
    "jaime_proveedores_efectivo.py",
    "jaime_cripto.py",
    "jaime_logistica.py",
"""

for script in scripts:
    # Establecer ENIAC_ENV antes de ejecutar Python para que los módulos lo lean correctamente
    comando = f"cd /d {procesos_dir} && {gcomando4} && python {script}"
    abrir_consola(comando, procesos_dir)
