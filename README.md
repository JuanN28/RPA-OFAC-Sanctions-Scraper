 Bot de Verificación OFAC - Prueba Técnica RPA Developer

Este es un bot de automatización desarrollado en Python que optimiza la consulta de usuarios en la lista de sanciones de la OFAC (Office of Foreign Assets Control).

  Arquitectura y Optimización (Estrategia Mid)
Para maximizar el rendimiento y reducir el consumo de recursos, el bot implementa la siguiente lógica:
1.Auditoría de Datos en Memoria: Descarga los 35 registros de la base de datos PostgreSQL remota y, mediante Pandas, los analiza antes de interactuar con el navegador.
2. Filtrado Anticipado: Identifica registros que no cruzan con la tabla maestra (14 registros) o que tienen información incompleta (4 registros). 
3. Persistencia Eficiente (Bulk Insert): Los 18 registros descartados se insertan de forma masiva en la base de datos en un solo viaje, evitando abrir el navegador de forma innecesaria.
4. Automatización Web Controlada: El navegador Selenium procesa únicamente las 17 personas aptas, mitigando el riesgo de bloqueos por parte del portal de la OFAC y reduciendo el tiempo de ejecución a solo 0.74 minutos.

  Tecnologías Utilizadas
- Python 3.14
- Selenium & Webdriver-Manager (Automatización Web)
- Pandas (Procesamiento y análisis de datos masivos)
- Psycopg2 (Conector nativo de PostgreSQL)
- Python-dotenv (Gestión segura de credenciales)

  Instalación y Ejecución
1. Instalar las dependencias del proyecto:
   ```bash
   pip install -r requirements.txt