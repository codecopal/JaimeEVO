"""
Crea un registro de prueba en estado ERROR para testear POST /reintentar_operacion.
Ejecutar desde la raíz del back con ENIAC_ENV cargado (ej. python arranque.py staging antes, o setear ENIAC_ENV).

Uso:
  cd back
  set ENIAC_ENV=staging   # Windows
  python scripts/crear_registro_error_test.py

Luego en Postman: POST http://localhost:80/reintentar_operacion?id=<ID_impreso>
"""
import os
import sys

# Asegurar entorno antes de imports que usan config
if "ENIAC_ENV" not in os.environ:
    os.environ["ENIAC_ENV"] = "staging"

# Raíz del back en path para imports
_back_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _back_root not in sys.path:
    sys.path.insert(0, _back_root)

from staging_routes.db_routes import conn
from tools_db.tablas_gral import insertar_registro_gral
from tools.tools_tiempo import get_actual_date


def main():
    fake_comanda = '{"operador":"TEST","cliente":"TEST","comanda":[]}'
    id_nuevo = insertar_registro_gral(conn, get_actual_date(), fake_comanda, "-")
    c = conn.cursor()
    c.execute("UPDATE registro_gral SET status = 'ERROR' WHERE id = ?", (id_nuevo,))
    conn.commit()
    print(f"Registro de prueba creado con status ERROR.")
    print(f"ID para reintentar: {id_nuevo}")
    print(f"Postman: POST http://localhost:80/reintentar_operacion?id={id_nuevo}")
    return id_nuevo


if __name__ == "__main__":
    main()
