"""
Writer OOP para la planilla de CRIPTO.
Delega en tools_planillas.tools_cripto.cargar_op_cripto_planilla.
"""
from typing import Optional

from planillas.base import ContextoComanda, PlanillaWriter
from tools_planillas.tools_cripto import cargar_op_cripto_planilla


class PlanillaCripto(PlanillaWriter):
    nombre_planilla = "cripto"

    @property
    def nombre(self) -> str:
        return self.nombre_planilla

    def escribir(self, ctx: ContextoComanda) -> Optional[str]:
        operacion_raw = ctx.operacion_raw()
        result = cargar_op_cripto_planilla(
            ctx.operador,
            ctx.cliente,
            operacion_raw,
            ctx.data_json,
            necesita_aprobacion=ctx.necesita_aprobacion,
        )
        return result
