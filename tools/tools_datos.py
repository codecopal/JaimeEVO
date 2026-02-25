import ast
import nums_from_string

from staging_routes.vars import diccionario_monedas
from tools.tools_general import imprimir_comanda_desde_string

def convertir_string_a_dicc(test_string):
    
    new_dict = ast.literal_eval(test_string)
    return new_dict

def sacar_numeros_aprobacion(x):
    if x != None:
        str = x.replace('.', '').replace(',','.') 
        listx =nums_from_string.get_nums(str)
        int = list(listx)

        return int
    else:
        return []

def sacar_monedas(string_monedas):
    list_with_monedas = []

    string_monedas = string_monedas.upper()
    
    for monedas_a_detectar in diccionario_monedas.keys():
        if monedas_a_detectar in string_monedas:    
            string_monedas.replace(monedas_a_detectar,f" {diccionario_monedas[monedas_a_detectar]} ")
    
    words_monedas = string_monedas.split()

    for x in words_monedas:
        if x in diccionario_monedas.keys():
            string_monedas = string_monedas.replace(x,"")
            list_with_monedas.append(diccionario_monedas[x])       

    return list_with_monedas

def depurar_dict(id_registro,data_json):
    
    data = ast.literal_eval(data_json.replace("None","''"))

    new_data = {
        "operador": data["operador"],
        "cliente": data["cliente"],
        "comanda": []
    }

    for operacion in data["comanda"]:
        
        new_dict_comanda = {
            "operacion":operacion["operacion"],
            "detalles": {}
        }    
        
        for key in operacion["detalles"].keys():
            
            if key != "imagenes":
                new_dict_comanda["detalles"][key] = operacion["detalles"][key]

        new_data["comanda"].append(new_dict_comanda)

    new_data["impasse"] = data.get("impasse","")
    
    new_data["ID REGISTRO"] = id_registro

    imprimir_comanda_desde_string(str(new_data))
    # print(new_data)
    return new_data