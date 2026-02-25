import sqlite3

def crear_tabla_imagenes(conn):
    """Crea la tabla imagenes si no existe"""
    try:
        # Conectar a la base de datos (la crea si no existe)
        cursor = conn.cursor()
        
        # Crear la tabla imagenes con la nueva estructura
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS imagenes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_registro INTEGER NOT NULL,
                operacion TEXT NOT NULL,
                imagen TEXT NOT NULL
            )
        ''')
        
        # Guardar los cambios
        conn.commit()
        print("Tabla 'imagenes' creada exitosamente")
        
    except sqlite3.Error as e:
        print(f"Error al crear la tabla: {e}")
        


def insertar_registro_imagen(conn,id_registro: int, operacion: str, imagen: str):
    """
    Inserta una imagen en la tabla
    
    Args:
        id_registro: ID general de la operación
        operacion: Nombre del tipo de operación
        imagen: Código base64 de la imagen
    """
    try:
        cursor = conn.cursor()
        
        # Insertar la imagen
        cursor.execute('''
            INSERT INTO imagenes (id_registro, operacion, imagen)
            VALUES (?, ?, ?)
        ''', (id_registro, operacion, imagen))
        
        id_insertado = cursor.lastrowid
        conn.commit()
        print(f"Imagen insertada correctamente con ID {id_insertado}")
        return id_insertado
        
    except sqlite3.Error as e:
        print(f"Error al insertar la imagen: {e}")
        return None


def obtener_registro_imagen(conn,id):
    """Recupera una imagen por su ID"""
    try:
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM imagenes WHERE id_registro = ?', (id,))
        imagenes = cursor.fetchall()
        
        if imagenes: return imagenes 
        return None
        
    except sqlite3.Error as e:
        print(f"Error al recuperar la imagen: {e}")
        return None
