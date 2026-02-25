"""
Modelos de dominio: Comanda y Operacion.
La Comanda agrupa contexto (operador, cliente, id_registro) y permite
seguimiento sencillo mediante ids_planillas (ej. aprobaciones -> fila, cripto -> celda).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Operacion:
    """
    Una operación individual dentro de una comanda (ej. CRIPTO, CAMBIO).
    Mantiene el dict crudo para compatibilidad con código existente.
    """
    raw: Dict[str, Any]  # dict con "operacion", "detalles", etc.

    @property
    def tipo(self) -> str:
        return self.raw.get("operacion", "N/A")

    @property
    def detalles(self) -> dict:
        return self.raw.get("detalles", {})

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw.get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]


@dataclass
class Comanda:
    """
    Comanda completa: id de registro, operador, cliente y lista de operaciones.
    Incluye ids_planillas para seguimiento: {"aprobaciones": "12", "cripto": "C20", ...}.
    """
    id_registro: Optional[int]
    operador: str
    cliente: str
    operaciones: List[Operacion]
    raw: Dict[str, Any]  # data_json completo (comanda como lista de dicts)
    ids_planillas: Dict[str, str] = field(default_factory=dict)  # nombre_planilla -> id/celda/fila

    @classmethod
    def desde_data_json(cls, id_registro: Optional[int], data_json: Dict[str, Any]) -> "Comanda":
        """Construye una Comanda a partir del data_json (como llega del API/puente)."""
        comanda_list = data_json.get("comanda") or []
        operaciones = [Operacion(raw=op) for op in comanda_list if isinstance(op, dict)]
        return cls(
            id_registro=id_registro,
            operador=data_json.get("operador", ""),
            cliente=data_json.get("cliente", ""),
            operaciones=operaciones,
            raw=data_json,
        )

    @property
    def tipos_operacion(self) -> List[str]:
        return [op.tipo for op in self.operaciones]

    def tiene_operacion(self, tipo: str) -> bool:
        return tipo in self.tipos_operacion

    def registrar_id_planilla(self, nombre_planilla: str, id_celda: str) -> None:
        """Registra un ID de fila/celda en una planilla para seguimiento."""
        self.ids_planillas[nombre_planilla] = id_celda

    def id_en_planilla(self, nombre_planilla: str) -> Optional[str]:
        """Devuelve el ID registrado en la planilla, o None."""
        return self.ids_planillas.get(nombre_planilla)

    def to_data_json(self) -> Dict[str, Any]:
        """Devuelve el dict listo para usar donde se espere data_json (incluye ids_planillas si se usan)."""
        out = dict(self.raw)
        if self.ids_planillas:
            out["_ids_planillas"] = dict(self.ids_planillas)
        return out

    def resumen_seguimiento(self) -> Dict[str, Any]:
        """
        Resumen para seguimiento: id_registro e IDs en cada planilla.
        Permite rastrear la comanda por registro y por fila/celda en cada hoja.
        """
        return {
            "id_registro": self.id_registro,
            "operador": self.operador,
            "cliente": self.cliente,
            "tipos_operacion": self.tipos_operacion,
            "ids_planillas": dict(self.ids_planillas),
        }
