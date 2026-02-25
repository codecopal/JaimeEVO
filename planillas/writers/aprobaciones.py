"""
Writer OOP para la planilla de APROBACIONES.
Delega en la lógica existente de tools_planillas.tools_aprobaciones.
"""
from typing import Optional

from planillas.base import ContextoComanda, PlanillaWriter
from tools_planillas.tools_aprobaciones import subir_operacion_planilla_aprobaciones


class PlanillaAprobaciones(PlanillaWriter):
    """Escribe la comanda completa en la planilla de aprobaciones (una fila por comanda)."""
    nombre_planilla = "aprobaciones"

    @property
    def nombre(self) -> str:
        return self.nombre_planilla

    def escribir(self, ctx: ContextoComanda) -> Optional[str]:
        """
        Sube la comanda a la planilla de aprobaciones.
        Se usa una vez por comanda (no por operación). ctx.operacion puede ser cualquiera.
        """
        data_json = ctx.data_json
        celda = subir_operacion_planilla_aprobaciones(
            ctx.operador,
            ctx.cliente,
            data_json,
        )
        return celda
