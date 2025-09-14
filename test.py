#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba y ejemplo para el Sistema de Escaneo de Licencias
Este archivo contiene funciones de utilidad y pruebas
"""

import os
import sys
from datetime import datetime

def verificar_instalacion():
    """Verifica que todas las dependencias estén instaladas"""
    print("Verificando instalación del Sistema de Escaneo de Licencias...")
    print("=" * 60)
    
    # Verificar Python
    print(f"✓ Python {sys.version}")
    
    # Verificar librerías
    librerias = [
        'pytesseract',
        'PIL',
        'pandas', 
        'openpyxl',
        'cv2',
        'numpy',
        'tkinter'
    ]
    
    faltantes = []
    
    for lib in librerias:
        try:
            if lib == 'PIL':
                import PIL
                print(f"✓ Pillow (PIL) {PIL.__version__}")
            elif lib == 'cv2':
                import cv2
                print(f"✓ OpenCV {cv2.__version__}")
            else:
                modulo = __import__(lib)
                version = getattr(modulo, '__version__', 'instalado')
                print(f"✓ {lib} {version}")
        except ImportError:
            print(f"✗ {lib} - NO INSTALADO")
            faltantes.append(lib)
    
    # Verificar Tesseract
    try:
        import pytesseract
        tesseract_cmd = None
        rutas_tesseract = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            "tesseract"
        ]
        
        for ruta in rutas_tesseract:
            if os.path.exists(ruta):
                tesseract_cmd = ruta
                break
        
        if tesseract_cmd:
            print(f"✓ Tesseract OCR encontrado en: {tesseract_cmd}")
        else:
            print("⚠ Tesseract OCR - NO ENCONTRADO")
            print("  Descarga desde: https://github.com/UB-Mannheim/tesseract/wiki")
            
    except Exception as e:
        print(f"✗ Error verificando Tesseract: {e}")
    
    # Verificar LibreOffice
    try:
        libreoffice_cmd = None
        rutas_libreoffice = [
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
            r"C:\Program Files\LibreOffice\program\soffice.com",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.com",
            "soffice"
        ]
        
        for ruta in rutas_libreoffice:
            if os.path.exists(ruta):
                libreoffice_cmd = ruta
                break
        
        if libreoffice_cmd:
            print(f"✓ LibreOffice encontrado en: {libreoffice_cmd}")
        else:
            print("⚠ LibreOffice - NO ENCONTRADO")
            print("  Descarga desde: https://www.libreoffice.org/")
            
    except Exception as e:
        print(f"✗ Error verificando LibreOffice: {e}")
    
    print("=" * 60)
    
    if faltantes:
        print("LIBRERÍAS FALTANTES:")
        for lib in faltantes:
            print(f"  - {lib}")
        print("\nEjecuta: pip install " + " ".join(faltantes))
        return False
    else:
        print("✓ Todas las dependencias están instaladas correctamente")
        return True

def crear_imagen_prueba():
    """Crea una imagen de prueba con texto simulado"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Crear imagen blanca
        width, height = 800, 600
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Intentar usar una fuente del sistema
        try:
            font_large = ImageFont.truetype("arial.ttf", 24)
            font_medium = ImageFont.truetype("arial.ttf", 18)
            font_small = ImageFont.truetype("arial.ttf", 14)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Título del documento
        draw.text((50, 30), "REPÚBLICA DE CHILE", font=font_medium, fill='black')
        draw.text((50, 55), "ILUSTRE MUNICIPALIDAD DE PUDAHUEL", font=font_medium, fill='black')
        
        # Número de decreto
        draw.text((400, 80), "DECRETO ALCALDICIO Nº 2163", font=font_large, fill='black')
        draw.text((400, 110), "PUDAHUEL 04/07/2025", font=font_medium, fill='black')
        
        # Contenido principal
        draw.text((50, 160), "TRAMÍTASE, Licencia Médica de la funcionaria que a continuación se detalla:", 
                 font=font_medium, fill='black')
        
        # Tabla simulada
        y_pos = 220
        headers = ["RUT", "NOMBRE_APELLIDOS", "ESCALAFÓN", "GRADO", "TIPO", "PRESTADOR"]
        x_positions = [50, 150, 350, 450, 500, 600]
        
        # Headers
        for i, header in enumerate(headers):
            draw.text((x_positions[i], y_pos), header, font=font_small, fill='black')
        
        # Datos de ejemplo
        y_pos += 30
        datos_ejemplo = [
            "12.345.678-9",
            "MARIA GONZÁLEZ PÉREZ", 
            "PROFESIONAL",
            "8",
            "Enfermedad Común",
            "FONASA"
        ]
        
        for i, dato in enumerate(datos_ejemplo):
            draw.text((x_positions[i], y_pos), dato, font=font_small, fill='black')
        
        # Información adicional
        draw.text((50, y_pos + 60), "Número de Licencia: 123456789", font=font_medium, fill='black')
        draw.text((50, y_pos + 90), "Desde: 01/07/2025  Hasta: 15/07/2025", font=font_medium, fill='black')
        
        # Guardar imagen
        ruta_imagen = "documento_prueba.png"
        img.save(ruta_imagen)
        print(f"✓ Imagen de prueba creada: {ruta_imagen}")
        return ruta_imagen
        
    except Exception as e:
        print(f"✗ Error creando imagen de prueba: {e}")
        return None

