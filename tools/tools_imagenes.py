import base64
from io import BytesIO
from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def convertir_base64_a_imagen(base64_string, output_path="imagen_convertida.png"):
    """
    Convierte un string en formato Base64 a una imagen y la guarda localmente.
    
    Args:
        base64_string (str): El string Base64 completo, incluyendo el prefijo.
        output_path (str): Ruta y nombre del archivo de salida (por defecto: "imagen_convertida.png").
    
    Returns:
        None
    """
    # Separar el prefijo "data:image/png;base64," del contenido Base64
    if "base64," in base64_string:
        base64_string = base64_string.split("base64,")[1]
    
    # Decodificar el string Base64
    try:
        imagen_bytes = base64.b64decode(base64_string)
        # Guardar la imagen
        with open(output_path, "wb") as imagen_file:
            imagen_file.write(imagen_bytes)
        print(f"Imagen guardada exitosamente en: {output_path}")
        return imagen_file
    except Exception as e:
        print(f"Error al decodificar el string Base64: {e}")


def leer_texto_base64(base64_string):
    """
    Lee el texto de una imagen codificada en base64.

    Args:
        base64_string (str): La cadena base64 que representa la imagen.

    Returns:
        str: El texto extraído de la imagen.
    """
    
    try:
        # Eliminar el prefijo 'data:image/...' si existe
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        # Ajustar el padding si falta
        missing_padding = len(base64_string) % 4
        if missing_padding:
            base64_string += "=" * (4 - missing_padding)

        # Decodificar la imagen desde base64
        image_data = base64.b64decode(base64_string)

        # Convertir a imagen PIL
        image = Image.open(BytesIO(image_data))

        # Extraer texto con pytesseract
        texto = pytesseract.image_to_string(image)
        print("Texto extraído de la imagen:")
        print(texto)

        return texto.strip()

    except Exception as e:
        return f"Error al procesar la imagen: {e}"