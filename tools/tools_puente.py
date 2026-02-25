def definir_encabezado(data):
    #funcion para hacer el header de la comanda similar con el nuevo puente
    if data['cliente'] != '':
        encabezado =  '* Operador: ' + data['operador'] + '\n* Cuenta Cliente: ' + data['cliente'] + '\n\n'
    else:
        encabezado =  '* Operador: ' + data['operador'] + '\n\n'
    
    return encabezado

def necesita_aclaracion_credito(data_json):
    return False
    
def definir_necesita_aprobacion(data_json):
    """
    Delega en planillas.registry (reglas centralizadas).
    Mantiene la firma para compatibilidad con llamadores existentes.
    """
    from planillas.registry import necesita_aprobacion_comanda
    return necesita_aprobacion_comanda(data_json)

