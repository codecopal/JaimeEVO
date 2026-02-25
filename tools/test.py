d = {
    "operador": "SISTEMAS",
    "cliente": "48 - TOMAS VERNET",
    "comanda": [
        {
            "operacion": "TURNO",
            "detalles": {
                "sucursal": "Rio 400",
                "quienVa": "Juan",
                "dni": "12312512",
                "fecha": "2025-01-14",
                "hora": "10:00",
                "importes": [
                    {
                        "tipoOperacion": "RETIRA",
                        "importe": "215,123.00",
                        "moneda": "REAL"
                    },
                    {
                        "tipoOperacion": "TRAE",
                        "importe": "215,123.00",
                        "moneda": "PESOS"
                    }
                ],
                "cochera": {
                    "patente": "abc 123",
                    "ubicacion": "fiat cronos"
                },
                "comisionista": "",
                "clienteComisionista": "",
                "cotizacionComisionista": "",
                "observaciones": "observacionesGralTURNOS_4"
            }
        }
    ],
    "impasse": {
        "origen": "SALDO_EN_FONDO"
    }
}

importes = d["comanda"][0]["detalles"]["importes"]
print(importes)

print("".join(f"* Trae: {i.get('importe', 'N/A')} {i.get('moneda', 'N/A')}\n" for i in importes if i["tipoOperacion"] == "TRAE" ))
print("".join(        f"* Retira: {i.get('importe', 'N/A')} {i.get('moneda', 'N/A')}\n" for i in importes if i["tipoOperacion"] == "RETIRA"))
