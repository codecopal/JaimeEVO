import requests
import os
import json

# URL del endpoint local
url = 'http://127.0.0.1:80/recibir_operacion'
oDir = r"C:\Users\mesaza\Documents\Desarrollo\Nexo\eniac\back\jsons operaciones" 
files = os.listdir(oDir)
print(files)
print("procesando peticion")

for file in files:
    if file == "14-TURNOS.json":
        with open(oDir + "\\" + file, 'r') as json_file:
            data = json.load(json_file)
            """
            for operacion in data["comanda"]:
                print(operacion["operacion"])
            """
            # Realizar el request POST
            response = requests.post(url, json=data)

# Verificar el resultado del request
if response.status_code == 200:
    print("Request enviado con éxito.")
    print("Respuesta:", response.json())
else:
    print("Error al enviar el request. Código de estado:", response.status_code)
    print("Detalles:", response.text)