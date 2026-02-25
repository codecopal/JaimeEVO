"""
Capa OOP para escritura en planillas de Google.
Cada tipo de planilla implementa PlanillaWriter; el Registry centraliza
qué planillas usa cada tipo de operación y las reglas de aprobación.
"""
from planillas.base import PlanillaWriter, ContextoComanda
from planillas.registry import Registry, get_registry

__all__ = [
    "PlanillaWriter",
    "ContextoComanda",
    "Registry",
    "get_registry",
]
