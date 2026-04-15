import sqlite3
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

# --- FUNCIÓN PARA LA BASE DE DATOS ---
def guardar_en_bd(nombre, precio_actual):
    conexion = sqlite3.connect("precios_amazon.db")
    cursor = conexion.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto TEXT,
            precio REAL,
            fecha TEXT
        )
    ''')
    
    # --- NUEVA LÓGICA DE COMPARACIÓN ---
    # Obtenemos el último precio guardado para este producto
    cursor.execute("SELECT precio FROM historico WHERE producto = ? ORDER BY id DESC LIMIT 1", (nombre,))
    resultado = cursor.fetchone()
    
    if resultado:
        precio_anterior = resultado[0]
        if precio_actual < precio_anterior:
            print(f"!!! ALERTA DE OFERTA !!! El precio bajó de ${precio_anterior} a ${precio_actual}")
            # Aquí podrías enviar un email o mensaje de Telegram en el futuro
        elif precio_actual > precio_anterior:
            print(f"El precio subió (Anterior: ${precio_anterior})")
        else:
            print("El precio se mantiene igual.")
    else:
        print("Es la primera vez que registramos este producto.")

    # Guardar el registro actual
    fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO historico (producto, precio, fecha) VALUES (?, ?, ?)", 
                   (nombre, precio_actual, fecha_hoy))
    
    conexion.commit()
    conexion.close()


# --- FUNCIÓN DEL SCRAPER ---
def ejecutar_tracker(url):
    options = Options()
    # options.add_argument("--headless") # Descomenta esto cuando ya no quieras ver la ventana
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get(url)
        time.sleep(5)

        titulo = driver.find_element(By.ID, "productTitle").text.strip()
        
        # Limpiamos el precio: Amazon a veces trae comas o símbolos
        p_entero = driver.find_element(By.CLASS_NAME, "a-price-whole").text.replace(",", "")
        p_decimal = driver.find_element(By.CLASS_NAME, "a-price-fraction").text
        precio_final = float(f"{p_entero}.{p_decimal}")

        # 2. AQUÍ AGREGAS LA LÍNEA DE PRUEBA:
        precio_final = 5.0

        print(f"\nProducto: {titulo}")
        print(f"Precio actual: ${precio_final}")

        # LLAMAMOS A LA BASE DE DATOS
        guardar_en_bd(titulo, precio_final)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

URL = "https://www.amazon.com/transpirable-refrescante-ultrasuave-bolsillos-profundidad/dp/B0125Q7KKY/"
ejecutar_tracker(URL)