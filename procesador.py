import os
import pandas as pd

def clasificar_y_auditar_registros(df_personas, df_maestra):
    """
    Realiza la auditoría de los datos basándose estrictamente en los requerimientos
    de la prueba técnica de PrevalentWare. Filtra nulos y cadenas vacías/None de texto.
    """
    print(f" Total de registros descargados inicialmente: {len(df_personas)}")
    
    # === DETECCIÓN DINÁMICA DE COLUMNAS ===
    col_nombre = None
    for posible_col in ['nombre Persona', 'nombrePersona', 'nombre']:
        if posible_col in df_personas.columns:
            col_nombre = posible_col
            break
            
    if not col_nombre:
        print(" Error crítico: No se encontró la columna del nombre en la tabla Personas.")
        return [], [], []

    # === [REQUERIMIENTO OFICIAL] Filtrar por aConsultar == 'Si' ===
    df_filtrado = df_personas[df_personas['aConsultar'].str.strip().str.upper() == 'SI'].copy()
    
    total_evaluar = len(df_filtrado)
    print(f" Registros con aConsultar = 'Si' (Aptos para evaluar): {total_evaluar}")
    
    if total_evaluar == 0:
        return [], [], []
    
    no_cruza = []
    incompletos = []
    limpios_aptos = []
    
    # Crear un diccionario de la maestra para búsquedas rápidas
    maestra_dict = {row['idPersona']: row for _, row in df_maestra.iterrows()}
    
    for _, persona in df_filtrado.iterrows():
        id_persona = persona['idPersona']
        nombre_persona = persona[col_nombre]
        
        # 1. Validar si el registro existe en la tabla Maestra Detalle
        if id_persona not in maestra_dict:
            no_cruza.append({
                "idPersona": id_persona,
                "nombre Persona": nombre_persona,
                "pais": "N/A",
                "cantidad De Resultados": 0,
                "estado Transaccion": "No cruza con maestra"
            })
            continue
            
        # Si cruza, extraemos sus datos geográficos limpiando valores nulos ocultos
        datos_maestra = maestra_dict[id_persona]
        
        direccion = str(datos_maestra.get('direccion', '')).strip()
        pais = str(datos_maestra.get('pais', '')).strip()
        
        # Lista de cadenas que representan valores vacíos o nulos en bases de datos
        valores_nulos = ['', 'nan', 'none', '<null>', 'null']
        
        direccion_invalida = direccion.lower() in valores_nulos
        pais_invalido = pais.lower() in valores_nulos or pais == "None"
        
        # 2. Validar si la información está VERDADERAMENTE incompleta
        if direccion_invalida or pais_invalido:
            # Si el país dice 'None' pero tiene dirección, o viceversa, lo mandamos a incompletos
            incompletos.append({
                "idPersona": id_persona,
                "nombre Persona": nombre_persona,
                "direccion": direccion if not direccion_invalida else "SIN DIRECCIÓN",
                "pais": pais if not pais_invalido else "SIN PAÍS",
                "cantidad De Resultados": 0,
                "estado Transaccion": "Información incompleta"
            })
        else:
            # 3. Registro 100% limpio y apto para ser enviado a Selenium
            limpios_aptos.append({
                "idPersona": id_persona,
                "nombre Persona": nombre_persona,
                "direccion": direccion,
                "pais": pais
            })
            
    # === GENERAR REPORTE EXCEL DE REGISTROS INCOMPLETOS ===
    if incompletos:
        os.makedirs("reportes", exist_ok=True)
        df_reporte = pd.DataFrame(incompletos)
        # Dejar solo las columnas requeridas para el reporte formal
        df_reporte_excel = df_reporte[["idPersona", "nombre Persona", "estado Transaccion"]]
        df_reporte_excel.to_excel("reportes/Reporte_Informacion_Incompleta.xlsx", index=False)
        print(" Generado reporte Excel de registros incompletos en: reportes/Reporte_Informacion_Incompleta.xlsx")
    else:
        # Si ya no quedan registros incompletos reales, eliminamos el reporte viejo para no confundir
        if os.path.exists("reportes/Reporte_Informacion_Incompleta.xlsx"):
            try: os.remove("reportes/Reporte_Informacion_Incompleta.xlsx")
            except: pass
    
    # Imprimir resumen de la auditoría en consola
    print(f"    Registros que no cruzaron con maestra: {len(no_cruza)}")
    print(f"    Registros con información incompleta: {len(incompletos)}")
    print(f"    Registros limpios y APTOS para consultar en la web: {len(limpios_aptos)}")
    
    return no_cruza, incompletos, limpios_aptos