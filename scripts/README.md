# Scripts

## crear_registro_error_test.py

Crea un registro en la tabla `registro_gral` con **status = ERROR** para poder probar el endpoint `POST /reintentar_operacion`.

### 1. Tener la API en marcha

Si al llamar al endpoint ves **ECONNREFUSED 127.0.0.1:80**, la API no está corriendo. Hay que levantarla antes.

**Opción A – Una sola consola (desde la carpeta `back`):**

```bash
set ENIAC_ENV=staging
set PYTHONPATH=%CD%
python conexion/api.py
```

Dejá esa consola abierta. La API y la base de datos usan la misma raíz (`back/`), así que el script y Postman verán los mismos registros.

**Opción B – Arranque completo:** desde `back`, ejecutá **`python arranque.py staging`**; se abrirá una consola con la API.

Si aparece error al usar el **puerto 80** (permisos en Windows), en `.env.staging` poné `API_PORT=5000` y usá en Postman `http://localhost:5000/...`.

### 2. Ejecutar el script (desde la carpeta `back`)

```bash
# Windows (cmd)
set ENIAC_ENV=staging
python scripts/crear_registro_error_test.py

# Windows (PowerShell)
$env:ENIAC_ENV="staging"
python scripts/crear_registro_error_test.py
```

El script imprime el **id** del registro. Usalo en Postman:

`POST http://localhost:<API_PORT>/reintentar_operacion?id=<id>`

(Reemplazá `<API_PORT>` por el valor de `API_PORT` en tu `.env.staging`, por ejemplo `80` o `5000`.)
