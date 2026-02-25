"""
Writer OOP para la planilla de CAMBIO.
Delega en tools_planillas.tools_cambio.cargar_op_cambio_planilla.
"""
from typing import Optional

from planillas.base import ContextoComanda, PlanillaWriter
from tools_planillas.tools_cambio import cargar_op_cambio_planilla


class PlanillaCambio(PlanillaWriter):
    nombre_planilla = "cambio"

    @property
    def nombre(self) -> str:
        return self.nombre_planilla

    def escribir(self, ctx: ContextoComanda) -> Optional[str]:
        operacion_raw = ctx.operacion_raw()
        return cargar_op_cambio_planilla(ctx.cliente, operacion_raw)
