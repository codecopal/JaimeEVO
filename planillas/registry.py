"""
Registry: centraliza qué planillas escribe cada tipo de operación
y qué operaciones requieren aprobación (van a planilla de aprobaciones).
"""
from __future__ import annotations
import logging
from typing import Dict, List, Type

from planillas.base import PlanillaWriter

logger = logging.getLogger(__name__)

# Tipo de operación -> lista de clases PlanillaWriter que deben recibir la operación
_WRITERS_POR_TIPO: Dict[str, List[Type[PlanillaWriter]]] = {}
# Instancias singleton por nombre (para no crear muchas conexiones)
_instancias: Dict[str, PlanillaWriter] = {}


def _regla_cripto(comanda_item: dict) -> bool:
    """CRIPTO: siempre requiere aprobación."""
    if comanda_item.get("operacion") != "CRIPTO":
        return False
    return True


def _regla_cheques(comanda_item: dict) -> bool:
    """CHEQUES: VENTA siempre; COMPRA con PECHO."""
    if comanda_item.get("operacion") != "CHEQUES":
        return False
    detalles = comanda_item.get("detalles", {})
    tipo = detalles.get("tipo", "N/A")
    gestion_pecho = detalles.get("gestionPecho", "N/A")
    if tipo == "VENTA":
        return True
    if tipo == "COMPRA" and gestion_pecho == "PECHO":
        return True
    return False


def _regla_operaciones_siempre_aprobacion(comanda_item: dict) -> bool:
    tipos_siempre = [
        "DEPOSITO BANCARIO",
        "RETIRO INTERNO",
        "PP - CRUCE ENTRE CLIENTES",
        "PP - DEPOSITO BANCARIO",
        "PP - EFECTIVO",
        "PP - TRANSFERENCIA",
        "TRANSFERENCIA INTERNACIONAL",
        "TRANSFERENCIA NACIONAL",
    ]
    return comanda_item.get("operacion") in tipos_siempre


def _regla_importes_adicionales(comanda_item: dict) -> bool:
    detalles = comanda_item.get("detalles", {})
    importes = detalles.get("importes") or []
    for ad in importes:
        if ad.get("tipoOperacion") in ("RETIRA", "PAGAMOS"):
            return True
    return False


def necesita_aprobacion_comanda(data_json: dict) -> bool:
    """
    Determina si la comanda (data_json) requiere pasar por planilla de aprobaciones.
    Mantiene la misma lógica que tools_puente.definir_necesita_aprobacion.
    """
    if "comanda" not in data_json or not isinstance(data_json["comanda"], list):
        return False
    for comanda_item in data_json["comanda"]:
        if not isinstance(comanda_item, dict):
            continue
        if _regla_cripto(comanda_item):
            logger.info("CRIPTO siempre requiere aprobación")
            return True
        if _regla_cheques(comanda_item):
            logger.info("CHEQUES (VENTA o COMPRA PECHO) requiere aprobación")
            return True
        if _regla_operaciones_siempre_aprobacion(comanda_item):
            logger.info("%s siempre requiere aprobación", comanda_item.get("operacion"))
            return True
        if _regla_importes_adicionales(comanda_item):
            logger.info("Operación con importe RETIRA/PAGAMOS requiere aprobación")
            return True
    return False


class Registry:
    """
    Registro de writers por tipo de operación.
    Permite registrar qué planillas reciben cada tipo y obtener los writers a usar.
    """

    def __init__(self) -> None:
        self._writers_por_tipo: Dict[str, List[Type[PlanillaWriter]]] = {}
        self._instancias: Dict[str, PlanillaWriter] = {}

    def registrar(self, tipo_operacion: str, writer_class: Type[PlanillaWriter]) -> None:
        """Registra un writer para un tipo de operación (ej. 'CRIPTO' -> PlanillaCripto)."""
        if tipo_operacion not in self._writers_por_tipo:
            self._writers_por_tipo[tipo_operacion] = []
        self._writers_por_tipo[tipo_operacion].append(writer_class)

    def get_writers_para_tipo(self, tipo_operacion: str) -> List[PlanillaWriter]:
        """Devuelve instancias de writers para este tipo (singleton por clase)."""
        writers: List[PlanillaWriter] = []
        for cls in self._writers_por_tipo.get(tipo_operacion, []):
            name = getattr(cls, "nombre_planilla", None) or cls.__name__
            if name not in self._instancias:
                self._instancias[name] = cls()
            writers.append(self._instancias[name])
        return writers

    def get_writers_aprobaciones(self) -> PlanillaWriter:
        """Devuelve el writer de aprobaciones (se usa una vez por comanda en preaprobación)."""
        from planillas.writers.aprobaciones import PlanillaAprobaciones
        name = PlanillaAprobaciones.nombre_planilla
        if name not in self._instancias:
            self._instancias[name] = PlanillaAprobaciones()
        return self._instancias[name]


_registry: Registry | None = None


def get_registry() -> Registry:
    global _registry
    if _registry is None:
        _registry = Registry()
        _registrar_writers_default(_registry)
    return _registry


def _registrar_writers_default(reg: Registry) -> None:
    """Registra los writers por tipo de operación."""
    from planillas.writers.cripto import PlanillaCripto
    from planillas.writers.cambio import PlanillaCambio

    reg.registrar("CRIPTO", PlanillaCripto)
    reg.registrar("CAMBIO", PlanillaCambio)
    # Otros tipos se pueden ir agregando aquí sin tocar proceso_puente
    # reg.registrar("LOGISTICA", PlanillaLogistica)
    # etc.
