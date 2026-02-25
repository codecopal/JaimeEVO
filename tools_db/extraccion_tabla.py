import sqlite3
import pandas as pd

def export_sqlite_to_excel(db_path, table_name, excel_path):
    try:
        # Conectar a la base de datos SQLite
        conn = sqlite3.connect(db_path)
        
        # Leer la tabla en un DataFrame de Pandas
        query = f"SELECT * FROM {table_name}"
        df = pd.read_sql_query(query, conn)
        
        # Exportar el DataFrame a un archivo Excel
        df.to_excel(excel_path, index=False, engine='openpyxl')
        
        print(f"Tabla '{table_name}' exportada exitosamente a '{excel_path}'")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Cerrar la conexión con la base de datos
        conn.close()

# Uso del script
db_path = "jaime.db"  # Ruta de la base de datos SQLite
table_name = "registro_cambio"  # Nombre de la tabla a exportar
excel_path = f"{table_name}.xlsx"  # Ruta del archivo Excel de salida

export_sqlite_to_excel(db_path, table_name, excel_path)
