import os
import pandas as pd
from database import conectar_db, descargar_datos_personas, descargar_datos_maestra, insertar_resultados_masivos
from procesador import clasificar_y_auditar_registros
from scraper import inicializar_navegador, consultar_en_ofac

def main():
    print(" Iniciando el Bot de Verificación OFAC...")
    
    engine = conectar_db()
    if not engine:
        print(" Proceso abortado: No se pudo establecer conexión con la base de datos.")
        return

    df_personas = descargar_datos_personas(engine)
    df_maestra = descargar_datos_maestra(engine)

    if df_personas.empty or df_maestra.empty:
        print(" Proceso abortado: Una o ambas tablas de origen están vacías.")
        return

    no_cruza, incompletos, limpios_aptos = clasificar_y_auditar_registros(df_personas, df_maestra)

    resultados_totales = []
    resultados_totales.extend(no_cruza)
    resultados_totales.extend(incompletos)

    if limpios_aptos:
        print(f"\n Iniciando consultas en la plataforma de la OFAC para {len(limpios_aptos)} personas...")
        driver = inicializar_navegador()
        
        if driver:
            try:
                for persona in limpios_aptos:
                    cantidad_coincidencias = consultar_en_ofac(
                        driver, 
                        persona['idPersona'], 
                        persona['nombre Persona'], 
                        persona['direccion'], 
                        persona['pais']
                    )
                    
                    estado_transaccion = "OK" if cantidad_coincidencias is not None else "NOK"
                    coincidencias_finales = cantidad_coincidencias if cantidad_coincidencias is not None else 0
                    
                    resultados_totales.append({
                        "idPersona": persona['idPersona'],
                        "nombre Persona": persona['nombre Persona'],
                        "pais": persona['pais'],
                        "cantidad De Resultados": coincidencias_finales,
                        "estado Transaccion": estado_transaccion
                    })
            finally:
                driver.quit()
                print(" Navegador cerrado correctamente.")
        else:
            print(" No se pudo inicializar el navegador Selenium.")
            for persona in limpios_aptos:
                resultados_totales.append({
                    "idPersona": persona['idPersona'],
                    "nombre Persona": persona['nombre Persona'],
                    "pais": persona['pais'],
                    "cantidad De Resultados": 0,
                    "estado Transaccion": "NOK"
                })

    # 4. Carga masiva con mapeo dinámico e inteligente de columnas de destino
    if resultados_totales:
        try:
            # Consultar los nombres reales de las columnas en la tabla Resultadosuser4936
            query_columnas = """
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'Resultadosuser4936';
            """
            columnas_reales = pd.read_sql(query_columnas, engine)['column_name'].tolist()
            
            # Crear el DataFrame con los datos recolectados
            df_final = pd.DataFrame(resultados_totales)
            mapeo_dinamico = {}
            
            # Emparejar dinámicamente según lo que exista en PostgreSQL
            # 1. ID Persona
            for c in ['idPersona', 'idpersona', 'id Persona']:
                if c in columnas_reales: mapeo_dinamico["idPersona"] = c
            
            # 2. Nombre Persona
            for c in ['nombrePersona', 'nombre Persona', 'nombre_persona', 'nombre']:
                if c in columnas_reales: mapeo_dinamico["nombre Persona"] = c
                
            # 3. País
            if 'pais' in columnas_reales: mapeo_dinamico["pais"] = 'pais'
            elif 'Pais' in columnas_reales: mapeo_dinamico["pais"] = 'Pais'
            
            # 4. Cantidad de resultados
            for c in ['cantidad De Resultados', 'cantidadResultados', 'cantidad_resultados', 'cantidad de resultados']:
                if c in columnas_reales: mapeo_dinamico["cantidad De Resultados"] = c
                
            # 5. Estado Transacción
            for c in ['estado Transaccion', 'estadoTransaccion', 'estado_transaccion', 'estado de la transaccion', 'estado transaccion']:
                if c in columnas_reales: mapeo_dinamico["estado Transaccion"] = c

            # Renombrar las columnas del DataFrame de forma segura
            df_final = df_final.rename(columns=mapeo_dinamico)
            
            # Filtrar solo las columnas que efectivamente existen en la BD para evitar fallos
            columnas_validas = [col for col in df_final.columns if col in columnas_reales]
            df_final = df_final[columnas_validas]
            
            # Convertir de vuelta a lista de diccionarios
            lista_final_estructurada = df_final.to_dict(orient='records')
            
            insertar_resultados_masivos(engine, lista_final_estructurada)
            
        except Exception as e:
            print(f" Error al procesar el mapeo de columnas para la inserción: {e}")
    
    print("\n ¡Ejecución del Bot finalizada con éxito!")

if __name__ == "__main__":
    main()