# Herramientas para distintas
import datetime
import requests
import os
import zipfile

def descargar_archivo(url, nombre_archivo):
    """
    Descarga un archivo desde una URL y lo guarda localmente solo si no fue descargado hoy.
    
    Args:
        url (str): URL del archivo a descargar.
        nombre_archivo (str): Nombre con el que se guardará el archivo localmente.
    """
    try:
        # Verifica si el archivo ya existe
        if os.path.exists(nombre_archivo):
            # Obtiene la fecha de última modificación del archivo
            fecha_modificacion = datetime.datetime.fromtimestamp(os.path.getmtime(nombre_archivo)).date()
            fecha_actual = datetime.datetime.now().date()

            # Si la fecha de modificación es la actual, no descarga el archivo
            if fecha_modificacion == fecha_actual:
                print(f"El archivo {nombre_archivo} ya fue descargado hoy ({fecha_modificacion}). No se descargará nuevamente.")
                return
        
        # Realiza la solicitud GET para descargar el archivo
        respuesta = requests.get(url, stream=True)
        respuesta.raise_for_status()  # Lanza una excepción si ocurre un error

        # Guarda el archivo en modo binario
        with open(nombre_archivo, 'wb') as archivo:
            for bloque in respuesta.iter_content(chunk_size=8192):
                archivo.write(bloque)
        
        print(f"Archivo descargado y guardado como {nombre_archivo}")

    except requests.exceptions.RequestException as e:
        print(f"Error al descargar el archivo: {e}")

def procesar_zip(ruta_zip, nuevo_nombre_txt):
    """
    Extrae un archivo de un archivo ZIP y lo renombra a .txt.
    
    Args:
        ruta_zip (str): Ruta del archivo ZIP.
        nuevo_nombre_txt (str): Nuevo nombre del archivo TXT.
    """
    try:
        # Abre el archivo ZIP
        with zipfile.ZipFile(ruta_zip, 'r') as zip_ref:
            # Lista los archivos dentro del ZIP
            lista_archivos = zip_ref.namelist()
            print(f"Archivos dentro del ZIP: {lista_archivos}")
            
            # Extrae el archivo (supongamos que es el único archivo en el ZIP)
            archivo_tmp = lista_archivos[0]
            zip_ref.extract(archivo_tmp, '.')  # Extraer en el directorio actual
            
            # Verificar si el archivo destino ya existe
            nuevo_nombre = os.path.join('.', nuevo_nombre_txt)
            if os.path.exists(nuevo_nombre):
                print(f"El archivo {nuevo_nombre} ya existe. Será eliminado.")
                os.remove(nuevo_nombre)  # Eliminar el archivo existente
            
            # Renombra el archivo extraído
            os.rename(archivo_tmp, nuevo_nombre)
            print(f"Archivo renombrado a: {nuevo_nombre}")
    
    except Exception as e:
        print(f"Error procesando el archivo ZIP: {e}")

def buscar_cuit(cuit):
    if cuit == '-':
        return None
    with open('DB_cuits.txt', 'r') as archivo:
        lines = archivo.readlines()

    linea_referencia = 1

    print(f'Buscando cuit: {cuit}')
    codigo_cuit = ""
 
    for line in lines:
        
        if line[:11] == cuit:
            print(f'encontrado en linea: {linea_referencia}')
            print(line)
            codigo_cuit = line
            break
        else:
            linea_referencia = linea_referencia + 1
            pass
    
    if codigo_cuit != "":
        return codigo_cuit
    else:
        print(f'Cuit {cuit} no encontrado.\n')
        return f"{cuit}No encontrado"
 
 
def busqueda_padron(cuit):
    if cuit == '-':
        return 0    
    linea = 1

    with open('Padron_AFIP.txt', 'r' , encoding='latin-1') as archivo:
        print('buscando cuit...')
        codigo_cuit = f"{cuit}no encontrado"
        for i, line in enumerate(archivo):
            if line[:11] == cuit.strip().replace("'",''):
                print(f'cuit encontrado en la linea {linea}:\n {line}')
                codigo_cuit = line
                break
            else:
                linea = linea + 1    
        if codigo_cuit == f"{cuit}no encontrado":
            print(f'cuit {cuit} no encontrado.\n')
        else:
            pass
        return codigo_cuit        


def busqueda_rubro(codigo_cuit):
    rubro = codigo_cuit[171:177]
    print(f'codigo rubro: {rubro}\n')
    print('Buscando rubro \n\n ')
    #busca rubro
    rubro_decodificado = 'not found'
    with open('Actividades_AFIP.txt', 'r') as archivo:
        lines = archivo.readlines()
        for line in lines:
            if rubro.strip() == line[:6].strip():
                print(line[6:])
                rubro_decodificado = line[6:]
    return rubro_decodificado

def obtener_informacion_cuit(cuit):

    codigo_cuit = cuit.strip()

    #resultados
    info_cuit = buscar_cuit(codigo_cuit)
    if info_cuit == None:
        return "", "", ""
    info_padron = busqueda_padron(codigo_cuit)
    rubro = busqueda_rubro(info_padron)

    return info_cuit, info_padron, rubro


# Ejemplo de uso
descargar_archivo("https://www.afip.gob.ar/genericos/cInscripcion/archivos/apellidoNombreDenominacion.zip","apellidoNombreDenominacion.zip")
procesar_zip("apellidoNombreDenominacion.zip","DB_CUITS.txt")
