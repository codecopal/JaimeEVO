import ast

def imprimir_comanda_bonita(data, nivel=0):
    sangria = "  " * nivel  # Dos espacios por nivel

    if isinstance(data, dict):
        for clave, valor in data.items():
            if isinstance(valor, (dict, list)):
                print(f"{sangria}📂 {clave.upper()}:")
                imprimir_comanda_bonita(valor, nivel + 1)
            else:
                print(f"{sangria}- {clave.title()}: {valor}")
    
    elif isinstance(data, list):
        for i, item in enumerate(data, 1):
            print(f"{sangria}🔸 Item {i}:")
            imprimir_comanda_bonita(item, nivel + 1)
    else:
        print(f"{sangria}{data}")

def imprimir_comanda_desde_string(cadena_comanda):
    """
    Recibe un string que representa un dict (comanda) y lo imprime en formato bonito usando imprimir_comanda_bonita().
    """
    try:
        comanda = ast.literal_eval(cadena_comanda)
    except Exception as e:
        print(f"❌ Error al interpretar la cadena: {e}")
        return

    print("\n📋 COMANDA \n" + "-" * 40)
    imprimir_comanda_bonita(comanda)
    print("-" * 40 + "\n")



