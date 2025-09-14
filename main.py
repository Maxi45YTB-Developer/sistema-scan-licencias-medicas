#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Escaneo de Licencias Médicas
Extrae información de decretos alcaldicios y la exporta a Excel
"""
import os
import sys
import re
import threading
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from datetime import datetime
from pathlib import Path
import subprocess
import shutil
import pytesseract
import webbrowser

# Configuración y patrones
from config import TESSERACT_CONFIG, PATRONES, EXCEL_CONFIG
from drive_sync import DriveSync
from drive_simple_funcional import DriveSimple

class SistemaScanLic:
    def __init__(self, root=None):
        # Usar root proporcionado o crear uno nuevo
        self.root = root if root is not None else tk.Tk()
        self.root.title("Sistema de Escaneo de Licencias Médicas")
        self.root.geometry("1200x800")
        
        # Buscar Tesseract
        self.tesseract_cmd = self.find_tesseract()
        if self.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd
        
        # Variables principales
        self.datos_extraidos = []
        self.imagen_actual = None
        self.documentos_convertidos = []
        self.año_actual = datetime.now().year
        
        # Carpetas de trabajo
        self.carpeta_excel = os.path.join(os.getcwd(), "base_datos_excel")
        self.carpeta_convertidos = os.path.join(os.getcwd(), "documentos_convertidos")
        self.carpeta_imagenes = os.path.join(os.getcwd(), "imagenes_extraidas")
        self.carpeta_temp = os.path.join(os.getcwd(), "temp")
        
        # Inicialización
        self.crear_carpetas_trabajo()
        self.libreoffice_path = self.find_libreoffice()
        
        # Configurar Google Drive ANTES de cargar datos
        self.drive_sync = None
        self.drive_conectado = False
        self.drive_simple = DriveSimple()  # Drive Simple (basado en repo funcional)
        self.drive_local = self.drive_simple  # Para compatibilidad con código existente
        self.sync_timer_id = None  # Para el timer de sincronización automática
        
        # Variables para estadísticas de sincronización en tiempo real
        self.ultima_sincronizacion = None
        self.cambios_detectados = 0
        self.colaboradores_activos = set()  # Para rastrear colaboradores
        
        # Configurar carpeta Excel automáticamente (ANTES de cargar datos)
        self.configurar_carpeta_excel_automatica()
        
        # Cargar datos del año DESPUÉS de configurar carpeta
        self.cargar_datos_año()
        
        # Verificar si existen credenciales antes de inicializar Drive API
        credentials_path = os.path.join(os.getcwd(), 'credentials.json')
        if os.path.exists(credentials_path):
            try:
                self.drive_sync = DriveSync(
                    carpeta_excel=self.carpeta_excel,
                    callback_actualizacion=self.on_archivo_actualizado_drive
                )
            except Exception as e:
                print(f"Error inicializando Drive API: {e}")
                self.drive_sync = None
        
        self.crear_interfaz()
        self.actualizar_titulo_ventana()
        self.actualizar_tabla()
    
    def find_tesseract(self):
        """Busca la instalación de Tesseract"""
        posibles_rutas = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe".format(os.getenv('USERNAME')),
            "tesseract"
        ]
        
        for ruta in posibles_rutas:
            if shutil.which(ruta) or os.path.exists(ruta):
                return ruta
        return None
    
    def find_libreoffice(self):
        """Busca la instalación de LibreOffice"""
        posibles_rutas = [
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
            r"C:\Program Files\LibreOffice\program\soffice.com",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.com",
            "soffice"
        ]
        
        for ruta in posibles_rutas:
            if shutil.which(ruta) or os.path.exists(ruta):
                return ruta
        return None
    
    def crear_carpetas_trabajo(self):
        """Crea las carpetas necesarias para el funcionamiento"""
        for carpeta in [self.carpeta_excel, self.carpeta_convertidos, self.carpeta_imagenes, self.carpeta_temp]:
            os.makedirs(carpeta, exist_ok=True)
    
    def configurar_carpeta_excel_automatica(self):
        """Configura automáticamente la carpeta Excel si Drive está disponible"""
        # Verificar si Google Drive Desktop está instalado
        rutas_posibles = [
            os.path.expanduser("~/Google Drive"),
            "G:\\Mi unidad",
            "G:\\My Drive",
            "C:\\Users\\{}\\Google Drive".format(os.getenv('USERNAME')),
        ]
        
        for ruta in rutas_posibles:
            if os.path.exists(ruta):
                # Configurar Drive local
                carpeta_drive = os.path.join(ruta, "SistemaScanLic_Excel")
                self.drive_local.drive_path = ruta
                self.drive_local.carpeta_sync = carpeta_drive
                self.drive_local.configurado = True
                
                # Crear carpeta si no existe
                os.makedirs(carpeta_drive, exist_ok=True)
                
                # Migrar archivos existentes si hay
                carpeta_local = os.path.join(os.getcwd(), "base_datos_excel")
                if os.path.exists(carpeta_local) and os.path.exists(carpeta_drive):
                    import shutil
                    archivos_migrados = 0
                    for archivo in os.listdir(carpeta_local):
                        if archivo.endswith('.xlsx'):
                            origen = os.path.join(carpeta_local, archivo)
                            destino = os.path.join(carpeta_drive, archivo)
                            if not os.path.exists(destino):
                                shutil.copy2(origen, destino)
                                archivos_migrados += 1
                    if archivos_migrados > 0:
                        print(f"📊 {archivos_migrados} archivos migrados a Google Drive")
                
                # CORRECCIÓN: Mantener carpeta local separada de Drive
                # Esto evita que los archivos "locales" y "Drive" sean los mismos
                self.carpeta_excel = os.path.join(os.getcwd(), "base_datos_excel")
                os.makedirs(self.carpeta_excel, exist_ok=True)
                
                # Migrar archivos de Drive a carpeta local si no existen
                if os.path.exists(carpeta_drive):
                    archivos_sincronizados = 0
                    for archivo in os.listdir(carpeta_drive):
                        if archivo.endswith('.xlsx'):
                            origen_drive = os.path.join(carpeta_drive, archivo)
                            destino_local = os.path.join(self.carpeta_excel, archivo)
                            if not os.path.exists(destino_local) or os.path.getmtime(origen_drive) > os.path.getmtime(destino_local):
                                shutil.copy2(origen_drive, destino_local)
                                archivos_sincronizados += 1
                    if archivos_sincronizados > 0:
                        print(f"📊 {archivos_sincronizados} archivos sincronizados desde Drive")
                
                # Iniciar sincronización automática INMEDIATAMENTE después de crear la interfaz
                print(f"🔄 Drive configurado: {carpeta_drive}")
                print(f"🔄 Iniciando sincronización automática en 2 segundos...")
                self.root.after(2000, self.iniciar_sincronizacion_automatica)
                return  # Salir del bucle una vez configurado
    
    def obtener_ruta_excel_año(self, año=None):
        """Obtiene la ruta del archivo Excel LOCAL para un año específico"""
        if año is None:
            año = self.año_actual
        nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
        return os.path.join(self.carpeta_excel, nombre_archivo)
    
    def obtener_ruta_drive_año(self, año=None):
        """Obtiene la ruta del archivo Excel en DRIVE para un año específico"""
        if año is None:
            año = self.año_actual
        nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
        if hasattr(self.drive_local, 'carpeta_sync') and self.drive_local.carpeta_sync:
            return os.path.join(self.drive_local.carpeta_sync, nombre_archivo)
        return None
    
    def hay_cambios_en_drive(self):
        """Verifica si hay cambios en Drive comparando timestamps"""
        try:
            ruta_drive = self.obtener_ruta_drive_año()
            ruta_local = self.obtener_ruta_excel_año()
            
            if not ruta_drive or not os.path.exists(ruta_drive):
                return False, "No hay archivo en Drive"
            
            timestamp_drive = os.path.getmtime(ruta_drive)
            timestamp_local = os.path.getmtime(ruta_local) if os.path.exists(ruta_local) else 0
            
            # Si es la primera vez o Drive es más reciente
            es_primera_vez = not hasattr(self, '_ultimo_timestamp_drive')
            drive_mas_reciente = timestamp_drive > timestamp_local
            
            if es_primera_vez:
                self._ultimo_timestamp_drive = timestamp_drive
                return True, "Primera sincronización"
            elif drive_mas_reciente:
                return True, f"Drive más reciente ({timestamp_drive} > {timestamp_local})"
            else:
                return False, "Drive no es más reciente"
                
        except Exception as e:
            return False, f"Error verificando cambios: {e}"
    
    def _detectar_cambios_contenido(self, datos_anteriores, datos_nuevos):
        """Detecta cambios específicos en el contenido de los datos"""
        cambios = {
            'total': 0,
            'detalles': []
        }
        
        try:
            # Si hay diferencia en la cantidad, es un cambio obvio
            if len(datos_anteriores) != len(datos_nuevos):
                cambios['total'] = abs(len(datos_nuevos) - len(datos_anteriores))
                cambios['detalles'].append(f"Cantidad de registros: {len(datos_anteriores)} → {len(datos_nuevos)}")
                return cambios
            
            # Comparar contenido registro por registro
            for i, (anterior, nuevo) in enumerate(zip(datos_anteriores, datos_nuevos)):
                registro_cambios = []
                
                # Revisar campos importantes para cambios
                campos_importantes = ['FECHA_DE_DECRETO_AUTORIZACION', 'DECRETO_ALCALDICIO_AUTORIZACION', 
                                    'FECHA_DE_DECRETO_RECHAZO', 'DECRETO_ALCALDICIO_RECHAZO',
                                    'FECHA_DE_DECRETO_REDUCCION', 'DECRETO_ALCALDICIO_REDUCCION',
                                    'FECHA_DE_DECRETO_DESCUENTO', 'DECRETO_ALCALDICIO_DESCUENTO',
                                    'FECHA_DE_DECRETO', 'DECRETO_ALCALDICIO', 'Desde', 'Hasta', 'Dias_Usados']
                
                for campo in campos_importantes:
                    valor_anterior = str(anterior.get(campo, '')).strip()
                    valor_nuevo = str(nuevo.get(campo, '')).strip()
                    
                    if valor_anterior != valor_nuevo:
                        registro_cambios.append(f"{campo}: '{valor_anterior}' → '{valor_nuevo}'")
                        cambios['total'] += 1
                
                if registro_cambios:
                    nombre = nuevo.get('NOMBRE_APELLIDOS', f'Registro {i+1}')
                    cambios['detalles'].append(f"{nombre}: {', '.join(registro_cambios)}")
            
            return cambios
            
        except Exception as e:
            print(f"❌ Error detectando cambios de contenido: {e}")
            return {'total': 1, 'detalles': ['Error comparando contenido - forzando actualización']}
    
    def cargar_datos_año(self):
        """Carga los datos del Excel del año actual CON FORZADO DE RECARGA"""
        ruta_excel = self.obtener_ruta_excel_año()
        self.datos_extraidos = []
        
        if os.path.exists(ruta_excel):
            try:
                # VERIFICAR que el archivo es accesible antes de intentar leerlo
                file_size = os.path.getsize(ruta_excel)
                file_mtime = os.path.getmtime(ruta_excel)
                print(f"📖 Leyendo Excel: {os.path.basename(ruta_excel)} ({file_size} bytes, modificado: {datetime.fromtimestamp(file_mtime)})")
                
                # DETECTAR la hoja correcta automáticamente
                import openpyxl
                wb = openpyxl.load_workbook(ruta_excel)
                sheet_names = wb.sheetnames
                print(f"📄 Hojas disponibles: {sheet_names}")
                
                # Buscar la hoja configurada, si no existe usar la primera
                sheet_name = EXCEL_CONFIG['sheet_name']
                if sheet_name not in sheet_names:
                    sheet_name = sheet_names[0]  # Usar la primera hoja disponible
                    print(f"⚠️ Hoja '{EXCEL_CONFIG['sheet_name']}' no encontrada, usando '{sheet_name}'")
                else:
                    print(f"✅ Usando hoja: {sheet_name}")
                
                # FORZAR lectura completa del archivo Excel con la hoja correcta
                df = pd.read_excel(ruta_excel, sheet_name=sheet_name)
                print(f"📊 Excel leído: {len(df)} filas, {len(df.columns)} columnas")
                
                # DEBUG: Mostrar columnas encontradas
                print(f"📋 Columnas en Excel: {list(df.columns)}")
                
                # Formatear campos de fecha para que solo muestren la fecha (sin hora)
                campos_fecha = ['Desde', 'Hasta', 'FECHA_DE_DECRETO_AUTORIZACION', 'FECHA_DE_DECRETO_RECHAZO',
                               'FECHA_DE_DECRETO_REDUCCION', 'FECHA_DE_DECRETO_DESCUENTO', 'FECHA_DE_DECRETO']
                
                for campo in campos_fecha:
                    if campo in df.columns:
                        # Convertir a datetime y luego a string con formato de solo fecha
                        df[campo] = pd.to_datetime(df[campo], errors='coerce', dayfirst=True).dt.strftime('%d/%m/%Y')
                        # Reemplazar valores NaT con cadenas vacías
                        df[campo] = df[campo].replace('NaT', '')
                
                # Asegurar que campos numéricos no tengan decimales innecesarios
                campos_texto = ['DECRETO_ALCALDICIO', 'GRADO', 'RUT', 'N_De_Licencia', 
                               'DECRETO_ALCALDICIO_AUTORIZACION', 'DECRETO_ALCALDICIO_RECHAZO', 
                               'DECRETO_ALCALDICIO_REDUCCION', 'DECRETO_ALCALDICIO_DESCUENTO']
                
                for campo in campos_texto:
                    if campo in df.columns:
                        # Convertir a string y eliminar .0 si existe
                        df[campo] = df[campo].astype(str)
                        df[campo] = df[campo].str.replace(r'\.0$', '', regex=True)
                        df[campo] = df[campo].replace('nan', '')
                
                # CONVERSIÓN FINAL A DATOS EXTRAÍDOS - SIN REINDEX PROBLEMÁTICO
                self.datos_extraidos = df.to_dict('records')
                
                # DEBUG: Verificar datos cargados
                print(f"✅ Datos convertidos a memoria: {len(self.datos_extraidos)} registros")
                if self.datos_extraidos:
                    print(f"✅ Datos cargados: {len(self.datos_extraidos)} registros del año {self.año_actual}")
                    
                    # Mostrar primer registro como muestra usando nombres EXACTOS del Excel
                    primer_registro = self.datos_extraidos[0]
                    nombre = primer_registro.get('NOMBRE_APELLIDOS', 'N/A')  # Nombre exacto del Excel
                    rut = primer_registro.get('RUT', 'N/A')
                    print(f"👤 Primer registro cargado: {nombre} - {rut}")
                    
                    # Mostrar último registro para detectar cambios nuevos
                    if len(self.datos_extraidos) > 1:
                        ultimo_registro = self.datos_extraidos[-1]
                        nombre_ultimo = ultimo_registro.get('NOMBRE_APELLIDOS', 'N/A')  # Nombre exacto del Excel
                        rut_ultimo = ultimo_registro.get('RUT', 'N/A')
                        print(f"👤 Último registro cargado: {nombre_ultimo} - {rut_ultimo}")
                else:
                    print(f"⚠️ Archivo Excel existe pero no contiene datos válidos")
                    
            except Exception as e:
                print(f"❌ Error cargando Excel: {e}")
                print(f"❌ Archivo problemático: {ruta_excel}")
                import traceback
                traceback.print_exc()
                self.datos_extraidos = []
        else:
            # Solo mostrar mensaje si es esperado que exista el archivo
            if hasattr(self, 'carpeta_excel'):
                print(f"ℹ️  Iniciando año {self.año_actual} sin datos previos (archivo no existe: {ruta_excel})")
    
    def cambiar_año(self, nuevo_año):
        """Cambia el año de trabajo y carga sus datos"""
        try:
            nuevo_año_int = int(nuevo_año)
            
            # Guardar datos del año actual antes de cambiar
            if hasattr(self, 'datos_extraidos') and self.datos_extraidos:
                self.guardar_datos_automatico()
            
            # Cambiar año
            self.año_actual = nuevo_año_int
            
            # Cargar datos del nuevo año
            self.cargar_datos_año()
            self.actualizar_tabla()
            self.actualizar_titulo_ventana()
            
            # Reactivar sincronización para el nuevo año
            if self.drive_local.configurado:
                self.iniciar_sincronizacion_automatica()
            
            print(f"Año cambiado exitosamente a {nuevo_año_int}")
            
        except ValueError:
            messagebox.showerror("Error", "El año debe ser un número válido")
        except Exception as e:
            messagebox.showerror("Error", f"Error cambiando año: {e}")
            print(f"Error en cambiar_año: {e}")
    
    def convertir_doc_a_docx(self, archivo_doc):
        """Convierte un archivo .doc a .docx usando LibreOffice"""
        if not self.libreoffice_path:
            messagebox.showerror("Error", "LibreOffice no está instalado.")
            return None
        
        outdir = self.carpeta_convertidos
        try:
            subprocess.run([
                self.libreoffice_path, '--headless', '--convert-to', 'docx', 
                '--outdir', outdir, archivo_doc
            ], check=True, capture_output=True)
            
            nombre = os.path.splitext(os.path.basename(archivo_doc))[0] + '.docx'
            return os.path.join(outdir, nombre)
        except Exception as e:
            messagebox.showerror("Error", f"Error convirtiendo {archivo_doc}: {e}")
            return None
    
    def convertir_docx_a_imagenes_simple(self, archivo_docx):
        """Convierte un archivo .docx a imágenes de forma simplificada"""
        try:
            # Método simplificado sin pdf2image para evitar dependencias
            from docx import Document
            import io
            
            doc = Document(archivo_docx)
            imagenes_paths = []
            
            # Buscar imágenes embebidas en el documento
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    img_data = rel.target_part.blob
                    img = Image.open(io.BytesIO(img_data))
                    
                    img_path = os.path.join(self.carpeta_imagenes, 
                                           f"{os.path.splitext(os.path.basename(archivo_docx))[0]}_embedded.png")
                    img.save(img_path, 'PNG')
                    imagenes_paths.append(img_path)
            
            # Si no hay imágenes embebidas, crear una imagen del texto completo
            if not imagenes_paths:
                texto_completo = ""
                for paragraph in doc.paragraphs:
                    texto_completo += paragraph.text + "\n"
                
                # Crear imagen simple con el texto
                img_path = os.path.join(self.carpeta_imagenes, 
                                       f"{os.path.splitext(os.path.basename(archivo_docx))[0]}_text.txt")
                with open(img_path, 'w', encoding='utf-8') as f:
                    f.write(texto_completo)
                
                # Procesar directamente el texto extraído
                return [{'texto': texto_completo, 'archivo': archivo_docx}]
            
            return imagenes_paths
        except Exception as e:
            messagebox.showerror("Error", f"Error extrayendo contenido: {e}")
            return []
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica principal"""
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame del título y selector de año
        titulo_frame = ttk.Frame(main_frame)
        titulo_frame.pack(fill=tk.X, pady=(0, 10))
        
        titulo = ttk.Label(titulo_frame, text="Sistema de Escaneo de Licencias Médicas", 
                          font=("Arial", 16, "bold"))
        titulo.pack(side=tk.LEFT)
        
        # Selector de año moderno
        año_frame = ttk.LabelFrame(titulo_frame, text="📅 Gestión de Años", padding=(10, 5))
        año_frame.pack(side=tk.RIGHT, padx=(20, 0))
        
        # Frame para los controles de año
        controles_frame = ttk.Frame(año_frame)
        controles_frame.pack(fill=tk.X)
        
        # Año actual con estilo
        actual_frame = ttk.Frame(controles_frame)
        actual_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(actual_frame, text="Año Actual:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.año_actual_label = ttk.Label(actual_frame, text=str(self.año_actual), 
                                         font=("Arial", 14, "bold"), foreground="blue")
        self.año_actual_label.pack(anchor=tk.W)
        
        # Combobox para selección rápida
        seleccion_frame = ttk.Frame(controles_frame)
        seleccion_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(seleccion_frame, text="Cambiar a:", font=("Arial", 10)).pack(anchor=tk.W)
        
        # Generar lista de años (desde 2020 hasta 2030)
        años_disponibles = [str(año) for año in range(2020, 2031)]
        self.año_combobox = ttk.Combobox(seleccion_frame, values=años_disponibles, 
                                        width=8, state="readonly")
        self.año_combobox.set(str(self.año_actual))
        self.año_combobox.pack(anchor=tk.W)
        
        # Botones de acción
        botones_frame = ttk.Frame(controles_frame)
        botones_frame.pack(side=tk.LEFT)
        
        btn_cambiar = ttk.Button(botones_frame, text="🔄 Cambiar", 
                                command=self.on_cambiar_año_moderno)
        btn_cambiar.pack(pady=(0, 2))
        
        btn_nuevo = ttk.Button(botones_frame, text="✨ Crear Nuevo", 
                              command=self.crear_nuevo_año)
        btn_nuevo.pack(pady=(2, 0))
        
        # Botón para abrir Excel
        excel_frame = ttk.Frame(controles_frame)
        excel_frame.pack(side=tk.LEFT, padx=(10, 0))
        
        btn_excel = ttk.Button(excel_frame, text="📊 Abrir Excel", 
                              command=self.abrir_excel_año)
        btn_excel.pack(pady=(0, 2))
        
        # Botón de guardado manual
        btn_guardar = ttk.Button(excel_frame, text="💾 Guardar Ahora", 
                                command=self.guardar_manual)
        btn_guardar.pack(pady=(2, 0))
        
        # Información de años disponibles
        info_frame = ttk.Frame(controles_frame)
        info_frame.pack(side=tk.LEFT, padx=(10, 0))
        
        btn_info = ttk.Button(info_frame, text="ℹ️ Info Años", 
                             command=self.mostrar_info_años)
        btn_info.pack()
        
        # Tabla de datos
        self.tree = ttk.Treeview(main_frame, columns=EXCEL_CONFIG['columnas'], show='headings', height=15)
        
        # Configurar encabezados y anchos optimizados para las columnas
        anchos_columnas = {
            'RUT': 90,
            'NOMBRE_APELLIDOS': 200,
            'ESCALAFON': 120,
            'GRADO': 60,
            'TIPO_DE_ENFERMEDAD': 120,
            'PRESTADOR': 80,
            'N_De_Licencia': 100,
            'Desde': 90,
            'Hasta': 90,
            'Dias_Usados': 80,
            'DECRETO_ALCALDICIO': 120,
            'FECHA_DE_DECRETO': 120,
            'DECRETO_ALCALDICIO_AUTORIZACION': 150,
            'FECHA_DE_DECRETO_AUTORIZACION': 150,
            'DECRETO_ALCALDICIO_RECHAZO': 140,
            'FECHA_DE_DECRETO_RECHAZO': 140,
            'DECRETO_ALCALDICIO_REDUCCION': 140,
            'FECHA_DE_DECRETO_REDUCCION': 140,
            'DECRETO_ALCALDICIO_DESCUENTO': 140,
            'FECHA_DE_DECRETO_DESCUENTO': 140
        }
        
        for col in EXCEL_CONFIG['columnas']:
            # Configurar encabezado con nombre más amigable
            nombre_amigable = col.replace('_', ' ').replace('DECRETO ALCALDICIO', 'DECRETO').replace('FECHA DE DECRETO', 'FECHA')
            self.tree.heading(col, text=nombre_amigable)
            
            # Establecer ancho optimizado
            ancho = anchos_columnas.get(col, 100)
            self.tree.column(col, width=ancho, minwidth=50)
        
        # Scrollbars para la tabla
        v_scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(main_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Barra de estado
        self.status_var = tk.StringVar(value="Listo para procesar documentos")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Botones principales - INTERFAZ SIMPLIFICADA
        btn_frame = ttk.LabelFrame(main_frame, text="🔧 Acciones Principales", padding=10)
        btn_frame.pack(fill=tk.X, pady=10)
        
        # Fila 1: Procesamiento de documentos (MÁS IMPORTANTE)
        procesamiento_frame = ttk.LabelFrame(btn_frame, text="📄 Procesamiento de Documentos", padding=5)
        procesamiento_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(procesamiento_frame, text="📁 Convertir Documentos (.doc → .docx)", 
                  command=self.convertir_documentos).pack(side=tk.LEFT, padx=5)
        ttk.Button(procesamiento_frame, text="⚡ Procesar Documentos Word", 
                  command=self.procesar_documentos_word).pack(side=tk.LEFT, padx=5)
        
        # Fila 2: Google Drive y Guardado (SIMPLIFICADO)
        drive_frame = ttk.LabelFrame(btn_frame, text="☁️ Google Drive & Guardado", padding=5)
        drive_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Botones principales de Drive
        if self.drive_local.configurado:
            ttk.Button(drive_frame, text="📁 Abrir Carpeta Drive", 
                      command=self.abrir_carpeta_drive).pack(side=tk.LEFT, padx=5)
            ttk.Button(drive_frame, text="🔗 Compartir con Colaboradores", 
                      command=self.mostrar_instrucciones_compartir).pack(side=tk.LEFT, padx=5)
        else:
            ttk.Button(drive_frame, text="⚙️ Configurar Google Drive", 
                      command=self.iniciar_configuracion_drive).pack(side=tk.LEFT, padx=5)
        
        # Botones de guardado y sincronización (DERECHA)
        ttk.Button(drive_frame, text="💾 Guardar Datos", 
                  command=self.guardar_manual).pack(side=tk.RIGHT, padx=5)
        ttk.Button(drive_frame, text="🔄 Actualizar Vista desde Drive", 
                  command=self.sincronizar_manual_desde_drive).pack(side=tk.RIGHT, padx=5)
        ttk.Button(drive_frame, text="🔄📤 Sincronización Completa", 
                  command=self.forzar_sincronizacion_completa).pack(side=tk.RIGHT, padx=5)
        
        # Fila 3: Herramientas adicionales (MENOS PROMINENTE)
        herramientas_frame = ttk.LabelFrame(btn_frame, text="�️ Herramientas", padding=5)
        herramientas_frame.pack(fill=tk.X)
        
        ttk.Button(herramientas_frame, text="📊 Ver Estadísticas", 
                  command=self.mostrar_estadisticas_sincronizacion).pack(side=tk.LEFT, padx=5)
        ttk.Button(herramientas_frame, text="🗂️ Ver Carpetas", 
                  command=self.abrir_carpeta_excel).pack(side=tk.LEFT, padx=5)
        ttk.Button(herramientas_frame, text="🧹 Limpiar Datos", 
                  command=self.limpiar_datos).pack(side=tk.LEFT, padx=5)
        
        # Estado de Drive (MÁS VISIBLE)
        estado_frame = ttk.Frame(btn_frame)
        estado_frame.pack(fill=tk.X, pady=(10, 0))
        
        estado_drive = self.obtener_estado_drive_inicial()
        self.drive_status_var = tk.StringVar(value=estado_drive)
        self.drive_status_label = ttk.Label(estado_frame, textvariable=self.drive_status_var, 
                                          font=("Arial", 11, "bold"))
        self.drive_status_label.pack()
        
        # Actualizar color del estado
        self.actualizar_color_estado_drive()
    
    def obtener_estado_drive_inicial(self):
        """Obtiene el estado inicial de Drive"""
        if hasattr(self, 'drive_simple') and self.drive_simple.configurado:
            return self.drive_simple.obtener_estado()
        else:
            return "⚙️ Drive: No configurado"
    
    def actualizar_color_estado_drive(self):
        """Actualiza el color del indicador de estado de Drive"""
        try:
            estado = self.drive_status_var.get()
            if "✓" in estado or "Activo" in estado:
                self.drive_status_label.config(foreground="green")
            elif "No configurado" in estado:
                self.drive_status_label.config(foreground="red")
            else:
                self.drive_status_label.config(foreground="orange")
        except:
            pass
    
    def seleccionar_imagen(self):
        """Permite seleccionar una imagen para procesar"""
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        if ruta:
            self.imagen_actual = ruta
            self.status_var.set(f"Imagen seleccionada: {os.path.basename(ruta)}")
    
    def convertir_documentos(self):
        """Convierte archivos .doc a .docx con barra de progreso"""
        archivos = filedialog.askopenfilenames(
            title="Seleccionar archivos .doc",
            filetypes=[("Word 97-2003", "*.doc")]
        )
        
        if archivos:
            # Ejecutar conversión en segundo plano para no congelar la UI
            threading.Thread(target=self.ejecutar_conversion_documentos, args=(archivos,), daemon=True).start()
    
    def ejecutar_conversion_documentos(self, archivos):
        """Ejecuta la conversión de documentos en segundo plano con progreso"""
        total_archivos = len(archivos)
        
        # Crear ventana de progreso
        self.root.after(0, lambda: self.crear_ventana_progreso_conversion(total_archivos))
        
        archivos_exitosos = 0
        archivos_fallidos = 0
        
        for i, archivo in enumerate(archivos, 1):
            try:
                # Actualizar progreso
                nombre_archivo = os.path.basename(archivo)
                self.root.after(0, lambda n=nombre_archivo, actual=i, total=total_archivos: 
                               self.actualizar_progreso_conversion(f"Convirtiendo: {n}", actual, total))
                
                # Convertir archivo
                resultado = self.convertir_doc_a_docx(archivo)
                
                if resultado:
                    archivos_exitosos += 1
                    self.root.after(0, lambda n=nombre_archivo: 
                                   self.agregar_log_conversion(f"✅ {n} → Convertido exitosamente"))
                else:
                    archivos_fallidos += 1
                    self.root.after(0, lambda n=nombre_archivo: 
                                   self.agregar_log_conversion(f"❌ {n} → Error en conversión"))
                
            except Exception as e:
                archivos_fallidos += 1
                self.root.after(0, lambda n=nombre_archivo, err=str(e): 
                               self.agregar_log_conversion(f"❌ {n} → Error: {err}"))
        
        # Mostrar resultado final
        self.root.after(0, lambda: self.finalizar_conversion(archivos_exitosos, archivos_fallidos, total_archivos))
    
    def crear_ventana_progreso_conversion(self, total_archivos):
        """Crea ventana de progreso para conversión de documentos"""
        self.ventana_progreso = tk.Toplevel(self.root)
        self.ventana_progreso.title("Convirtiendo documentos...")
        self.ventana_progreso.geometry("600x400")
        self.ventana_progreso.transient(self.root)
        self.ventana_progreso.grab_set()
        
        # Marco principal
        main_frame = ttk.Frame(self.ventana_progreso, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        ttk.Label(main_frame, text=f"Convirtiendo {total_archivos} documentos .doc a .docx", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        # Barra de progreso
        self.conversion_progress = ttk.Progressbar(main_frame, mode='determinate', length=400)
        self.conversion_progress.pack(pady=10)
        self.conversion_progress['maximum'] = total_archivos
        
        # Etiqueta de estado
        self.conversion_status_label = ttk.Label(main_frame, text="Iniciando conversión...")
        self.conversion_status_label.pack(pady=5)
        
        # Área de log
        ttk.Label(main_frame, text="Registro de conversión:").pack(anchor=tk.W, pady=(20, 5))
        
        # Frame para el área de texto con scrollbar
        log_frame = ttk.Frame(main_frame)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Área de texto para el log
        self.conversion_log = tk.Text(log_frame, height=12, wrap=tk.WORD)
        scrollbar_log = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.conversion_log.yview)
        self.conversion_log.configure(yscrollcommand=scrollbar_log.set)
        
        self.conversion_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_log.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botón para cancelar (opcional)
        self.btn_cancelar_conversion = ttk.Button(main_frame, text="Cancelar", 
                                                 command=self.cancelar_conversion, state=tk.NORMAL)
        self.btn_cancelar_conversion.pack(pady=10)
        
        # Variable para controlar cancelación
        self.conversion_cancelada = False
    
    def actualizar_progreso_conversion(self, mensaje, actual, total):
        """Actualiza el progreso de la conversión"""
        if hasattr(self, 'ventana_progreso') and self.ventana_progreso.winfo_exists():
            self.conversion_progress['value'] = actual
            self.conversion_status_label.config(text=f"{mensaje} ({actual}/{total})")
            self.ventana_progreso.update()
    
    def agregar_log_conversion(self, mensaje):
        """Agrega mensaje al log de conversión"""
        if hasattr(self, 'conversion_log') and self.conversion_log.winfo_exists():
            self.conversion_log.insert(tk.END, f"{mensaje}\n")
            self.conversion_log.see(tk.END)
            self.conversion_log.update()
    
    def cancelar_conversion(self):
        """Cancela la conversión en curso"""
        self.conversion_cancelada = True
        if hasattr(self, 'ventana_progreso'):
            self.ventana_progreso.destroy()
    
    def finalizar_conversion(self, exitosos, fallidos, total):
        """Finaliza el proceso de conversión y muestra resultados"""
        if hasattr(self, 'ventana_progreso') and self.ventana_progreso.winfo_exists():
            # Actualizar botón
            self.btn_cancelar_conversion.config(text="Cerrar", command=self.ventana_progreso.destroy)
            
            # Mensaje final
            if fallidos == 0:
                mensaje_final = f"🎉 ¡Conversión completada exitosamente!"
                self.agregar_log_conversion(f"\n✅ RESULTADO: {exitosos}/{total} archivos convertidos correctamente")
            else:
                mensaje_final = f"⚠️ Conversión completada con algunos errores"
                self.agregar_log_conversion(f"\n📊 RESULTADO: {exitosos} exitosos, {fallidos} fallidos de {total} total")
            
            self.conversion_status_label.config(text=mensaje_final)
            
            # Actualizar estado principal
            self.status_var.set(f"Conversión completada: {exitosos}/{total} archivos")
            
            # Abrir carpeta de documentos convertidos automáticamente
            if exitosos > 0:
                self.agregar_log_conversion(f"\n📁 Los archivos convertidos están en: {self.carpeta_convertidos}")
            
        # Mostrar notificación
        if fallidos == 0:
            messagebox.showinfo("Conversión completada", 
                               f"✅ Todos los {exitosos} archivos .doc han sido convertidos a .docx exitosamente.\n\n"
                               f"📁 Ubicación: {self.carpeta_convertidos}")
        else:
            messagebox.showwarning("Conversión completada con errores", 
                                  f"📊 Resultado:\n"
                                  f"• {exitosos} archivos convertidos exitosamente\n"
                                  f"• {fallidos} archivos fallaron\n\n"
                                  f"📁 Ubicación: {self.carpeta_convertidos}")
        
        # Abrir carpeta automáticamente si hay archivos exitosos
        if exitosos > 0:
            try:
                os.startfile(self.carpeta_convertidos)
            except:
                pass
    
    def procesar_documentos_word(self):
        """Procesa documentos Word (.doc o .docx)"""
        archivos = filedialog.askopenfilenames(
            title="Seleccionar documentos Word",
            filetypes=[("Word", "*.doc *.docx")]
        )
        
        if archivos:
            threading.Thread(target=self.ejecutar_procesamiento_word, args=(archivos,), daemon=True).start()
    
    def ejecutar_procesamiento_word(self, archivos):
        """Ejecuta el procesamiento de documentos Word en segundo plano"""
        self.root.after(0, lambda: self.status_var.set("Procesando documentos..."))
        
        archivos_procesados = 0
        errores = []
        
        for archivo in archivos:
            try:
                print(f"🔍 Procesando archivo: {os.path.basename(archivo)}")
                
                # Convertir .doc a .docx si es necesario
                if archivo.lower().endswith('.doc'):
                    print(f"   📄 Convirtiendo .doc a .docx...")
                    archivo_docx = self.convertir_doc_a_docx(archivo)
                    if not archivo_docx:
                        errores.append(f"❌ Error convirtiendo: {os.path.basename(archivo)}")
                        continue
                else:
                    archivo_docx = archivo
                
                # Extraer texto directamente del Word
                print(f"   📊 Extrayendo datos...")
                datos = self.extraer_datos_de_word(archivo_docx)
                if datos:
                    self.datos_extraidos.append(datos)
                    archivos_procesados += 1
                    print(f"   ✅ Datos extraídos exitosamente")
                else:
                    errores.append(f"❌ No se pudieron extraer datos de: {os.path.basename(archivo)}")
                    
            except Exception as e:
                error_msg = f"❌ Error procesando {os.path.basename(archivo)}: {str(e)}"
                print(error_msg)
                errores.append(error_msg)
        
        # Mostrar resultado del procesamiento
        total_archivos = len(archivos)
        print(f"\n📊 RESULTADO PROCESAMIENTO:")
        print(f"   • Total archivos: {total_archivos}")
        print(f"   • Procesados exitosamente: {archivos_procesados}")
        print(f"   • Errores: {len(errores)}")
        
        if errores:
            print("\n❌ ERRORES ENCONTRADOS:")
            for error in errores[:5]:  # Mostrar máximo 5 errores
                print(f"   {error}")
        
        # Actualizar UI en el hilo principal
        self.root.after(0, self.actualizar_tabla)
        
        # Intentar guardar solo si hay datos
        if archivos_procesados > 0:
            try:
                self.root.after(0, self.guardar_datos_automatico)
                print("✅ Guardado automático ejecutado")
            except Exception as e:
                print(f"❌ Error en guardado automático: {e}")
        
        # Mensaje final más informativo
        if archivos_procesados > 0:
            mensaje_final = f"✅ Procesamiento completado: {archivos_procesados}/{total_archivos} archivos. Total registros: {len(self.datos_extraidos)}"
        else:
            mensaje_final = f"⚠️ No se pudo procesar ningún archivo. Revisa la consola para más detalles."
        
        self.root.after(0, lambda: self.status_var.set(mensaje_final))
        print(f"\n{mensaje_final}")
    
    def extraer_datos_de_word(self, archivo_word):
        """Extrae datos directamente del archivo Word"""
        try:
            from docx import Document
            doc = Document(archivo_word)
            
            # Extraer todo el texto del documento
            texto_completo = ""
            for paragraph in doc.paragraphs:
                texto_completo += paragraph.text + "\n"
            
            # Extraer específicamente de las tablas (más importante)
            datos_tabla = {}
            for table in doc.tables:
                for row_idx, row in enumerate(table.rows):
                    fila_texto = []
                    for cell in row.cells:
                        fila_texto.append(cell.text.strip())
                    
                    # Buscar la fila que contiene los datos (no headers)
                    fila_completa = " ".join(fila_texto)
                    
                    # Si la fila contiene un RUT (números-letra), es la fila de datos
                    if re.search(r'\d{7,8}[-]?[0-9kK]', fila_completa):
                        print(f"=== FILA DE DATOS ENCONTRADA ===")
                        print(f"Contenido: {fila_texto}")
                        
                        # Mapear cada celda a su campo correspondiente basado en la posición
                        if len(fila_texto) >= 8:  # Asegurar que hay suficientes columnas
                            # Debug: mostrar toda la fila para ver las posiciones
                            print(f"DEBUG FILA COMPLETA ({len(fila_texto)} columnas):")
                            for i, celda in enumerate(fila_texto):
                                print(f"  [{i}]: '{celda}'")
                            
                            datos_tabla = {
                                'NOMBRE_APELLIDOS': fila_texto[0] if fila_texto[0] else '',
                                'RUT': fila_texto[1] if fila_texto[1] else '',
                                'ESCALAFON': fila_texto[2] if fila_texto[2] else '',
                                'GRADO': fila_texto[3] if fila_texto[3] else '',
                                'N_De_Licencia': fila_texto[4] if fila_texto[4] else '',
                                # Buscar fechas en múltiples posiciones posibles
                                'Desde': '',
                                'Hasta': '',
                                'PRESTADOR': fila_texto[8] if len(fila_texto) > 8 else ''
                            }
                            
                            # Buscar fechas en todas las posiciones posibles (5, 6, 7, 8, 9, ...)
                            fechas_encontradas = []
                            for i in range(5, len(fila_texto)):
                                celda = fila_texto[i].strip()
                                # Buscar patrones de fecha más flexibles
                                if re.match(r'\d{1,2}[/-]\d{1,2}[/-]\d{4}', celda):
                                    # Normalizar formato de fecha
                                    fecha_normalizada = celda.replace('-', '/')
                                    fechas_encontradas.append(fecha_normalizada)
                                    print(f"  Fecha encontrada en posición [{i}]: {fecha_normalizada}")
                            
                            # Asignar fechas encontradas
                            if len(fechas_encontradas) >= 1:
                                datos_tabla['Desde'] = fechas_encontradas[0]
                            if len(fechas_encontradas) >= 2:
                                datos_tabla['Hasta'] = fechas_encontradas[1]
                            elif len(fechas_encontradas) == 1:
                                # Si solo hay una fecha, podría ser "Hasta"
                                datos_tabla['Hasta'] = fechas_encontradas[0]
                            print(f"Datos extraídos de tabla: {datos_tabla}")
                        break
            
            # También extraer texto de las tablas para debug
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        texto_completo += cell.text + " "
                    texto_completo += "\n"
            
            # Mostrar texto extraído para debug
            if len(texto_completo.strip()) > 0:
                print(f"=== TEXTO EXTRAÍDO DE {os.path.basename(archivo_word)} ===")
                print(texto_completo[:800] + "..." if len(texto_completo) > 800 else texto_completo)
                print("=" * 50)
                
                # Debug específico para decreto
                print(f"=== BÚSQUEDA DE DECRETO ===")
                da_matches = re.findall(r'D\.A\s+N[°º]?\s*(\d+)', texto_completo, re.IGNORECASE)
                print(f"Matches D.A encontrados: {da_matches}")
                
                # Buscar en el nombre del archivo también
                archivo_matches = re.findall(r'N[°º]?\s*(\d+)', os.path.basename(archivo_word), re.IGNORECASE)
                print(f"Números en nombre archivo: {archivo_matches}")
                print("=" * 30)
            
            # Usar datos de tabla si están disponibles, sino usar extracción de texto
            if datos_tabla:
                datos = self.procesar_datos_tabla(datos_tabla, texto_completo)
            else:
                datos = self.extraer_datos_decreto(texto_completo)
            
            # NO agregar archivo_fuente - eliminado según solicitud del usuario
            
            return datos
        except Exception as e:
            print(f"Error procesando {archivo_word}: {e}")
            return None
    
    def procesar_datos_tabla(self, datos_tabla, texto_completo):
        """Procesa los datos extraídos específicamente de la tabla de Word - VERSIÓN MEJORADA"""
        print(f"\n🔍 PROCESAMIENTO MEJORADO DE DATOS DE TABLA")
        print(f"=" * 60)
        
        # Crear diccionario con columnas correctas
        datos = {}
        for col in EXCEL_CONFIG['columnas']:
            datos[col] = ''
        
        # SIEMPRE ASIGNAR TIPO DE ENFERMEDAD COMO "ENFERMEDAD COMÚN"
        datos['TIPO_DE_ENFERMEDAD'] = 'Enfermedad Común'
        
        # MEJORA 1: Procesamiento más robusto de datos de tabla
        print(f"📊 Datos de tabla recibidos: {len(datos_tabla)} campos")
        for campo, valor in datos_tabla.items():
            print(f"   {campo}: '{valor}'")
        
        # Procesar datos de la tabla directamente con validación mejorada
        if 'NOMBRE_APELLIDOS' in datos_tabla and datos_tabla['NOMBRE_APELLIDOS']:
            nombre = datos_tabla['NOMBRE_APELLIDOS'].upper().strip()
            # Limpiar caracteres especiales y normalizar
            nombre = re.sub(r'\s+', ' ', nombre)  # Normalizar espacios
            datos['NOMBRE_APELLIDOS'] = nombre
            print(f"✅ Nombre procesado: '{nombre}'")
        
        if 'RUT' in datos_tabla and datos_tabla['RUT']:
            rut_original = datos_tabla['RUT'].strip()
            # MEJORA: Procesamiento más robusto del RUT
            rut_limpio = re.sub(r'[^\d\-kK]', '', rut_original)  # Solo números, guión y K
            
            if rut_limpio:
                # Formatear RUT si no tiene guión
                if '-' not in rut_limpio and len(rut_limpio) >= 8:
                    rut_limpio = f"{rut_limpio[:-1]}-{rut_limpio[-1]}"
                
                # Validar formato básico del RUT
                if re.match(r'^\d{7,8}-[\dkK]$', rut_limpio):
                    datos['RUT'] = rut_limpio.upper()
                    print(f"✅ RUT procesado: '{rut_original}' → '{rut_limpio.upper()}'")
                else:
                    datos['RUT'] = rut_original  # Usar original si no se puede formatear
                    print(f"⚠️ RUT no estándar: '{rut_original}'")
            else:
                print(f"❌ RUT inválido: '{rut_original}'")
        
        if 'ESCALAFON' in datos_tabla and datos_tabla['ESCALAFON']:
            escalafon = datos_tabla['ESCALAFON'].upper().strip()
            # Normalizar escalafón común
            escalafon = re.sub(r'\s+', ' ', escalafon)
            datos['ESCALAFON'] = escalafon
            print(f"✅ Escalafón procesado: '{escalafon}'")
        
        if 'GRADO' in datos_tabla and datos_tabla['GRADO']:
            grado_original = datos_tabla['GRADO'].strip()
            # MEJORA: Procesamiento más robusto del grado
            grado_numerico = re.sub(r'[^\d\.]', '', grado_original)
            
            if grado_numerico:
                try:
                    if '.' in grado_numerico:
                        grado_final = str(int(float(grado_numerico)))
                    else:
                        grado_final = grado_numerico
                    
                    datos['GRADO'] = grado_final
                    print(f"✅ Grado procesado: '{grado_original}' → '{grado_final}'")
                except:
                    datos['GRADO'] = grado_original
                    print(f"⚠️ Grado no numérico: '{grado_original}'")
            else:
                print(f"❌ Grado inválido: '{grado_original}'")
        
        if 'N_De_Licencia' in datos_tabla and datos_tabla['N_De_Licencia']:
            licencia = datos_tabla['N_De_Licencia'].strip()
            # Limpiar caracteres no numéricos si es necesario
            datos['N_De_Licencia'] = licencia
            print(f"✅ Licencia procesada: '{licencia}'")
        
        if 'PRESTADOR' in datos_tabla and datos_tabla['PRESTADOR']:
            prestador = datos_tabla['PRESTADOR'].upper().strip()
            datos['PRESTADOR'] = prestador
            print(f"✅ Prestador procesado: '{prestador}'")
        
        # MEJORA 2: Procesamiento de fechas más inteligente y robusto
        print(f"\n📅 PROCESAMIENTO MEJORADO DE FECHAS:")
        fechas_encontradas = []
        
        # Buscar fechas en los datos de tabla
        for campo, valor in datos_tabla.items():
            if valor and isinstance(valor, str):
                # Buscar patrones de fecha más flexibles
                fechas_en_campo = re.findall(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b', valor.strip())
                for fecha in fechas_en_campo:
                    fecha_normalizada = fecha.replace('-', '/')
                    if self._validar_fecha(fecha_normalizada):
                        fechas_encontradas.append((campo, fecha_normalizada))
                        print(f"   📅 Fecha encontrada en {campo}: {fecha_normalizada}")
        
        # Asignar fechas específicas si están disponibles
        if 'Desde' in datos_tabla and datos_tabla['Desde']:
            fecha_desde = datos_tabla['Desde'].strip()
            fecha_desde_normalizada = self._normalizar_fecha(fecha_desde)
            if fecha_desde_normalizada:
                datos['Desde'] = fecha_desde_normalizada
                print(f"✅ Fecha DESDE: '{fecha_desde}' → '{fecha_desde_normalizada}'")
        
        if 'Hasta' in datos_tabla and datos_tabla['Hasta']:
            fecha_hasta = datos_tabla['Hasta'].strip()
            fecha_hasta_normalizada = self._normalizar_fecha(fecha_hasta)
            if fecha_hasta_normalizada:
                datos['Hasta'] = fecha_hasta_normalizada
                print(f"✅ Fecha HASTA: '{fecha_hasta}' → '{fecha_hasta_normalizada}'")
        
        # MEJORA 3: Asignación inteligente de fechas si no se encontraron en campos específicos
        if not datos['Desde'] and not datos['Hasta'] and len(fechas_encontradas) >= 2:
            # Asumir que la primera fecha es "Desde" y la segunda es "Hasta"
            datos['Desde'] = fechas_encontradas[0][1]
            datos['Hasta'] = fechas_encontradas[1][1]
            print(f"🔄 Fechas asignadas automáticamente:")
            print(f"   📅 Desde: {datos['Desde']} (de {fechas_encontradas[0][0]})")
            print(f"   📅 Hasta: {datos['Hasta']} (de {fechas_encontradas[1][0]})")
        elif not datos['Desde'] and len(fechas_encontradas) >= 1:
            datos['Desde'] = fechas_encontradas[0][1]
            print(f"🔄 Fecha DESDE asignada: {datos['Desde']} (de {fechas_encontradas[0][0]})")
        elif not datos['Hasta'] and len(fechas_encontradas) >= 1:
            datos['Hasta'] = fechas_encontradas[-1][1]
            print(f"🔄 Fecha HASTA asignada: {datos['Hasta']} (de {fechas_encontradas[-1][0]})")
        
        # MEJORA 4: Calcular días usados si tenemos ambas fechas
        if datos['Desde'] and datos['Hasta']:
            try:
                from datetime import datetime
                fecha_desde_obj = datetime.strptime(datos['Desde'], '%d/%m/%Y')
                fecha_hasta_obj = datetime.strptime(datos['Hasta'], '%d/%m/%Y')
                diferencia = fecha_hasta_obj - fecha_desde_obj
                dias_calculados = diferencia.days + 1  # +1 para incluir ambos días
                datos['Dias_Usados'] = str(dias_calculados)
                print(f"🔢 Días calculados: {dias_calculados} días")
            except Exception as e:
                print(f"⚠️ Error calculando días: {e}")
                datos['Dias_Usados'] = ''
        
        # MEJORA 5: Búsqueda mejorada de decreto en el texto completo
        print(f"\n📋 BÚSQUEDA MEJORADA DE DECRETO:")
        decreto_encontrado = self._buscar_decreto_mejorado(datos, texto_completo)
        
        # MEJORA 6: Búsqueda de fecha del decreto
        if not datos['FECHA_DE_DECRETO']:
            fecha_decreto = self._buscar_fecha_decreto(texto_completo, datos)
            if fecha_decreto:
                datos['FECHA_DE_DECRETO'] = fecha_decreto
                print(f"✅ Fecha decreto encontrada: {fecha_decreto}")
        
        # MEJORA 7: Extraer información de decretos específicos
        self.extraer_decretos_especificos(datos, texto_completo)
        
        # MEJORA 8: Reporte final mejorado
        print(f"\n📊 REPORTE FINAL DE EXTRACCIÓN:")
        campos_criticos = ['RUT', 'NOMBRE_APELLIDOS', 'Desde', 'Hasta', 'DECRETO_ALCALDICIO', 'N_De_Licencia']
        campos_completos = 0
        for campo in campos_criticos:
            valor = datos.get(campo, '')
            if valor and str(valor).strip():
                estado = "✅"
                campos_completos += 1
            else:
                estado = "❌"
            print(f"   {estado} {campo}: '{valor}'")
        
        porcentaje_completitud = (campos_completos / len(campos_criticos)) * 100
        print(f"\n🎯 COMPLETITUD: {campos_completos}/{len(campos_criticos)} ({porcentaje_completitud:.1f}%)")
        
        if porcentaje_completitud < 70:
            print(f"⚠️ ADVERTENCIA: Completitud baja - revisar documento")
        elif porcentaje_completitud >= 90:
            print(f"🎉 EXCELENTE: Extracción muy completa")
        
        print("=" * 60)
        return datos
    
    def _validar_fecha(self, fecha_str):
        """Valida si una fecha tiene formato válido"""
        try:
            from datetime import datetime
            datetime.strptime(fecha_str, '%d/%m/%Y')
            return True
        except:
            return False
    
    def _normalizar_fecha(self, fecha_str):
        """Normaliza una fecha a formato dd/mm/yyyy"""
        if not fecha_str:
            return None
        
        # Limpiar la fecha
        fecha_limpia = fecha_str.strip()
        
        # Reemplazar separadores
        fecha_limpia = fecha_limpia.replace('-', '/')
        
        # Validar formato básico
        if re.match(r'\d{1,2}/\d{1,2}/\d{4}', fecha_limpia):
            if self._validar_fecha(fecha_limpia):
                return fecha_limpia
        
        return None
    
    def _buscar_decreto_mejorado(self, datos, texto_completo):
        """Búsqueda mejorada de decreto en el texto"""
        decreto_encontrado = False
        
        # Estrategia 1: Buscar "D.A N° XX" en el título
        da_match = re.search(r'D\.A\s+N[°º]?\s*(\d+)', texto_completo, re.IGNORECASE)
        if da_match:
            datos['DECRETO_ALCALDICIO'] = str(int(da_match.group(1)))
            decreto_encontrado = True
            print(f"✅ Decreto D.A encontrado: {da_match.group(1)}")
        
        # Estrategia 2: Patrones alternativos más amplios
        if not decreto_encontrado:
            decreto_patterns = [
                r'DECRETO\s+ALCALDICIO\s+N[°º]?\s*(\d+)',
                r'DECRETO\s+N[°º]?\s*(\d+)',
                r'D\.A\.?\s+N[°º]?\s*(\d+)',
                r'Decreto\s+Alcaldicio\s+N[°º]?\s*(\d+)',
                r'Tramita\s+Licencia\s+Médica.*?N[°º]?\s*(\d+)',
                r'N[°º]\s*(\d{2,4})\s*(?:del|/)',  # Patrones más generales
                r'número\s+(\d{2,4})',
                r'Nº\s*(\d{2,4})'
            ]
            
            for i, pattern in enumerate(decreto_patterns):
                match = re.search(pattern, texto_completo, re.IGNORECASE)
                if match:
                    decreto_num = str(int(match.group(1)))
                    # Validar que el número sea razonable (entre 1 y 9999)
                    if 1 <= int(decreto_num) <= 9999:
                        datos['DECRETO_ALCALDICIO'] = decreto_num
                        decreto_encontrado = True
                        print(f"✅ Decreto encontrado (patrón {i+1}): {decreto_num}")
                        break
        
        # Estrategia 3: Buscar en nombre del archivo (como información adicional)
        # Comentado - no usamos archivo_fuente según solicitud del usuario
        
        # Estrategia 4: Buscar números de 2-4 dígitos que puedan ser decreto
        if not decreto_encontrado:
            numeros_posibles = re.findall(r'\b(\d{2,4})\b', texto_completo)
            if numeros_posibles:
                # Filtrar números que no sean años, días o meses
                for num in numeros_posibles:
                    num_int = int(num)
                    if 50 <= num_int <= 9999:  # Rango razonable para decretos
                        datos['DECRETO_ALCALDICIO'] = str(num_int)
                        decreto_encontrado = True
                        print(f"⚠️ Decreto inferido: {num_int} (puede requerir verificación)")
                        break
        
        if not decreto_encontrado:
            print(f"❌ No se encontró decreto en el documento")
        
        return decreto_encontrado
    
    def _buscar_fecha_decreto(self, texto_completo, datos):
        """Busca la fecha del decreto en el texto"""
        # Buscar todas las fechas en el documento
        fechas_encontradas = re.findall(r'(\d{1,2}/\d{1,2}/\d{4})', texto_completo)
        
        if fechas_encontradas:
            # Filtrar fechas que no sean las fechas de licencia
            fecha_desde = datos.get('Desde', '')
            fecha_hasta = datos.get('Hasta', '')
            
            for fecha in fechas_encontradas:
                if fecha != fecha_desde and fecha != fecha_hasta:
                    if self._validar_fecha(fecha):
                        return fecha
            
            # Si no se encontró fecha diferente, usar la primera
            if self._validar_fecha(fechas_encontradas[0]):
                return fechas_encontradas[0]
        
        return None
    
    def extraer_decretos_especificos(self, datos, texto_completo):
        """Extrae información específica según el tipo de decreto"""
        try:
            # Buscar indicadores de tipo de decreto
            if re.search(r'tramita\s+licencia\s+m[eé]dica', texto_completo, re.IGNORECASE):
                datos['TIPO_DECRETO'] = 'Licencia Médica'
                print(f"✅ Tipo de decreto identificado: Licencia Médica")
            
            # Buscar institución médica
            institucion_match = re.search(r'(HOSPITAL|CLÍNICA|CENTRO\s+MÉDICO|CESFAM|CONSULTORIO)[^.]{0,50}', texto_completo, re.IGNORECASE)
            if institucion_match:
                datos['INSTITUCION_MEDICA'] = institucion_match.group(0).strip()
                print(f"✅ Institución médica: {datos['INSTITUCION_MEDICA']}")
            
            # Buscar diagnóstico
            diagnostico_patterns = [
                r'DIAGNÓSTICO[:\s]*([^\n]{10,100})',
                r'DIAGNÓSTICO[:\s]*(.{10,100}?)(?:\n|$)',
                r'Diagnóstico[:\s]*([^\n]{10,100})'
            ]
            
            for pattern in diagnostico_patterns:
                diag_match = re.search(pattern, texto_completo, re.IGNORECASE)
                if diag_match:
                    diagnostico = diag_match.group(1).strip()
                    if len(diagnostico) > 5:  # Asegurar que no sea muy corto
                        datos['DIAGNOSTICO'] = diagnostico
                        print(f"✅ Diagnóstico encontrado: {diagnostico[:50]}...")
                        break
            
            # Buscar tipo de licencia
            tipo_licencia_patterns = [
                'REPOSO',
                'MATERNAL',
                'POSTNATAL',
                'ACCIDENTE',
                'ENFERMEDAD'
            ]
            
            for tipo in tipo_licencia_patterns:
                if re.search(tipo, texto_completo, re.IGNORECASE):
                    datos['TIPO_LICENCIA'] = tipo
                    print(f"✅ Tipo de licencia: {tipo}")
                    break
            
        except Exception as e:
            print(f"⚠️ Error extrayendo decretos específicos: {e}")
    
    def generar_reporte_extraccion(self, datos):
        """Genera un reporte detallado de la extracción"""
        reporte = []
        reporte.append("=" * 80)
        reporte.append("📊 REPORTE DETALLADO DE EXTRACCIÓN")
        reporte.append("=" * 80)
        
        # Información básica
        reporte.append("\n🆔 INFORMACIÓN BÁSICA:")
        campos_basicos = ['RUT', 'NOMBRE_APELLIDOS', 'N_De_Licencia']
        for campo in campos_basicos:
            valor = datos.get(campo, 'NO ENCONTRADO')
            reporte.append(f"   • {campo}: {valor}")
        
        # Fechas
        reporte.append("\n📅 INFORMACIÓN DE FECHAS:")
        campos_fechas = ['Desde', 'Hasta', 'FECHA_DE_DECRETO', 'Dias_Usados']
        for campo in campos_fechas:
            valor = datos.get(campo, 'NO ENCONTRADO')
            reporte.append(f"   • {campo}: {valor}")
        
        # Decreto
        reporte.append("\n📋 INFORMACIÓN DE DECRETO:")
        campos_decreto = ['DECRETO_ALCALDICIO', 'TIPO_DECRETO']
        for campo in campos_decreto:
            valor = datos.get(campo, 'NO ENCONTRADO')
            reporte.append(f"   • {campo}: {valor}")
        
        # Información médica (si está disponible)
        if any(key in datos for key in ['INSTITUCION_MEDICA', 'DIAGNOSTICO', 'TIPO_LICENCIA']):
            reporte.append("\n🏥 INFORMACIÓN MÉDICA:")
            campos_medicos = ['INSTITUCION_MEDICA', 'DIAGNOSTICO', 'TIPO_LICENCIA']
            for campo in campos_medicos:
                if campo in datos:
                    valor = datos[campo]
                    reporte.append(f"   • {campo}: {valor}")
        
        # Estadísticas de completitud
        total_campos = len([k for k in datos if k not in ['archivo_fuente']])  # Excluir campos internos
        campos_completos = len([v for v in datos.values() if v and str(v).strip()])
        completitud = (campos_completos / total_campos) * 100 if total_campos > 0 else 0
        
        reporte.append(f"\n📈 ESTADÍSTICAS:")
        reporte.append(f"   • Campos completados: {campos_completos}/{total_campos}")
        reporte.append(f"   • Completitud: {completitud:.1f}%")
        
        if completitud >= 90:
            reporte.append("   • Estado: 🎉 EXCELENTE")
        elif completitud >= 70:
            reporte.append("   • Estado: ✅ BUENO")
        elif completitud >= 50:
            reporte.append("   • Estado: ⚠️ REGULAR")
        else:
            reporte.append("   • Estado: ❌ DEFICIENTE")
        
        reporte.append("=" * 80)
        
        print("\n".join(reporte))
        return reporte
        
        # Buscar decreto en el texto completo - MEJORADO
        decreto_encontrado = False
        
        # Estrategia 1: Buscar "D.A N° XX" en el título
        da_match = re.search(r'D\.A\s+N[°º]?\s*(\d+)', texto_completo, re.IGNORECASE)
        if da_match:
            datos['DECRETO_ALCALDICIO'] = str(int(da_match.group(1)))  # Convertir a entero y luego a string
            decreto_encontrado = True
            print(f"Decreto encontrado en título D.A: {da_match.group(1)}")
        
        # Estrategia 2: Buscar patrones alternativos de decreto
        if not decreto_encontrado:
            decreto_patterns = [
                r'DECRETO\s+ALCALDICIO\s+N[°º]?\s*(\d+)',
                r'DECRETO\s+N[°º]?\s*(\d+)',
                r'D\.A\.?\s+N[°º]?\s*(\d+)',
                r'Decreto\s+Alcaldicio\s+N[°º]?\s*(\d+)',
                r'Tramita\s+Licencia\s+Médica.*?N[°º]?\s*(\d+)'
            ]
            
            for pattern in decreto_patterns:
                match = re.search(pattern, texto_completo, re.IGNORECASE)
                if match:
                    datos['DECRETO_ALCALDICIO'] = str(int(match.group(1)))  # Convertir a entero y luego a string
                    decreto_encontrado = True
                    print(f"Decreto encontrado con patrón: {match.group(1)}")
                    break
        
        # Estrategia 3: Buscar en el nombre del archivo si está disponible
        # Estrategia 3: Buscar en nombre del archivo (eliminado según solicitud)
        # Comentado - no usamos archivo_fuente según solicitud del usuario
        
        # Estrategia 4: Buscar número de 2-3 dígitos en el documento que pueda ser decreto
        if not decreto_encontrado:
            numeros_posibles = re.findall(r'\b(\d{2,3})\b', texto_completo)
            if numeros_posibles:
                # Tomar el primer número de 2-3 dígitos que no sea año, día o mes
                for num in numeros_posibles:
                    if 10 <= int(num) <= 999 and int(num) not in [2024, 2025, 2026]:
                        datos['DECRETO_ALCALDICIO'] = str(int(num))  # Convertir a entero y luego a string
                        print(f"Decreto inferido: {num}")
                        break
        
        # Buscar fecha del decreto en el texto
        fechas_decreto = re.findall(r'(\d{1,2}/\d{1,2}/\d{4})', texto_completo)
        if fechas_decreto:
            # Tomar la primera fecha que no sea de la tabla (generalmente es la fecha del decreto)
            for fecha in fechas_decreto:
                if fecha != datos['Desde'] and fecha != datos['Hasta']:
                    datos['FECHA_DE_DECRETO'] = fecha
                    break
            if not datos['FECHA_DE_DECRETO'] and fechas_decreto:
                datos['FECHA_DE_DECRETO'] = fechas_decreto[0]
        
        # Extraer información de decretos específicos (AUTORIZACIÓN, RECHAZO, REDUCCIÓN, DESCUENTO)
        self.extraer_decretos_especificos(datos, texto_completo)
        
        print(f"=== DATOS FINALES PROCESADOS ===")
        campos_criticos = ['RUT', 'NOMBRE_APELLIDOS', 'Desde', 'Hasta', 'DECRETO_ALCALDICIO']
        for campo in campos_criticos:
            valor = datos.get(campo, 'NO_ENCONTRADO')
            estado = "✅" if valor and str(valor).strip() != '' else "❌ VACÍO"
            print(f"{campo}: '{valor}' [{estado}]")
        
        print("\nTODOS LOS CAMPOS:")
        for key, value in datos.items():
            print(f"{key}: {value}")
        print("=" * 40)
        
        return datos
    
    def extraer_decretos_especificos(self, datos, texto_completo):
        """Extrae información de decretos específicos (autorización, rechazo, reducción, descuento)"""
        
        # Buscar decreto de AUTORIZACIÓN
        decreto_auth = re.search(PATRONES['decreto_autorizacion'], texto_completo, re.IGNORECASE)
        if decreto_auth:
            datos['DECRETO_ALCALDICIO_AUTORIZACION'] = str(int(decreto_auth.group(1)))
        
        fecha_auth = re.search(PATRONES['fecha_autorizacion'], texto_completo, re.IGNORECASE)
        if fecha_auth:
            datos['FECHA_DE_DECRETO_AUTORIZACION'] = fecha_auth.group(1)
        
        # Buscar decreto de RECHAZO
        decreto_rechazo = re.search(PATRONES['decreto_rechazo'], texto_completo, re.IGNORECASE)
        if decreto_rechazo:
            datos['DECRETO_ALCALDICIO_RECHAZO'] = str(int(decreto_rechazo.group(1)))
        
        fecha_rechazo = re.search(PATRONES['fecha_rechazo'], texto_completo, re.IGNORECASE)
        if fecha_rechazo:
            datos['FECHA_DE_DECRETO_RECHAZO'] = fecha_rechazo.group(1)
        
        # Buscar decreto de REDUCCIÓN
        decreto_reduccion = re.search(PATRONES['decreto_reduccion'], texto_completo, re.IGNORECASE)
        if decreto_reduccion:
            datos['DECRETO_ALCALDICIO_REDUCCION'] = str(int(decreto_reduccion.group(1)))
        
        fecha_reduccion = re.search(PATRONES['fecha_reduccion'], texto_completo, re.IGNORECASE)
        if fecha_reduccion:
            datos['FECHA_DE_DECRETO_REDUCCION'] = fecha_reduccion.group(1)
        
        # Buscar decreto de DESCUENTO
        decreto_descuento = re.search(PATRONES['decreto_descuento'], texto_completo, re.IGNORECASE)
        if decreto_descuento:
            datos['DECRETO_ALCALDICIO_DESCUENTO'] = str(int(decreto_descuento.group(1)))
        
        fecha_descuento = re.search(PATRONES['fecha_descuento'], texto_completo, re.IGNORECASE)
        if fecha_descuento:
            datos['FECHA_DE_DECRETO_DESCUENTO'] = fecha_descuento.group(1)

    def extraer_datos_de_imagen(self, ruta_imagen):
        """Extrae datos de una imagen usando OCR"""
        try:
            img = Image.open(ruta_imagen)
            texto = pytesseract.image_to_string(img, lang=TESSERACT_CONFIG['language'])
            
            datos = self.extraer_datos_decreto(texto)
            # NO agregar archivo_fuente - eliminado según solicitud del usuario
            
            return datos
        except Exception:
            return None
    
    def abrir_carpeta_convertidos(self):
        """Abre la carpeta de documentos convertidos"""
        os.startfile(self.carpeta_convertidos)
    
    def abrir_carpeta_excel(self):
        """Abre la carpeta de archivos Excel"""
        os.startfile(self.carpeta_excel)
    
    def mostrar_datos_debug(self):
        """Muestra una ventana con todos los datos extraídos para debug"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Datos Extraídos (Debug)")
        ventana.geometry("900x500")
        
        text = tk.Text(ventana, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(ventana, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        for i, d in enumerate(self.datos_extraidos):
            text.insert(tk.END, f"=== REGISTRO {i+1} ===\n")
            for key, value in d.items():
                text.insert(tk.END, f"{key}: {value}\n")
            text.insert(tk.END, "\n")
    
    def actualizar_titulo_ventana(self):
        """Actualiza el título de la ventana con el año actual"""
        self.root.title(f"Sistema de Escaneo de Licencias Médicas - Año {self.año_actual}")
    
    def on_cambiar_año_moderno(self):
        """Maneja el cambio de año con el nuevo sistema moderno"""
        año_seleccionado = self.año_combobox.get()
        
        if not año_seleccionado:
            messagebox.showwarning("Seleccionar Año", "Por favor selecciona un año de la lista")
            return
        
        if año_seleccionado == str(self.año_actual):
            messagebox.showinfo("Mismo Año", f"Ya estás trabajando en el año {año_seleccionado}")
            return
        
        # Confirmar cambio si hay datos sin guardar
        respuesta = messagebox.askyesno(
            "Confirmar Cambio de Año", 
            f"¿Cambiar del año {self.año_actual} al año {año_seleccionado}?\n\n"
            f"Los datos actuales se guardarán automáticamente."
        )
        
        if respuesta:
            # Guardar datos actuales
            self.guardar_datos_automatico()
            
            # Cambiar año
            self.cambiar_año(año_seleccionado)
            
            # Actualizar UI
            self.actualizar_ui_año()
            
            self.status_var.set(f"Año cambiado a {año_seleccionado} ✓")
    
    def crear_nuevo_año(self):
        """Crea un nuevo año de trabajo"""
        ventana_nuevo = tk.Toplevel(self.root)
        ventana_nuevo.title("Crear Nuevo Año")
        ventana_nuevo.geometry("400x300")
        ventana_nuevo.resizable(False, False)
        
        # Centrar ventana
        ventana_nuevo.transient(self.root)
        ventana_nuevo.grab_set()
        
        main_frame = ttk.Frame(ventana_nuevo)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        titulo = ttk.Label(main_frame, text="✨ Crear Nuevo Año", 
                          font=("Arial", 16, "bold"))
        titulo.pack(pady=(0, 20))
        
        # Selección de año
        año_frame = ttk.LabelFrame(main_frame, text="Configuración del Año", padding=10)
        año_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(año_frame, text="Selecciona el año a crear:", 
                 font=("Arial", 11)).pack(anchor=tk.W, pady=(0, 10))
        
        # Lista de años disponibles para crear
        años_futuros = [str(año) for año in range(2024, 2035)]
        año_nuevo_var = tk.StringVar()
        año_combo = ttk.Combobox(año_frame, textvariable=año_nuevo_var,
                                values=años_futuros, width=15, state="readonly")
        año_combo.set(str(datetime.now().year + 1))  # Año siguiente por defecto
        año_combo.pack(anchor=tk.W, pady=(0, 10))
        
        # Opciones de creación
        opciones_frame = ttk.LabelFrame(main_frame, text="Opciones de Creación", padding=10)
        opciones_frame.pack(fill=tk.X, pady=(0, 20))
        
        copiar_datos_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opciones_frame, text="Copiar estructura del año actual", 
                       variable=copiar_datos_var).pack(anchor=tk.W, pady=2)
        
        crear_carpetas_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opciones_frame, text="Crear carpetas de trabajo", 
                       variable=crear_carpetas_var).pack(anchor=tk.W, pady=2)
        
        sincronizar_drive_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opciones_frame, text="Sincronizar con Google Drive", 
                       variable=sincronizar_drive_var).pack(anchor=tk.W, pady=2)
        
        # Información
        info_frame = ttk.LabelFrame(main_frame, text="Información", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        info_text = tk.Text(info_frame, height=4, wrap=tk.WORD, 
                           font=("Arial", 9), state=tk.DISABLED)
        info_text.pack(fill=tk.X)
        
        info_text.config(state=tk.NORMAL)
        info_text.insert(tk.END, "Se creará un nuevo archivo Excel para el año seleccionado.\n"
                                "El archivo se guardará automáticamente en Google Drive.\n"
                                "Podrás cambiar entre años usando el selector principal.")
        info_text.config(state=tk.DISABLED)
        
        # Botones
        botones_frame = ttk.Frame(main_frame)
        botones_frame.pack(fill=tk.X)
        
        def crear_año():
            año_seleccionado = año_nuevo_var.get()
            if not año_seleccionado:
                messagebox.showwarning("Año Requerido", "Selecciona un año para crear")
                return
            
            # Verificar si ya existe
            ruta_excel = os.path.join(self.carpeta_excel, f"Licencias_Medicas_{año_seleccionado}.xlsx")
            if os.path.exists(ruta_excel):
                respuesta = messagebox.askyesno(
                    "Año Existente", 
                    f"El año {año_seleccionado} ya existe.\n¿Quieres cambiarte a ese año?"
                )
                if respuesta:
                    ventana_nuevo.destroy()
                    self.año_combobox.set(año_seleccionado)
                    self.on_cambiar_año_moderno()
                return
            
            # Crear el nuevo año
            try:
                # Crear estructura básica
                if copiar_datos_var.get() and self.datos_extraidos:
                    # Crear con estructura pero sin datos
                    df = pd.DataFrame(columns=EXCEL_CONFIG['columnas'])
                else:
                    # Crear completamente vacío
                    df = pd.DataFrame(columns=EXCEL_CONFIG['columnas'])
                
                # Guardar Excel
                with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
                
                # Sincronizar con Drive si está configurado
                if sincronizar_drive_var.get():
                    if self.drive_local.configurado:
                        self.drive_local.guardar_a_drive(ruta_excel, año_seleccionado)
                    elif self.drive_conectado and self.drive_sync:
                        threading.Thread(
                            target=self.drive_sync.subir_archivo,
                            args=(ruta_excel,),
                            daemon=True
                        ).start()
                
                ventana_nuevo.destroy()
                
                # Cambiar al nuevo año
                self.año_combobox.set(año_seleccionado)
                self.on_cambiar_año_moderno()
                
                messagebox.showinfo("Año Creado", 
                                   f"Año {año_seleccionado} creado exitosamente!\n"
                                   f"Ya puedes comenzar a trabajar en este año.")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error creando el año: {e}")
        
        ttk.Button(botones_frame, text="✨ Crear Año", 
                  command=crear_año).pack(side=tk.LEFT)
        ttk.Button(botones_frame, text="Cancelar", 
                  command=ventana_nuevo.destroy).pack(side=tk.RIGHT)
    
    def mostrar_info_años(self):
        """Muestra información sobre los años disponibles"""
        ventana_info = tk.Toplevel(self.root)
        ventana_info.title("Información de Años")
        ventana_info.geometry("600x500")
        ventana_info.resizable(True, True)
        
        # Centrar ventana
        ventana_info.transient(self.root)
        
        main_frame = ttk.Frame(ventana_info)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        titulo = ttk.Label(main_frame, text="📊 Información de Años Disponibles", 
                          font=("Arial", 16, "bold"))
        titulo.pack(pady=(0, 20))
        
        # Frame con scrollbar para la lista
        lista_frame = ttk.LabelFrame(main_frame, text="Años con Datos", padding=10)
        lista_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Crear Treeview para mostrar información
        columnas = ['Año', 'Registros', 'Última Modificación', 'Tamaño', 'Estado']
        tree_info = ttk.Treeview(lista_frame, columns=columnas, show='headings', height=15)
        
        # Configurar columnas
        tree_info.heading('Año', text='Año')
        tree_info.heading('Registros', text='Registros')
        tree_info.heading('Última Modificación', text='Última Modificación')
        tree_info.heading('Tamaño', text='Tamaño')
        tree_info.heading('Estado', text='Estado')
        
        tree_info.column('Año', width=80)
        tree_info.column('Registros', width=100)
        tree_info.column('Última Modificación', width=150)
        tree_info.column('Tamaño', width=100)
        tree_info.column('Estado', width=120)
        
        # Scrollbar
        scrollbar_info = ttk.Scrollbar(lista_frame, orient=tk.VERTICAL, command=tree_info.yview)
        tree_info.configure(yscrollcommand=scrollbar_info.set)
        
        tree_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_info.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Obtener información de archivos
        archivos_info = []
        
        try:
            # Buscar archivos Excel
            if os.path.exists(self.carpeta_excel):
                for archivo in os.listdir(self.carpeta_excel):
                    if archivo.startswith('Licencias_Medicas_') and archivo.endswith('.xlsx'):
                        try:
                            # Extraer año del nombre
                            año = archivo.replace('Licencias_Medicas_', '').replace('.xlsx', '')
                            ruta_archivo = os.path.join(self.carpeta_excel, archivo)
                            
                            # Obtener información del archivo
                            stat = os.stat(ruta_archivo)
                            tamaño = f"{stat.st_size / 1024:.1f} KB"
                            modificacion = datetime.fromtimestamp(stat.st_mtime).strftime('%d/%m/%Y %H:%M')
                            
                            # Contar registros
                            try:
                                df = pd.read_excel(ruta_archivo)
                                registros = len(df)
                            except:
                                registros = "Error"
                            
                            # Estado
                            estado = "📍 Actual" if año == str(self.año_actual) else "📄 Disponible"
                            
                            archivos_info.append((año, registros, modificacion, tamaño, estado))
                            
                        except Exception as e:
                            print(f"Error procesando {archivo}: {e}")
        
        except Exception as e:
            print(f"Error obteniendo información de archivos: {e}")
        
        # Ordenar por año descendente
        archivos_info.sort(key=lambda x: int(x[0]) if x[0].isdigit() else 0, reverse=True)
        
        # Insertar datos en el tree
        for info in archivos_info:
            tree_info.insert('', tk.END, values=info)
        
        # Frame de información adicional
        info_adicional = ttk.LabelFrame(main_frame, text="Información Adicional", padding=10)
        info_adicional.pack(fill=tk.X)
        
        # Estadísticas generales
        total_años = len(archivos_info)
        total_registros = sum(int(info[1]) if str(info[1]).isdigit() else 0 for info in archivos_info)
        
        stats_text = f"""📈 Estadísticas:
• Total de años con datos: {total_años}
• Total de registros: {total_registros}
• Año actual de trabajo: {self.año_actual}
• Sincronización Drive: {'✅ Activa' if self.drive_local.configurado else '❌ Inactiva'}

💡 Acciones disponibles:
• Doble clic en un año para cambiarte a ese año
• Usa "Crear Nuevo" para años futuros
• Los datos se sincronizan automáticamente con Drive"""
        
        ttk.Label(info_adicional, text=stats_text, justify=tk.LEFT).pack(anchor=tk.W)
        
        # Funcionalidad de doble clic
        def on_double_click(event):
            item = tree_info.selection()[0]
            año_seleccionado = tree_info.item(item, 'values')[0]
            
            if año_seleccionado != str(self.año_actual):
                respuesta = messagebox.askyesno(
                    "Cambiar Año",
                    f"¿Cambiar al año {año_seleccionado}?"
                )
                if respuesta:
                    ventana_info.destroy()
                    self.año_combobox.set(año_seleccionado)
                    self.on_cambiar_año_moderno()
        
        tree_info.bind('<Double-1>', on_double_click)
        
        # Botón cerrar
        ttk.Button(main_frame, text="Cerrar", command=ventana_info.destroy).pack(pady=10)
    
    def actualizar_ui_año(self):
        """Actualiza la interfaz cuando cambia el año"""
        self.año_actual_label.config(text=str(self.año_actual))
        self.año_combobox.set(str(self.año_actual))
        self.actualizar_titulo_ventana()
    
    def abrir_excel_año(self):
        """Abre el archivo Excel del año actual con opciones inteligentes"""
        ruta_excel_local = self.obtener_ruta_excel_año()
        ruta_excel_drive = None
        
        # Si Drive está configurado, priorizar archivo de Drive
        if self.drive_local.configurado:
            ruta_excel_drive = self.drive_local.obtener_ruta_excel(self.año_actual)
        
        # Determinar qué archivo abrir
        archivo_a_abrir = None
        ubicacion = "local"
        
        if ruta_excel_drive and os.path.exists(ruta_excel_drive):
            archivo_a_abrir = ruta_excel_drive
            ubicacion = "Google Drive"
        elif os.path.exists(ruta_excel_local):
            archivo_a_abrir = ruta_excel_local
            ubicacion = "local"
        
        if archivo_a_abrir:
            try:
                os.startfile(archivo_a_abrir)
                self.status_var.set(f"Excel {self.año_actual} abierto desde {ubicacion}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo Excel:\n{e}")
        else:
            # No existe el archivo, preguntar si crear
            respuesta = messagebox.askyesno(
                "Archivo No Encontrado",
                f"No existe archivo Excel para el año {self.año_actual}.\n\n"
                f"¿Quieres crear un archivo nuevo para este año?"
            )
            
            if respuesta:
                self.crear_excel_año_actual()
    
    def crear_excel_año_actual(self):
        """Crea un archivo Excel para el año actual"""
        try:
            ruta_excel = self.obtener_ruta_excel_año()
            
            # Crear DataFrame vacío con las columnas correctas
            df = pd.DataFrame(columns=EXCEL_CONFIG['columnas'])
            
            # Guardar archivo
            with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
            
            # Sincronizar con Drive si está configurado
            if self.drive_local.configurado:
                self.drive_local.guardar_a_drive(ruta_excel, self.año_actual)
            elif self.drive_conectado and self.drive_sync:
                threading.Thread(
                    target=self.drive_sync.subir_archivo,
                    args=(ruta_excel,),
                    daemon=True
                ).start()
            
            messagebox.showinfo("Archivo Creado", 
                               f"Archivo Excel creado para el año {self.año_actual}")
            
            # Abrir el archivo recién creado
            os.startfile(ruta_excel)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error creando archivo Excel: {e}")
    
    def guardar_manual(self):
        """Guarda manualmente los datos actuales al Excel y sincroniza con Drive"""
        try:
            # Verificar que hay datos para guardar
            if not hasattr(self, 'datos_extraidos') or not self.datos_extraidos:
                messagebox.showinfo("Sin Datos", "No hay datos para guardar en el año actual.")
                return
            
            # Verificar que las variables necesarias existen
            if not hasattr(self, 'drive_local'):
                messagebox.showerror("Error", "Sistema Drive no inicializado correctamente.")
                return
            
            # Mostrar ventana de progreso
            ventana_progreso = tk.Toplevel(self.root)
            ventana_progreso.title("Guardando Datos")
            ventana_progreso.geometry("400x250")
            ventana_progreso.resizable(False, False)
            
            # Centrar ventana
            ventana_progreso.transient(self.root)
            ventana_progreso.grab_set()
            
            main_frame = ttk.Frame(ventana_progreso)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            # Título
            titulo = ttk.Label(main_frame, text="💾 Guardando Datos", 
                              font=("Arial", 14, "bold"))
            titulo.pack(pady=(0, 20))
            
            # Información de guardado
            info_label = ttk.Label(main_frame, text=f"Año: {self.año_actual} | Registros: {len(self.datos_extraidos)}", 
                                  font=("Arial", 10))
            info_label.pack(pady=(0, 10))
            
            # Barra de progreso indeterminada
            progress = ttk.Progressbar(main_frame, mode='indeterminate')
            progress.pack(fill=tk.X, pady=(0, 10))
            progress.start()
            
            # Etiqueta de estado
            estado_label = ttk.Label(main_frame, text="Preparando guardado...", 
                                   font=("Arial", 10))
            estado_label.pack(pady=(0, 10))
            
            def actualizar_estado(mensaje):
                try:
                    estado_label.config(text=mensaje)
                    ventana_progreso.update()
                except:
                    pass
            
            def guardar_en_background():
                try:
                    # Paso 1: Guardar localmente
                    self.root.after(0, lambda: actualizar_estado("Guardando archivo Excel local..."))
                    
                    # Usar el método correcto de guardado
                    if hasattr(self, 'guardar_datos_automatico_original'):
                        resultado_local = self.guardar_datos_automatico_original()
                    else:
                        # Fallback: guardar directamente
                        resultado_local = self.guardar_excel_directo()
                    
                    if not resultado_local:
                        raise Exception("Error guardando archivo local")
                    
                    # Paso 2: Sincronizar con Drive
                    if hasattr(self, 'drive_local') and self.drive_local.configurado:
                        self.root.after(0, lambda: actualizar_estado("Sincronizando con Google Drive..."))
                        ruta_excel = self.obtener_ruta_excel_año()
                        exito, mensaje = self.drive_local.guardar_a_drive(ruta_excel, self.año_actual)
                        
                        if not exito:
                            raise Exception(f"Error sincronizando con Drive: {mensaje}")
                        
                        self.root.after(0, lambda: actualizar_estado("Verificando sincronización..."))
                        # Verificar que la sincronización fue exitosa
                        self.drive_local.refrescar_archivo(self.año_actual,ruta_excel)
                        
                    elif hasattr(self, 'drive_conectado') and hasattr(self, 'drive_sync') and self.drive_conectado and self.drive_sync:
                        self.root.after(0, lambda: actualizar_estado("Subiendo a Google Drive API..."))
                        ruta_excel = self.obtener_ruta_excel_año()
                        exito, mensaje = self.drive_sync.subir_archivo(ruta_excel)
                        
                        if not exito:
                            raise Exception(f"Error subiendo a Drive API: {mensaje}")
                    
                    # Paso 3: Completado
                    self.root.after(0, lambda: actualizar_estado("Guardado completado exitosamente ✓"))
                    self.root.after(0, lambda: progress.stop())
                    self.root.after(0, lambda: progress.config(mode='determinate', value=100))
                    
                    # Actualizar estado principal
                    self.root.after(0, lambda: self.status_var.set(f"Datos guardados manualmente: {len(self.datos_extraidos)} registros ✓"))
                    
                    # Cerrar ventana después de un momento
                    self.root.after(1500, lambda: self.finalizar_guardado(ventana_progreso, True))
                    
                except Exception as e:
                    self.root.after(0, lambda: progress.stop())
                    self.root.after(0, lambda: actualizar_estado(f"Error: {str(e)}"))
                    self.root.after(3000, lambda: self.finalizar_guardado(ventana_progreso, False, str(e)))
            
            # Botón de cancelar
            btn_cancelar = ttk.Button(main_frame, text="Cancelar", 
                                     command=lambda: self.finalizar_guardado(ventana_progreso, False, "Cancelado por el usuario"))
            btn_cancelar.pack(pady=(10, 0))
            
            # Ejecutar guardado en hilo separado
            threading.Thread(target=guardar_en_background, daemon=True).start()
        
        except Exception as e:
            messagebox.showerror("Error", f"Error iniciando guardado: {e}")
    
    def guardar_excel_directo(self):
        """Método de guardado directo como fallback"""
        try:
            ruta_excel = self.obtener_ruta_excel_año()
            df = pd.DataFrame(self.datos_extraidos)
            df = df.reindex(columns=EXCEL_CONFIG['columnas'])
            
            # Asegurar que ciertos campos se guarden como texto (sin decimales)
            campos_texto = ['DECRETO_ALCALDICIO', 'GRADO', 'RUT', 'N_De_Licencia', 
                           'DECRETO_ALCALDICIO_AUTORIZACION', 'DECRETO_ALCALDICIO_RECHAZO', 
                           'DECRETO_ALCALDICIO_REDUCCION', 'DECRETO_ALCALDICIO_DESCUENTO']
            
            # Campos de fecha que deben mantenerse como fechas puras (sin hora)
            campos_fecha = ['Desde', 'Hasta', 'FECHA_DE_DECRETO', 'FECHA_DE_DECRETO_AUTORIZACION', 'FECHA_DE_DECRETO_RECHAZO',
                           'FECHA_DE_DECRETO_REDUCCION', 'FECHA_DE_DECRETO_DESCUENTO']
            
            for campo in campos_texto:
                if campo in df.columns:
                    df[campo] = df[campo].astype(str)
                    # Eliminar '.0' de los números que se convirtieron a decimal
                    df[campo] = df[campo].str.replace(r'\.0$', '', regex=True)
            
            # Formatear campos de fecha para que solo muestren la fecha (sin hora ni decimales)
            for campo in campos_fecha:
                if campo in df.columns:
                    df[campo] = pd.to_datetime(df[campo], errors='coerce').dt.strftime('%d/%m/%Y')
                    df[campo] = df[campo].replace('NaT', '')
            
            # Crear el escritor de Excel
            with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
                
                # Formatear las columnas en Excel
                worksheet = writer.sheets[EXCEL_CONFIG['sheet_name']]
                
                # Formatear campos de texto
                for campo in campos_texto:
                    if campo in df.columns:
                        col_idx = df.columns.get_loc(campo) + 1
                        for row in range(2, len(df) + 2):
                            cell = worksheet.cell(row=row, column=col_idx)
                            cell.number_format = '@'  # Formato de texto
                
                # Formatear campos de fecha
                for campo in campos_fecha:
                    if campo in df.columns:
                        col_idx = df.columns.get_loc(campo) + 1
                        for row in range(2, len(df) + 2):
                            cell = worksheet.cell(row=row, column=col_idx)
                            cell.number_format = 'dd/mm/yyyy'  # Formato de fecha sin hora
            
            return True
        except Exception as e:
            print(f"Error en guardado directo: {e}")
            return False
    
    def calcular_fecha_faltante(self, datos_registro):
        """Calcula fecha faltante basándose en fecha existente y días usados"""
        try:
            fecha_desde = datos_registro.get('Desde', '')
            fecha_hasta = datos_registro.get('Hasta', '')
            dias_usados = datos_registro.get('Dias_Usados', '')
            
            # Limpiar días usados
            if dias_usados and str(dias_usados).strip():
                try:
                    dias_usados = int(str(dias_usados).strip())
                except:
                    dias_usados = 0
            else:
                dias_usados = 0
            
            # Si no hay días, no se puede calcular
            if dias_usados <= 0:
                return datos_registro
            
            from datetime import datetime, timedelta
            
            # Caso 1: Tengo DESDE pero falta HASTA
            if fecha_desde and str(fecha_desde).strip() and (not fecha_hasta or str(fecha_hasta).strip() == ''):
                try:
                    # Parsear fecha desde
                    fecha_desde_obj = datetime.strptime(str(fecha_desde).strip(), '%d/%m/%Y')
                    
                    # Calcular fecha hasta (días - 1 porque se incluye el día inicial)
                    fecha_hasta_obj = fecha_desde_obj + timedelta(days=dias_usados - 1)
                    
                    # Formatear y asignar
                    fecha_hasta_calculada = fecha_hasta_obj.strftime('%d/%m/%Y')
                    datos_registro['Hasta'] = fecha_hasta_calculada
                    
                    print(f"✅ Calculado HASTA: {fecha_desde} + {dias_usados} días = {fecha_hasta_calculada}")
                    
                except Exception as e:
                    print(f"❌ Error calculando HASTA: {e}")
            
            # Caso 2: Tengo HASTA pero falta DESDE
            elif fecha_hasta and str(fecha_hasta).strip() and (not fecha_desde or str(fecha_desde).strip() == ''):
                try:
                    # Parsear fecha hasta
                    fecha_hasta_obj = datetime.strptime(str(fecha_hasta).strip(), '%d/%m/%Y')
                    
                    # Calcular fecha desde (restando días - 1)
                    fecha_desde_obj = fecha_hasta_obj - timedelta(days=dias_usados - 1)
                    
                    # Formatear y asignar
                    fecha_desde_calculada = fecha_desde_obj.strftime('%d/%m/%Y')
                    datos_registro['Desde'] = fecha_desde_calculada
                    
                    print(f"✅ Calculado DESDE: {fecha_hasta} - {dias_usados} días = {fecha_desde_calculada}")
                    
                except Exception as e:
                    print(f"❌ Error calculando DESDE: {e}")
            
            # Caso 3: Faltan ambas fechas pero hay días - no se puede calcular
            elif (not fecha_desde or str(fecha_desde).strip() == '') and (not fecha_hasta or str(fecha_hasta).strip() == ''):
                print(f"⚠️ Faltan ambas fechas, no se puede calcular sin fecha de referencia")
            
            return datos_registro
            
        except Exception as e:
            print(f"❌ Error en calcular_fecha_faltante: {e}")
            return datos_registro

    def procesar_fechas_faltantes_post_sync(self):
        """Procesa fechas faltantes después de sincronización desde Drive"""
        print(f"\n🔍 PROCESANDO FECHAS FALTANTES POST-SINCRONIZACIÓN...")
        
        if not self.datos_extraidos:
            print("⚠️ No hay datos para procesar")
            return
        
        fechas_calculadas = 0
        
        for i, registro in enumerate(self.datos_extraidos):
            try:
                # Crear copia para comparar cambios
                registro_original = registro.copy()
                
                # Calcular fecha faltante si es posible
                registro_procesado = self.calcular_fecha_faltante(registro)
                
                # Verificar si se hicieron cambios
                if (registro_procesado.get('Desde') != registro_original.get('Desde') or 
                    registro_procesado.get('Hasta') != registro_original.get('Hasta')):
                    
                    fechas_calculadas += 1
                    
                    # Actualizar registro en la lista
                    self.datos_extraidos[i] = registro_procesado
                    
                    # Log del cambio
                    nombre = registro.get('NOMBRE_APELLIDOS', 'N/A')
                    print(f"   📅 Fila {i+1} ({nombre}): Fecha calculada automáticamente")
                    
            except Exception as e:
                print(f"❌ Error procesando fila {i+1}: {e}")
        
        if fechas_calculadas > 0:
            print(f"✅ {fechas_calculadas} fechas calculadas automáticamente")
            
            # Guardar cambios automáticamente
            try:
                self.guardar_datos_automatico()
                print("💾 Cambios guardados automáticamente")
            except Exception as e:
                print(f"❌ Error guardando cambios: {e}")
        else:
            print("ℹ️ No se requirieron cálculos de fechas")


    def sincronizar_manual_desde_drive(self):
        """SINCRONIZACIÓN MANUAL CON DEBUG MEJORADO"""
        if not self.drive_local.configurado:
            messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
            return
        
        try:
            print("🔄 INICIANDO SINCRONIZACIÓN MANUAL CON DEBUG")
            self.status_var.set("🔄 Sincronizando desde Drive...")
            self.root.update_idletasks()  # Forzar actualización inmediata
            
            # PASO 1: Obtener rutas con verificación
            ruta_excel_local = self.obtener_ruta_excel_año()
            ruta_excel_drive = self.obtener_ruta_drive_año()
            
            print(f"   📁 Ruta Local: {ruta_excel_local}")
            print(f"   📁 Ruta Drive: {ruta_excel_drive}")
            
            if not ruta_excel_drive or not os.path.exists(ruta_excel_drive):
                error_msg = f"No existe archivo en Drive: {ruta_excel_drive}"
                print(f"   ❌ {error_msg}")
                messagebox.showerror("Error", error_msg)
                return
            
            # PASO 2: Información de archivos ANTES
            tamaño_drive = os.path.getsize(ruta_excel_drive)
            tamaño_local_antes = os.path.getsize(ruta_excel_local) if os.path.exists(ruta_excel_local) else 0
            registros_antes = len(self.datos_extraidos) if self.datos_extraidos else 0
            
            print(f"   📊 ANTES - Drive: {tamaño_drive} bytes, Local: {tamaño_local_antes} bytes")
            print(f"   📊 ANTES - Registros en memoria: {registros_antes}")
            
            # PASO 3: Backup del archivo local
            if os.path.exists(ruta_excel_local):
                backup_path = ruta_excel_local + f".sync_backup_{datetime.now().strftime('%H%M%S')}"
                shutil.copy2(ruta_excel_local, backup_path)
                print(f"   💾 Backup creado: {backup_path}")
            
            # PASO 4: Copiar archivo desde Drive (FORZADO)
            print(f"   📋 Copiando archivo desde Drive...")
            os.makedirs(os.path.dirname(ruta_excel_local), exist_ok=True)
            shutil.copy2(ruta_excel_drive, ruta_excel_local)
            
            # PASO 5: Verificar copia exitosa
            if not os.path.exists(ruta_excel_local):
                error_msg = "Error crítico: Archivo no se copió desde Drive"
                print(f"   ❌ {error_msg}")
                messagebox.showerror("Error Crítico", error_msg)
                return
                
            tamaño_local_despues = os.path.getsize(ruta_excel_local)
            print(f"   ✅ Archivo copiado - Tamaño final: {tamaño_local_despues} bytes")
            
            if tamaño_local_despues != tamaño_drive:
                print(f"   ⚠️ ADVERTENCIA: Tamaños no coinciden (Drive: {tamaño_drive}, Local: {tamaño_local_despues})")
            
            # PASO 6: LIMPIAR memoria y FORZAR recarga
            print(f"   🧹 Limpiando datos en memoria...")
            self.datos_extraidos = []
            self.status_var.set("📖 Recargando datos desde archivo...")
            self.root.update_idletasks()
            
            # PASO 7: RECARGAR datos con verificación
            print(f"   📖 Recargando datos desde archivo copiado...")
            self.cargar_datos_año()
            registros_despues = len(self.datos_extraidos) if self.datos_extraidos else 0
            print(f"   📊 DESPUÉS - Registros cargados: {registros_despues}")
            
            # PASO 8: FORZAR actualización de interfaz
            print(f"   🖥️ Actualizando interfaz...")
            self.status_var.set("🖥️ Actualizando vista...")
            self.root.update_idletasks()
            
            # Limpiar tabla antes de actualizar
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Actualizar tabla
            self.actualizar_tabla()
            
            # Forzar redibujado de la tabla
            self.tree.update_idletasks()
            print(f"   ✅ Interfaz actualizada - Vista refrescada")
            
            # PASO 9: Calcular y mostrar cambios
            diferencia = registros_despues - registros_antes
            print(f"   📊 RESULTADO: {registros_antes} → {registros_despues} (cambio: {diferencia:+d})")
            
            # PASO 10: Mensaje de resultado SIEMPRE
            if registros_despues > 0:
                titulo = "✅ Sincronización Exitosa"
                mensaje = (f"Datos actualizados desde Google Drive\n\n"
                          f"📊 Registros mostrados: {registros_despues}\n"
                          f"📁 Archivo sincronizado: {tamaño_local_despues} bytes\n"
                          f"🔄 Cambio: {diferencia:+d} registros")
                
                if diferencia != 0:
                    if diferencia > 0:
                        mensaje += f"\n\n✅ Se agregaron {diferencia} registros nuevos"
                    else:
                        mensaje += f"\n\n📊 Se actualizaron los datos ({abs(diferencia)} cambios)"
                else:
                    mensaje += f"\n\n📊 Datos confirmados sin cambios"
                    
            else:
                titulo = "⚠️ Archivo Vacío"
                mensaje = f"El archivo de Drive está vacío o no contiene datos válidos"
            
            messagebox.showinfo(titulo, mensaje)
            
            # PASO 11: Actualizar status final
            status_final = f"✅ Sincronizado: {registros_despues} registros desde Drive"
            self.status_var.set(status_final)
            
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set("✅ Drive: Sincronizado manualmente")
            
            print(f"✅ SINCRONIZACIÓN MANUAL COMPLETADA CON ÉXITO")
            print(f"   📊 RESUMEN FINAL: {registros_despues} registros mostrados en tabla")
            
        except Exception as e:
            error_msg = f"Error durante sincronización: {str(e)}"
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
            
            self.status_var.set(f"❌ Error: {str(e)}")
            messagebox.showerror("Error de Sincronización", error_msg)
    def ejecutar_sincronizacion_drive(self):
        """Ejecuta la sincronización con Google Drive usando DriveSimple"""
        self.status_var.set("🔄 Sincronizando con Google Drive...")
        
        try:
            # Guardar cantidad de datos antes de sincronizar
            datos_anteriores = len(self.datos_extraidos)
            
            # Usar DriveSimple para sincronizar
            ruta_excel = self.obtener_ruta_excel_año()
            exito, mensaje = self.drive_local.refrescar_archivo(self.año_actual, ruta_excel)
            
            if exito:
                # Recargar datos SIEMPRE después de sincronizar
                self.status_var.set("🔄 Recargando datos desde archivo actualizado...")
                self.root.update()
                
                self.cargar_datos_año()
                
                # ⭐ NUEVO: Procesar fechas faltantes después de la sincronización
                self.procesar_fechas_faltantes_post_sync()
                
                self.actualizar_tabla()
                datos_nuevos = len(self.datos_extraidos)
                diferencia = datos_nuevos - datos_anteriores
                
                messagebox.showinfo("Sincronización completa", 
                                   f"✅ Sincronización exitosa!\n"
                                   f"• Cambios detectados: {diferencia} \n"
                                   f"• Total registros: {datos_nuevos}")
                
                # Actualizar estado de Drive
                self.drive_status_var.set(self.drive_simple.obtener_estado())
                self.actualizar_color_estado_drive()
                
            else:
                messagebox.showerror("Error en sincronización", mensaje)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error durante la sincronización: {e}")
            print(f"Error en ejecutar_sincronizacion_drive: {e}")
        
        self.status_var.set("Listo para procesar documentos")
        self.root.after(1000, self.actualizar_tabla)

    def actualizar_tabla(self):
        """Actualiza la tabla con los datos extraídos"""
        # Limpiar tabla actual
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, datos in enumerate(self.datos_extraidos):
            valores = []
            for col in EXCEL_CONFIG['columnas']:
                valor = datos.get(col, '')
                # Convertir valores None a string vacío
                if valor is None or valor == 'nan':
                    valor = ''
                valores.append(str(valor))
            
            # Insertar fila en la tabla
            self.tree.insert('', tk.END, values=valores)
        
        self.status_var.set(f"Vista actualizada: {len(self.datos_extraidos)} registros")

    def guardar_datos_automatico(self):
        """Guarda automáticamente los datos en Excel y Drive - VERSIÓN CORREGIDA SIN ARCHIVO_FUENTE"""
        try:
            print(f"💾 GUARDADO AUTOMÁTICO - Año {self.año_actual}")
            print(f"   📊 Registros a guardar: {len(self.datos_extraidos) if self.datos_extraidos else 0}")
            
            # Crear DataFrame (puede estar vacío)
            if self.datos_extraidos:
                # FILTRAR datos para excluir campos internos
                datos_filtrados = []
                for registro in self.datos_extraidos:
                    # Crear registro limpio solo con columnas del Excel
                    registro_limpio = {}
                    for col in EXCEL_CONFIG['columnas']:
                        registro_limpio[col] = registro.get(col, '')
                    datos_filtrados.append(registro_limpio)
                
                df = pd.DataFrame(datos_filtrados)
                print(f"   ✅ DataFrame creado con {len(df)} filas (sin campos internos)")
            else:
                # Crear DataFrame vacío con las columnas correctas
                df = pd.DataFrame(columns=EXCEL_CONFIG['columnas'])
                print(f"   📋 DataFrame vacío creado con columnas: {len(df.columns)}")
            
            # Guardar Excel local
            ruta_excel = self.obtener_ruta_excel_año()
            print(f"   📁 Guardando en: {ruta_excel}")
            
            # Asegurar que el directorio existe
            os.makedirs(os.path.dirname(ruta_excel), exist_ok=True)
            
            with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
            
            print(f"   ✅ Excel local guardado exitosamente (sin columna archivo_fuente)")
            
            # SINCRONIZACIÓN DIRECTA A DRIVE (SIN VERIFICACIONES COMPLEJAS)
            if hasattr(self, 'drive_local') and self.drive_local.configurado:
                print(f"   🔄 SUBIENDO A DRIVE DIRECTAMENTE...")
                try:
                    # Usar parámetros en orden correcto: (archivo_local, año_opcional)
                    exito, mensaje = self.drive_local.guardar_a_drive(ruta_excel, self.año_actual)
                    
                    if exito:
                        print(f"   ✅ DRIVE ACTUALIZADO EXITOSAMENTE: {mensaje}")
                        
                        # Actualizar estado en UI
                        if hasattr(self, 'drive_status_var'):
                            self.drive_status_var.set("✅ Drive: Guardado exitosamente")
                            if hasattr(self, 'actualizar_color_estado_drive'):
                                self.actualizar_color_estado_drive()
                    else:
                        print(f"   ❌ ERROR SUBIENDO A DRIVE: {mensaje}")
                        if hasattr(self, 'drive_status_var'):
                            self.drive_status_var.set("❌ Drive: Error al guardar")
                        # No fallar completamente si Drive falla
                        
                except Exception as e:
                    print(f"   ❌ EXCEPCIÓN SINCRONIZANDO DRIVE: {e}")
                    if hasattr(self, 'drive_status_var'):
                        self.drive_status_var.set("❌ Drive: Error de conexión")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"   ⚠️ Drive no configurado - solo guardado local")
                if hasattr(self, 'drive_status_var'):
                    self.drive_status_var.set("⚠️ Drive: No configurado")
            
            return True
            
        except Exception as e:
            print(f"❌ Error en guardado automático: {e}")
            import traceback
            traceback.print_exc()
            return False

    def on_archivo_actualizado_drive(self, nombre_archivo):
        """Callback cuando un archivo se actualiza desde Drive"""
        try:
            # Si es el archivo del año actual, recargar datos
            archivo_actual = f"Licencias_Medicas_{self.año_actual}.xlsx"
            
            if nombre_archivo == archivo_actual:
                self.root.after(0, self.recargar_datos_desde_excel)
                self.root.after(0, lambda: self.status_var.set(f"Datos actualizados desde Drive: {nombre_archivo}"))
        except Exception as e:
            print(f"Error procesando actualización de Drive: {e}")

    def recargar_datos_desde_excel(self):
        """Recarga los datos desde el archivo Excel"""
        self.cargar_datos_año()
        self.actualizar_tabla()

    def iniciar_sincronizacion_automatica(self):
        """SINCRONIZACIÓN AUTOMÁTICA DESACTIVADA - Solo monitoreo de estado"""
        if not self.drive_local.configurado:
            print("⚠️ Drive no configurado - monitoreo deshabilitado")
            return
        
        print("� Monitoreo de estado activo (sin sincronización automática)")
        
        # Solo actualizar estado cada 30 segundos (menos intrusivo)
        if hasattr(self, 'sync_timer_id') and self.sync_timer_id:
            self.root.after_cancel(self.sync_timer_id)
        
        # Solo monitorear estado
        self.monitorear_estado_drive()
        
        # Programar siguiente monitoreo (30 segundos en lugar de 10)
        self.sync_timer_id = self.root.after(30000, self.iniciar_sincronizacion_automatica)
    
    def monitorear_estado_drive(self):
        """Solo monitorea el estado de Drive sin sincronizar automáticamente"""
        try:
            if hasattr(self, 'drive_status_var'):
                if self.drive_local.configurado:
                    ruta_drive = self.obtener_ruta_drive_año()
                    if ruta_drive and os.path.exists(ruta_drive):
                        self.drive_status_var.set("✅ Drive: Listo para sincronizar")
                    else:
                        self.drive_status_var.set("⚠️ Drive: Archivo no encontrado")
                else:
                    self.drive_status_var.set("❌ Drive: No configurado")
                    
        except Exception as e:
            print(f"❌ Error en monitoreo: {e}")
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set("❌ Drive: Error")
    
    def sincronizar_automatico_mejorado(self):
        """Sincronización automática DESACTIVADA - Solo monitoreo de estado"""
        try:
            # Solo monitorear estado sin sincronizar automáticamente
            print(f"🔍 MONITOREO DE ESTADO DRIVE (sin sincronización automática)")
            
            if hasattr(self, 'drive_status_var'):
                if self.drive_local.configurado:
                    self.drive_status_var.set("✅ Drive: Listo (sin auto-sync)")
                else:
                    self.drive_status_var.set("⚠️ Drive: No configurado")
                    
        except Exception as e:
            print(f"❌ ERROR en monitoreo: {e}")
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set(f"❌ Drive: Error")
    
    def _detectar_cambios_contenido_detallado(self, datos_antes, datos_despues):
        """Detecta cambios específicos en contenido con detalles"""
        cambios = {
            'total': 0,
            'detalles': []
        }
        
        try:
            # Si no hay datos anteriores, todo es nuevo
            if not datos_antes and datos_despues:
                cambios['total'] = len(datos_despues)
                cambios['detalles'].append(f"Se agregaron {len(datos_despues)} registros nuevos")
                return cambios
            
            # Si no hay datos después, todo se eliminó
            if datos_antes and not datos_despues:
                cambios['total'] = len(datos_antes)
                cambios['detalles'].append(f"Se eliminaron {len(datos_antes)} registros")
                return cambios
            
            # Comparar registro por registro
            for i, (antes, despues) in enumerate(zip(datos_antes, datos_despues)):
                campos_cambiados = []
                
                # Campos importantes para verificar cambios
                campos_importantes = [
                    'RUT', 'NOMBRE_APELLIDOS', 'Desde', 'Hasta', 'Dias_Usados',
                    'DECRETO_ALCALDICIO', 'FECHA_DE_DECRETO',
                    'DECRETO_ALCALDICIO_AUTORIZACION', 'FECHA_DE_DECRETO_AUTORIZACION',
                    'DECRETO_ALCALDICIO_RECHAZO', 'FECHA_DE_DECRETO_RECHAZO',
                    'DECRETO_ALCALDICIO_REDUCCION', 'FECHA_DE_DECRETO_REDUCCION',
                    'DECRETO_ALCALDICIO_DESCUENTO', 'FECHA_DE_DECRETO_DESCUENTO'
                ]
                
                for campo in campos_importantes:
                    valor_antes = str(antes.get(campo, '')).strip()
                    valor_despues = str(despues.get(campo, '')).strip()
                    
                    if valor_antes != valor_despues:
                        campos_cambiados.append(f"{campo}: '{valor_antes}' → '{valor_despues}'")
                
                if campos_cambiados:
                    cambios['total'] += len(campos_cambiados)
                    nombre = despues.get('NOMBRE_APELLIDOS', f'Registro {i+1}')
                    cambios['detalles'].append(f"{nombre}: {len(campos_cambiados)} campos modificados")
            
            return cambios
            
        except Exception as e:
            print(f"❌ Error detectando cambios: {e}")
            return {'total': 0, 'detalles': []}
            
            if hay_cambios:
                print(f"🔄 CAMBIOS DETECTADOS: {razon}")
                
                ruta_excel = self.obtener_ruta_excel_año()
                registros_anteriores = len(self.datos_extraidos)
                
                # PASO 2: Descargar desde Drive
                exito_descarga, mensaje_descarga = self.drive_local.refrescar_archivo(self.año_actual, ruta_excel)
                
                if exito_descarga:
                    print(f"✅ Descarga exitosa: {mensaje_descarga}")
                    
                    # PASO 3: Recargar datos
                    self.cargar_datos_año()
                    self.actualizar_tabla()
                    
                    # PASO 4: Mostrar cambios
                    registros_nuevos = len(self.datos_extraidos)
                    diferencia = registros_nuevos - registros_anteriores
                    
                    print(f"� RESULTADO SINCRONIZACIÓN:")
                    print(f"   • Registros anteriores: {registros_anteriores}")
                    print(f"   • Registros actuales: {registros_nuevos}")
                    print(f"   • Diferencia: {diferencia:+d}")
                    
                    if diferencia != 0:
                        if diferencia > 0:
                            mensaje = f"✅ +{diferencia} registros desde Drive"
                        else:
                            mensaje = f"🔄 {abs(diferencia)} registros actualizados"
                    else:
                        mensaje = f"🔄 Datos actualizados desde Drive"
                    
                    self.status_var.set(mensaje)
                    
                    # Actualizar timestamp para siguiente comparación
                    ruta_drive = self.obtener_ruta_drive_año()
                    if ruta_drive and os.path.exists(ruta_drive):
                        self._ultimo_timestamp_drive = os.path.getmtime(ruta_drive)
                    
                    # Actualizar estado de Drive
                    if hasattr(self, 'drive_status_var'):
                        self.drive_status_var.set("✅ Drive: Cambios sincronizados")
                        self.actualizar_color_estado_drive()
                        
                    print(f"✅ Sincronización automática completada exitosamente")
                else:
                    print(f"⚠️ Error en descarga: {mensaje_descarga}")
                    if hasattr(self, 'drive_status_var'):
                        self.drive_status_var.set("⚠️ Drive: Error sincronización")
            else:
                print(f"ℹ️ Sin cambios detectados: {razon}")
                if hasattr(self, 'drive_status_var'):
                    self.drive_status_var.set("✅ Drive: Activo y sincronizado")
                    
        except Exception as e:
            print(f"❌ ERROR en sincronización automática: {e}")
            traceback.print_exc()
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set(f"❌ Drive: Error sincronización")
            import traceback
            traceback.print_exc()
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set(f"❌ Drive: Error sincronización")
    
    def forzar_sincronizacion_completa(self):
        """SINCRONIZACIÓN COMPLETA DEFINITIVA - REALMENTE FUNCIONA"""
        if not self.drive_local.configurado:
            messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
            return
        
        try:
            print("🔄 SINCRONIZACIÓN COMPLETA DEFINITIVA")
            self.status_var.set("🔄 Sincronización completa...")
            self.root.update()
            
            # PASO 1: Guardar datos actuales a Drive PRIMERO
            print("   📤 PASO 1: Guardando datos actuales a Drive...")
            exito_guardado = self.guardar_datos_automatico()
            
            if not exito_guardado:
                print("   ⚠️ Error guardando a Drive, continuando con descarga...")
            else:
                print("   ✅ Datos guardados a Drive exitosamente")
            
            # PASO 2: Descargar desde Drive para sincronizar
            print("   📥 PASO 2: Descargando desde Drive...")
            ruta_excel_local = self.obtener_ruta_excel_año()
            ruta_excel_drive = self.obtener_ruta_drive_año()
            
            if not ruta_excel_drive or not os.path.exists(ruta_excel_drive):
                messagebox.showerror("Error", f"No existe archivo en Drive: {ruta_excel_drive}")
                return
            
            # Crear backup
            if os.path.exists(ruta_excel_local):
                backup_path = ruta_excel_local + f".backup_completa_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(ruta_excel_local, backup_path)
                print(f"   💾 Backup creado: {backup_path}")
            
            # Copiar desde Drive
            registros_antes = len(self.datos_extraidos) if self.datos_extraidos else 0
            
            shutil.copy2(ruta_excel_drive, ruta_excel_local)
            print(f"   ✅ Archivo actualizado desde Drive")
            
            # PASO 3: Recargar datos
            print("   📖 PASO 3: Recargando datos...")
            self.datos_extraidos = []
            self.cargar_datos_año()
            self.actualizar_tabla()
            
            registros_despues = len(self.datos_extraidos)
            diferencia = registros_despues - registros_antes
            
            # PASO 4: Resultado
            print(f"   📊 Registros antes: {registros_antes}")
            print(f"   📊 Registros después: {registros_despues}")
            print(f"   🔄 Diferencia: {diferencia:+d}")
            
            messagebox.showinfo("Sincronización Completa", 
                               f"✅ Sincronización bidireccional completada\n\n"
                               f"📤 Datos enviados a Drive: {'✅' if exito_guardado else '⚠️'}\n"
                               f"📥 Datos recibidos de Drive: ✅\n\n"
                               f"📊 Registros finales: {registros_despues}\n"
                               f"🔄 Cambio neto: {diferencia:+d} registros")
            
            self.status_var.set(f"✅ Sincronización completa: {registros_despues} registros")
            
            print(f"✅ SINCRONIZACIÓN COMPLETA EXITOSA")
            
        except Exception as e:
            print(f"❌ Error en sincronización completa: {e}")
            import traceback
            traceback.print_exc()
            self.status_var.set(f"❌ Error: {e}")
            messagebox.showerror("Error", f"Error durante la sincronización: {e}")

    def limpiar_datos(self):
        """Limpia todos los datos del año actual TANTO EN MEMORIA COMO EN DRIVE"""
        registros_actuales = len(self.datos_extraidos)
        
        if messagebox.askyesno("Confirmar Limpieza Completa", 
                              f"¿Estás seguro de que quieres limpiar COMPLETAMENTE todos los datos del año {self.año_actual}?\n\n"
                              f"📊 Se borrarán {registros_actuales} registros\n"
                              f"💾 Se actualizará el Excel local\n"
                              f"☁️ Se sincronizará el Excel vacío a Google Drive\n\n"
                              f"⚠️ Esta acción es IRREVERSIBLE"):
            
            print(f"🧹 INICIANDO LIMPIEZA COMPLETA DEL AÑO {self.año_actual}")
            print(f"   📊 Registros a eliminar: {registros_actuales}")
            
            # 1. Limpiar datos de memoria
            self.datos_extraidos = []
            self.actualizar_tabla()
            print(f"   ✅ Datos eliminados de memoria")
            
            # 2. Guardar Excel vacío localmente
            self.guardar_datos_automatico()
            print(f"   ✅ Excel local guardado vacío")
            
            # 3. Forzar sincronización a Drive si está configurado
            if self.drive_local.configurado:
                try:
                    ruta_excel = self.obtener_ruta_excel_año()
                    print(f"   🔄 Sincronizando Excel vacío a Drive...")
                    
                    # Usar guardar_a_drive para forzar subida del archivo vacío
                    exito, mensaje = self.drive_local.guardar_a_drive(ruta_excel, self.año_actual)
                    
                    if exito:
                        print(f"   ✅ Excel vacío sincronizado a Drive")
                        self.status_var.set(f"🧹 Datos del año {self.año_actual} eliminados completamente - Excel y Drive actualizados (0 registros)")
                        
                        messagebox.showinfo("Limpieza Completada", 
                                           f"✅ Limpieza completada exitosamente\n\n"
                                           f"📊 {registros_actuales} registros eliminados\n"
                                           f"💾 Excel local actualizado\n"
                                           f"☁️ Google Drive sincronizado\n\n"
                                           f"📋 Estado actual: 0 registros")
                    else:
                        print(f"   ⚠️ Error sincronizando a Drive: {mensaje}")
                        self.status_var.set(f"🧹 Datos locales eliminados, pero error sincronizando a Drive: {mensaje}")
                        
                        messagebox.showwarning("Limpieza Parcial", 
                                              f"⚠️ Limpieza parcialmente completada\n\n"
                                              f"✅ {registros_actuales} registros eliminados localmente\n"
                                              f"❌ Error sincronizando a Drive: {mensaje}\n\n"
                                              f"💡 Usa 'Guardar Ahora' para intentar sincronizar nuevamente")
                        
                except Exception as e:
                    print(f"   ❌ Error durante sincronización: {e}")
                    self.status_var.set(f"🧹 Datos eliminados localmente, error en Drive: {e}")
                    
                    messagebox.showerror("Error en Sincronización", 
                                        f"❌ Error durante la sincronización a Drive\n\n"
                                        f"✅ Datos eliminados localmente\n"
                                        f"❌ Error: {e}\n\n"
                                        f"💡 Verifica tu conexión y usa 'Guardar Ahora'")
            else:
                # Sin Drive configurado
                self.status_var.set(f"🧹 Datos del año {self.año_actual} eliminados localmente (0 registros)")
                
                messagebox.showinfo("Limpieza Local Completada", 
                                   f"✅ Limpieza local completada\n\n"
                                   f"📊 {registros_actuales} registros eliminados\n"
                                   f"💾 Excel local actualizado\n\n"
                                   f"⚠️ Google Drive no configurado")
            
            print(f"🧹 LIMPIEZA COMPLETADA")
        else:
            print(f"🧹 Limpieza cancelada por el usuario")

    def iniciar_configuracion_drive(self):
        """Inicia el proceso de configuración de Google Drive"""
        messagebox.showinfo("Configurar Drive", 
                           "Para configurar Google Drive:\n\n"
                           "1. Asegúrate de tener Google Drive Desktop instalado\n"
                           "2. Los archivos se sincronizarán automáticamente\n"
                           "3. Puedes compartir la carpeta con otros usuarios")

    def abrir_carpeta_drive(self):
        """Abre la carpeta de Google Drive"""
        if self.drive_local.configurado and hasattr(self.drive_local, 'carpeta_sync'):
            try:
                os.startfile(self.drive_local.carpeta_sync)
            except:
                messagebox.showerror("Error", "No se pudo abrir la carpeta de Drive")
        else:
            messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")

    def mostrar_instrucciones_compartir(self):
        """Muestra instrucciones para compartir con colaboradores"""
        messagebox.showinfo("Compartir con Colaboradores", 
                           "Para compartir con otros usuarios:\n\n"
                           "1. Abre Google Drive en tu navegador\n"
                           "2. Busca la carpeta 'SistemaScanLic_Excel'\n"
                           "3. Clic derecho → Compartir\n"
                           "4. Agrega los emails de los colaboradores\n"
                           "5. Dale permisos de 'Editor'")

    def mostrar_estadisticas_sincronizacion(self):
        """Muestra estadísticas de sincronización"""
        if not self.drive_local.configurado:
            messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
            return
        
        # Crear ventana de estadísticas
        ventana = tk.Toplevel(self.root)
        ventana.title("Estadísticas de Sincronización")
        ventana.geometry("500x400")
        ventana.transient(self.root)
        
        # Contenido básico
        ttk.Label(ventana, text="📊 Estadísticas de Sincronización", 
                 font=("Arial", 14, "bold")).pack(pady=20)
        
        info = f"""Estado: {'✅ Activo' if self.drive_local.configurado else '❌ Inactivo'}
Registros actuales: {len(self.datos_extraidos)}
Año de trabajo: {self.año_actual}
Carpeta Drive: {getattr(self.drive_local, 'carpeta_sync', 'No configurada')}

💡 Los archivos se sincronizan automáticamente
   cuando se realizan cambios."""
        
        ttk.Label(ventana, text=info, justify=tk.LEFT).pack(pady=20, padx=20)
        
        ttk.Button(ventana, text="Cerrar", command=ventana.destroy).pack(pady=20)

    def procesar_fechas_faltantes_post_sync(self):
        """Procesa fechas faltantes después de sincronización (placeholder)"""
        # Método placeholder para compatibilidad
        pass

    def extraer_datos_decreto(self, texto):
        """Extrae datos específicos del texto del decreto"""
        # Crear diccionario con columnas correctas
        datos = {}
        for col in EXCEL_CONFIG['columnas']:
            datos[col] = ''
        
        # SIEMPRE ASIGNAR TIPO DE ENFERMEDAD COMO "ENFERMEDAD COMÚN"
        datos['TIPO_DE_ENFERMEDAD'] = 'Enfermedad Común'
        
        # Buscar RUT
        rut_match = re.search(PATRONES['rut'], texto)
        if rut_match:
            datos['RUT'] = rut_match.group(1)
        
        # Buscar NOMBRE
        nombre_match = re.search(PATRONES['nombre'], texto, re.IGNORECASE)
        if nombre_match:
            datos['NOMBRE_APELLIDOS'] = nombre_match.group(1).strip().upper()
        
        # Buscar Decreto
        decreto_match = re.search(r'D\.A\s+N[°º]?\s*(\d+)', texto, re.IGNORECASE)
        if decreto_match:
            datos['DECRETO_ALCALDICIO'] = str(int(decreto_match.group(1)))
        else:
            # Buscar otros patrones de decreto
            decreto_patterns = [
                r'DECRETO\s+ALCALDICIO\s+N[°º]?\s*(\d+)',
                r'DECRETO\s+N[°º]?\s*(\d+)',
                r'Tramita\s+Licencia\s+Médica.*?N[°º]?\s*(\d+)'
            ]
            
            for pattern in decreto_patterns:
                match = re.search(pattern, texto, re.IGNORECASE)
                if match:
                    datos['DECRETO_ALCALDICIO'] = str(int(match.group(1)))
                    break
        
        # Buscar Fecha
        fechas = re.findall(PATRONES['fecha'], texto)
        if fechas:
            datos['FECHA_DE_DECRETO'] = fechas[0]
        
        # Buscar Escalafón
        escalafon_match = re.search(PATRONES['escalafon'], texto, re.IGNORECASE)
        if escalafon_match:
            datos['ESCALAFON'] = escalafon_match.group(1).strip().upper()
        
        # Buscar Grado
        grado_match = re.search(PATRONES['grado'], texto)
        if grado_match:
            datos['GRADO'] = grado_match.group(1)
        
        # Buscar Prestador
        prestador_match = re.search(PATRONES['prestador'], texto, re.IGNORECASE)
        if prestador_match:
            datos['PRESTADOR'] = prestador_match.group(1).strip().upper()
        
        # Buscar fechas desde/hasta
        desde_match = re.search(PATRONES['fecha_desde'], texto)
        if desde_match:
            datos['Desde'] = desde_match.group(1)
        
        hasta_match = re.search(PATRONES['fecha_hasta'], texto)
        if hasta_match:
            datos['Hasta'] = hasta_match.group(1)
        
        # Calcular días usados si tenemos ambas fechas
        if datos['Desde'] and datos['Hasta']:
            try:
                from datetime import datetime
                fecha_desde = datetime.strptime(datos['Desde'], '%d/%m/%Y')
                fecha_hasta = datetime.strptime(datos['Hasta'], '%d/%m/%Y')
                diferencia = fecha_hasta - fecha_desde
                datos['Dias_Usados'] = str(diferencia.days + 1)
            except:
                datos['Dias_Usados'] = ''
        
        # Buscar número de licencia
        licencia_match = re.search(PATRONES['numero_licencia'], texto)
        if licencia_match:
            datos['N_De_Licencia'] = licencia_match.group(1)
        
        return datos

# Función principal
def main():
    app = SistemaScanLic()
    app.root.mainloop()

if __name__ == "__main__":
    main()
