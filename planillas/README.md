# Planillas (OOP)

Capa de escritura en planillas de Google con interfaz unificada y registro por tipo de operación.

## Estructura

- **base.py**: `PlanillaWriter` (interfaz), `ContextoComanda` (operador, cliente, comanda, operación, flags).
- **registry.py**: Reglas de “necesita aprobación” y registro de writers por tipo de operación (`CRIPTO`, `CAMBIO`, etc.).
- **writers/**: Implementaciones (`PlanillaAprobaciones`, `PlanillaCripto`, `PlanillaCambio`). Cada una delega en la lógica existente de `tools_planillas`.

## Seguimiento de comandas

- Cada comanda (`core.comandas.Comanda`) tiene `ids_planillas: dict` (ej. `{"aprobaciones": "12", "cripto": "C20"}`).
- Tras escribir en una planilla, se llama a `comanda.registrar_id_planilla(nombre_planilla, id_celda)`.
- Para consultar: `comanda.resumen_seguimiento()` devuelve `id_registro`, `operador`, `cliente`, `tipos_operacion`, `ids_planillas`.
- En el flujo, `data_json["_ids_planillas"]` se rellena con el mismo dict para compatibilidad.

## Añadir un nuevo writer

1. Crear en `writers/` una clase que herede de `PlanillaWriter`, con `nombre_planilla` (str) y `escribir(ctx: ContextoComanda) -> Optional[str]`.
2. En `registry.py`, en `_registrar_writers_default()`, registrar: `reg.registrar("TIPO_OPERACION", MiPlanillaWriter)`.
3. Si ese tipo debe ir siempre a aprobaciones, añadir en `registry.py` la regla en `necesita_aprobacion_comanda` (o en `_regla_*`).

## Reglas de aprobación

Centralizadas en `planillas.registry.necesita_aprobacion_comanda(data_json)`.  
`tools.tools_puente.definir_necesita_aprobacion` delega aquí para mantener una única fuente de verdad.