def ejecutar_prueba_completa():
    """Ejecuta una prueba completa del sistema"""
    print("Iniciando prueba completa del sistema...")
    print("=" * 50)
    
    # Verificar instalación
    if not verificar_instalacion():
        print("⚠ Hay problemas con la instalación. Corrígelos antes de continuar.")
        return False
    
    print("\n" + "=" * 50)
    print("Creando imagen de prueba...")
    
    # Crear imagen de prueba
    imagen_prueba = crear_imagen_prueba()
    if not imagen_prueba:
        print("✗ No se pudo crear la imagen de prueba")
        return False
    
    print("\n" + "=" * 50)
    print("Probando extracción de texto...")
    
    # Probar OCR básico
    try:
        import pytesseract
        from PIL import Image
        
        # Configurar Tesseract si es necesario
        rutas_tesseract = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
        ]
        
        for ruta in rutas_tesseract:
            if os.path.exists(ruta):
                pytesseract.pytesseract.tesseract_cmd = ruta
                break
        
        # Extraer texto de la imagen de prueba
        img = Image.open(imagen_prueba)
        texto = pytesseract.image_to_string(img, lang='spa')
        
        print("✓ Texto extraído exitosamente")
        print("Primeras líneas del texto:")
        lineas = texto.split('\n')[:5]
        for linea in lineas:
            if linea.strip():
                print(f"  {linea.strip()}")
        
        # Limpiar archivo de prueba
        try:
            os.remove(imagen_prueba)
            print(f"✓ Archivo de prueba eliminado: {imagen_prueba}")
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"✗ Error en la prueba de OCR: {e}")
        return False

def mostrar_ayuda():
    """Muestra información de ayuda"""
    print("""
Sistema de Escaneo de Licencias Médicas - Ayuda
=============================================

COMANDOS:
  python test.py verificar    - Verifica la instalación
  python test.py prueba       - Ejecuta prueba completa
  python test.py ayuda        - Muestra esta ayuda

USO DEL PROGRAMA PRINCIPAL:
  python main.py              - Ejecuta la aplicación principal
  ejecutar.bat               - Ejecuta desde archivo batch

NUEVAS CARACTERÍSTICAS:
  - Conversión de documentos .doc a .docx
  - Procesamiento masivo de documentos Word
  - Extracción de datos desde documentos Word directamente
  - Organización automática en carpetas

REQUISITOS:
  - Python 3.7+
  - Tesseract OCR (para reconocimiento de texto)
  - LibreOffice (para procesar documentos Word) - NUEVO
  - Librerías: pytesseract, pillow, pandas, openpyxl, opencv-python

INSTALACIÓN DE TESSERACT:
  1. Visita: https://github.com/UB-Mannheim/tesseract/wiki
  2. Descarga el instalador para Windows
  3. Ejecuta e instala (recomendado: C:\\Program Files\\Tesseract-OCR\\)
  4. Reinicia el programa

INSTALACIÓN DE LIBREOFFICE:
  1. Visita: https://www.libreoffice.org/
  2. Descarga la versión para Windows
  3. Ejecuta e instala (instalación completa recomendada)
  4. Reinicia el programa

FORMATOS SOPORTADOS:
  - Documentos: .doc, .docx (NUEVO)
  - Imágenes: PNG, JPG, JPEG, BMP, TIFF
  - Exportación: Excel (.xlsx)

FLUJO DE TRABAJO:
  1. Convertir archivos .doc a .docx (opcional)
  2. Procesar documentos Word o imágenes
  3. Revisar datos extraídos
  4. Exportar a Excel

CARPETAS CREADAS:
  - documentos_convertidos/  - Archivos .docx convertidos
  - imagenes_extraidas/      - Imágenes de documentos Word
  - temp/                    - Archivos temporales

CONSEJOS:
  - Procesa documentos Word directamente para mejores resultados
  - Convierte .doc a .docx antes del procesamiento masivo
  - Usa documentos originales cuando sea posible
  - Verifica la calidad antes del procesamiento
""")

def main():
    """Función principal del script de prueba"""
    if len(sys.argv) < 2:
        print("Sistema de Escaneo de Licencias Médicas - Script de Prueba")
        print("Uso: python test.py [verificar|prueba|ayuda]")
        print("Ejemplo: python test.py verificar")
        return
    
    comando = sys.argv[1].lower()
    
    if comando == 'verificar':
        verificar_instalacion()
    elif comando == 'prueba':
        ejecutar_prueba_completa()
    elif comando == 'ayuda':
        mostrar_ayuda()
    else:
        print(f"Comando desconocido: {comando}")
        print("Comandos disponibles: verificar, prueba, ayuda")

if __name__ == "__main__":
    main()
