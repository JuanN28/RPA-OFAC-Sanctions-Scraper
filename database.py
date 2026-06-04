import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Cargar las variables de entorno desde el archivo .env
load_dotenv()

def conectar_db():
    """
    Establece la conexión con la base de datos PostgreSQL utilizando SQLAlchemy.
    """
    db_url = os.getenv("DATABASE_URL")
    
    if not db_url:
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        host = os.getenv("DB_HOST")
        port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME")
        
        if all([user, password, host, db_name]):
            db_url = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
    
    if not db_url:
        print(" Error: No se encontró una configuración de Base de Datos válida en el .env")
        return None
        
    try:
        engine = create_engine(db_url)
        with engine.connect() as conn:
            pass
        return engine
    except Exception as e:
        print(f" Error al conectar a la base de datos: {e}")
        return None

def descargar_datos_personas(engine):
    """
    Descarga los registros de la tabla 'Personas'.
    """
    try:
        query = 'SELECT * FROM "Personas";'
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        print(f" Error al descargar la tabla Personas: {e}")
        return pd.DataFrame()

def descargar_datos_maestra(engine):
    """
    Descarga los registros de la tabla 'MaestraDetallePersonas' (Nombre real detectado).
    """
    try:
        # Usamos el nombre exacto que nos reveló el diagnóstico
        query = 'SELECT * FROM "MaestraDetallePersonas";'
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        print(f" Error al descargar la tabla MaestraDetallePersonas: {e}")
        return pd.DataFrame()

def insertar_resultados_masivos(engine, lista_resultados):
    """
    Realiza la inserción masiva (Bulk Insert) de todos los resultados en la base de datos.
    """
    if not lista_resultados:
        print(" No hay resultados para insertar en la base de datos.")
        return
        
    try:
        df_resultados = pd.DataFrame(lista_resultados)
        
        # Usamos el nombre real que encontramos en el diagnóstico: Resultadosuser4936
        nombre_tabla_resultados = "Resultadosuser4936"
        
        df_resultados.to_sql(
            nombre_tabla_resultados, 
            engine, 
            if_exists='append', 
            index=False, 
            method='multi', 
            chunksize=1000
        )
        print(f" ¡Carga masiva completada con éxito! {len(df_resultados)} registros guardados en '{nombre_tabla_resultados}'.")
    except Exception as e:
        print(f" Error durante la inserción masiva en la base de datos: {e}")