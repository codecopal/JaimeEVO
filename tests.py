d = {
    "cliente": "33 - UNER",
    "comanda": [
        {
            "id": "TURNOS_2",
            "operacion": "TURNO",
            "detalles": {
                "sucursal": "Esmeralda",
                "quienVa": "Seba",
                "dni": "112331231",
                "fecha": "2025-04-28",
                "hora": "11:00",
                "importes": [
                    {
                        "tipoOperacion": "TRAE",
                        "importe": "13,123.00",
                        "moneda": "EU",
                        "cheques": True
                    },
                    {
                        "tipoOperacion": "RETIRA",
                        "importe": "46,544.00",
                        "moneda": "ARS",
                        "cheques": True
                    }
                ],
                "cochera": ,
                "comisionista": "",
                "clienteComisionista": "",
                "cotizacionComisionista": " ",
                "observaciones": ""
            }
        }
    ],
    "impasse": {
        "origen": "SALDO_EN_CUENTA",
        "detalle": "-"
    }
}

from tools.tools_resumenes import generar_resumen_operacion_turno

print(generar_resumen_operacion_turno("seba","seba",d["comanda"][0]))

