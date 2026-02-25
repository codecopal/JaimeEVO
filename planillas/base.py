"""
Base para writers de planillas: protocolo y contexto.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from core.comandas.models import Comanda, Operacion


@dataclass
class ContextoComanda:
    """
    Contexto pasado a cada PlanillaWriter al escribir.
    Incluye la comanda completa, la operación actual y flags de flujo.
    """
    comanda: "Comanda"
    operacion: "Operacion"
    necesita_aprobacion: bool = False
    esta_aprobado: bool = False

    @property
    def operador(self) -> str:
        return self.comanda.operador

    @property
    def cliente(self) -> str:
        return self.comanda.cliente

    @property
    def data_json(self) -> dict:
        """Dict crudo (data_json) para compatibilidad con lógica existente."""
        return self.comanda.raw

    def operacion_raw(self) -> dict:
        """Dict crudo de la operación (operacion["operacion"], operacion["detalles"])."""
        return self.operacion.raw


class PlanillaWriter(ABC):
    """
    Interfaz para escribir una operación/comanda en una planilla.
    Cada implementación conoce su hoja, credenciales y formato de columnas.
    """

    @property
    def nombre(self) -> str:
        """Nombre único de esta planilla (ej. 'aprobaciones', 'cripto') para seguimiento."""
        raise NotImplementedError

    @abstractmethod
    def escribir(self, ctx: ContextoComanda) -> Optional[str]:
        """
        Escribe en la planilla según el contexto.
        Returns:
            ID de fila/celda para seguimiento (ej. "12", "C20"), o None.
        """
        pass
