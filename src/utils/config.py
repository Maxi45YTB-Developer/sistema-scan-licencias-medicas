#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuración centralizada para el Sistema de Escaneo de Licencias
"""
import os
from pathlib import Path

# Rutas del proyecto
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / 'data'
EXCEL_DIR = DATA_DIR / 'excel'
TEMP_DIR = DATA_DIR / 'temp'
DOCS_DIR = DATA_DIR / 'docs'

# Configuración de backups
BACKUP_CONFIG = {
    'crear_backup_local': False,     # NO crear backups automáticos
    'crear_backup_drive': False,     # NO crear backups en Google Drive
    'max_backups_locales': 3         # Máximo 3 backups si se crean manualmente
}

# Configuración de Tesseract OCR
TESSERACT_CONFIG = {
    'language': 'spa',  # Idioma español
    'psm': 6,          # Page segmentation mode (6 = uniform block of text)
    'oem': 3           # OCR Engine Mode (3 = default)
}

# Patrones de expresiones regulares para extraer datos
PATRONES = {
    'rut': r'(\d{1,2}\.?\d{3}\.?\d{3}[-]?[0-9kK])',
    'decreto': r'(?:DECRETO\s+ALCALDICIO\s+N[°º]?\s*(\d+)|D\.A\s+N[°º]?\s*(\d+)|DECRETO\s+N[°º]?\s*(\d+))',
    'fecha': r'(\d{1,2}/\d{1,2}/\d{4})',
    'escalafon': r'(ADMINISTRATIVO|PROFESIONAL|TÉCNICO|AUXILIAR|DIRECTIVO|JEFATURA)',
    'grado': r'(?:GRADO|ESCALAFÓN)\s*(\d+)',
    'licencia': r'(?:LICENCIA|N[°º]?\s*De\s*Licencia)\s*(\d+)',
    'nombre_tabla': r'(?:NOMBRE_APELLIDOS|NOMBRE|Apellidos)\s*([A-ZÁÉÍÓÚÑ\s]+?)(?:\s*\d|\s*$)',
    'rut_tabla': r'(\d{7,8}[-]?[0-9kK])',
    'escalafon_tabla': r'(AUXILIAR|ADMINISTRATIVO|PROFESIONAL|TÉCNICO|DIRECTIVO|JEFATURA)',
    'grado_tabla': r'\b(\d{1,2})\b',
    'numero_licencia': r'(\d{8,})',
    'fecha_desde': r'(\d{1,2}/\d{1,2}/\d{4})',
    'fecha_hasta': r'(\d{1,2}/\d{1,2}/\d{4})',
    'prestador': r'(FONASA|ISAPRE|CAPREDENA|DIPRECA)',
    'nombre_completo': r'([A-ZÁÉÍÓÚÑ]+(?:\s+(?:DEL|DE|LA|LOS|LAS)\s+)?[A-ZÁÉÍÓÚÑ]+(?:\s+[A-ZÁÉÍÓÚÑ]+)*)',
    'titulo_licencia': r'Tramita\s+Licencia\s+Médica\s+de\s+([A-ZÁÉÍÓÚÑ\s]+?)(?:\s*$|\s*\n)',
    
    # Patrones para decretos específicos
    'decreto_autorizacion': r'(?:AUTORIZA|AUTORIZACIÓN).*?(?:DECRETO|D\.A)\s+N[°º]?\s*(\d+)',
    'fecha_autorizacion': r'(?:AUTORIZA|AUTORIZACIÓN).*?(\d{1,2}/\d{1,2}/\d{4})',
    'decreto_rechazo': r'(?:RECHAZA|RECHAZO).*?(?:DECRETO|D\.A)\s+N[°º]?\s*(\d+)',
    'fecha_rechazo': r'(?:RECHAZA|RECHAZO).*?(\d{1,2}/\d{1,2}/\d{4})',
    'decreto_reduccion': r'(?:REDUC|REDUCCIÓN).*?(?:DECRETO|D\.A)\s+N[°º]?\s*(\d+)',
    'fecha_reduccion': r'(?:REDUC|REDUCCIÓN).*?(\d{1,2}/\d{1,2}/\d{4})',
    'decreto_descuento': r'(?:DESCUENTO|DESCUENTA).*?(?:DECRETO|D\.A)\s+N[°º]?\s*(\d+)',
    'fecha_descuento': r'(?:DESCUENTO|DESCUENTA).*?(\d{1,2}/\d{1,2}/\d{4})',
}

# Valores predefinidos para búsqueda
TIPOS_ENFERMEDAD = [
    'Enfermedad Común',
    'Accidente del Trabajo', 
    'Enfermedad Profesional',
    'Licencia Maternal',
    'Licencia Paternal'
]

PRESTADORES = [
    'FONASA',
    'ISAPRE',
    'CAPREDENA',
    'DIPRECA',
    'CRUZ BLANCA',
    'BANMEDICA',
    'COLMENA GOLDEN CROSS',
    'NUEVA MAS VIDA'
]

# Configuración de procesamiento de imagen
IMAGEN_CONFIG = {
    'blur_kernel': 3,           # Tamaño del kernel para reducir ruido
    'contrast_alpha': 1.2,      # Factor de contraste
    'contrast_beta': 10,        # Valor de brillo
    'adaptive_threshold': {
        'max_value': 255,
        'adaptive_method': 'ADAPTIVE_THRESH_GAUSSIAN_C',
        'threshold_type': 'THRESH_BINARY',
        'block_size': 11,
        'C': 2
    }
}

# Configuración de Excel
EXCEL_CONFIG = {
    'sheet_name': 'Licencias_Medicas',
    'columnas': [
        'RUT',
        'NOMBRE_APELLIDOS', 
        'ESCALAFON',
        'GRADO',
        'TIPO_DE_ENFERMEDAD',
        'PRESTADOR',
        'N_De_Licencia',
        'Desde',
        'Hasta',
        'Dias_Usados',
        'DECRETO_ALCALDICIO',
        'FECHA_DE_DECRETO',
        'DECRETO_ALCALDICIO_AUTORIZACION',
        'FECHA_DE_DECRETO_AUTORIZACION',
        'DECRETO_ALCALDICIO_RECHAZO',
        'FECHA_DE_DECRETO_RECHAZO',
        'DECRETO_ALCALDICIO_REDUCCION',
        'FECHA_DE_DECRETO_REDUCCION',
        'DECRETO_ALCALDICIO_DESCUENTO',
        'FECHA_DE_DECRETO_DESCUENTO'
    ]
}

# Configuración de la interfaz
UI_CONFIG = {
    'window_size': '1200x800',
    'title': 'Sistema de Escaneo de Licencias Médicas',
    'canvas_bg': 'white',
    'status_default': 'Listo para procesar documentos'
}

# Configuración de Google Drive
DRIVE_CONFIG = {
    'folder_name': 'SistemaScanLic_Excel',
    'sync_interval': 5,  # segundos
    'credentials_file': 'credentials.json',
    'token_file': 'token.json'
}

def crear_directorios():
    """Crea los directorios necesarios si no existen"""
    for directorio in [DATA_DIR, EXCEL_DIR, TEMP_DIR, DOCS_DIR]:
        directorio.mkdir(parents=True, exist_ok=True)

def obtener_ruta_excel(año):
    """Obtiene la ruta del archivo Excel para un año específico"""
    return EXCEL_DIR / f"Licencias_Medicas_{año}.xlsx"
