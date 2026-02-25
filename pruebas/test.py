# Librerias de manejo de datos
import ast
import time
# Librerias de manejo de base de datos
from tools_db.tablas_gral import obtener_registros_gral_pendientes, actualizar_registro_gral_a_grupos
# Conexion hacia la base de datos
from staging_routes.db_routes import conn
# Libreria para procesar el registro hacia los grupos
from puente.proceso_puente import start_puente

id_registro = 227
data = str({'operador': 'SISTEMAS', 'cliente': '2 - GILAD', 'comanda': [{'operacion': 'CAMBIO', 'detalles': {'tipo': 'COMPRA', 'importe': '123.000', 'monedaA': 'EUR', 'cotizacion': '0.10', 'cantidad': '12.000', 'monedaB': 'ARS', 'comisionista': '', 'clienteComisionista': '', 'cotizacionComisionista': '', 'diferenciaMercado': '12312', 'btnSemaforo': '', 'observacion': ''}}]})

start_puente(id_registro,data)