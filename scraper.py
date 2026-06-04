import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def inicializar_navegador():
    """
    Inicializa el navegador Google Chrome configurado para Web Scraping.
    """
    print("  Abriendo Google Chrome mediante Selenium...")
    try:
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        return driver
    except Exception as e:
        print(f" Error al inicializar Selenium: {e}")
        return None

def consultar_en_ofac(driver, id_persona, nombre_persona, direccion, pais):
    """
    Ingresa al portal de la OFAC, diligencia Nombre, Dirección y País, realiza 
    la búsqueda y toma captura de pantalla si encuentra coincidencias (>0).
    """
    url_ofac = "https://sanctionssearch.ofac.treas.gov/"
    
    try:
        # Asegurar que estamos en el portal
        if driver.current_url != url_ofac:
            driver.get(url_ofac)
            
        wait = WebDriverWait(driver, 10)
        
        # 1. Diligenciar campo: NAME
        campo_nombre = wait.until(EC.visibility_of_element_located((By.ID, "ctl00_MainContent_txtLastName")))
        campo_nombre.clear()
        campo_nombre.send_keys(nombre_persona)
        
        # 2. Diligenciar campo: ADDRESS
        campo_direccion = driver.find_element(By.ID, "ctl00_MainContent_txtAddress")
        campo_direccion.clear()
        campo_direccion.send_keys(direccion)
        
        # 3. Seleccionar campo: COUNTRY (Si el país no es nulo o genérico)
        if pais and pais.lower() not in ['all', 'none', 'n/a']:
            try:
                select_pais = Select(driver.find_element(By.ID, "ctl00_MainContent_ddlCountry"))
                # Intentamos seleccionar por texto visible en el menú desplegable de la OFAC
                select_pais.select_by_visible_text(pais)
            except Exception:
                # Si el nombre del país varía ligeramente, se deja por defecto en 'All' para evitar bloqueos
                pass
        
        # 4. Ejecutar la búsqueda
        boton_search = driver.find_element(By.ID, "ctl00_MainContent_btnSearch")
        boton_search.click()
        
        # Espera prudencial para la carga de la tabla de resultados
        time.sleep(2)
        
        # 5. Evaluar los resultados obtenidos
        html_completo = driver.page_source
        
        if "Your search did not return any results." in html_completo:
            cantidad_coincidencias = 0
        else:
            try:
                # Contar las filas de resultados omitiendo la cabecera
                filas = driver.find_elements(By.XPATH, "//table[@id='ctl00_MainContent_gvSearchResult']/tbody/tr")
                cantidad_coincidencias = max(0, len(filas) - 1)
            except Exception:
                cantidad_coincidencias = 0
                
        print(f"    ID: {id_persona} | {nombre_persona} -> Coincidencias encontradas: {cantidad_coincidencias}")
        
        # === [REQUERIMIENTO OBLIGATORIO DE CAPTURA] ===
        if cantidad_coincidencias > 0:
            # Crear la carpeta de evidencias si no existe
            os.makedirs("evidencias", exist_ok=True)
            
            # Obtener la fecha actual en formato AAAAMMDD
            fecha_actual = datetime.now().strftime("%Y%m%d")
            nombre_captura = f"evidencias/{fecha_actual}_{id_persona}.png"
            
            # Guardar la captura de pantalla de la alerta encontrada
            driver.save_screenshot(nombre_captura)
            print(f"    [EVIDENCIA GUARDADA] -> {nombre_captura}")
            
        return cantidad_coincidencias

    except Exception as e:
        print(f" Error al consultar en OFAC para {nombre_persona}: {e}")
        return None