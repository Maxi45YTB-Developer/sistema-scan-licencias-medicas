#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ventana principal del Sistema de Escaneo de Licencias
"""
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import threading

# Imports de módulos internos  
from core.excel_manager import ExcelManager
from drive.drive_manager import DriveManager
from utils.config import UI_CONFIG, EXCEL_CONFIG, crear_directorios, obtener_ruta_excel

class MainWindow:
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(UI_CONFIG['title'])
        self.root.geometry(UI_CONFIG['window_size'])
        
        # Managers
        self.excel_manager = ExcelManager()
        self.drive_manager = DriveManager()
        
        # Variables de estado
        self.datos_extraidos = []
        self.año_actual = datetime.now().year
        self.sync_timer_id = None
        
        # Crear directorios necesarios
        crear_directorios()
        
        # Cargar datos del año actual
        self.cargar_datos_año()
        
        # Crear interfaz
        self.crear_interfaz()
        self.actualizar_tabla()
        self.iniciar_sincronizacion_automatica()
    
    def crear_interfaz(self):
        """Crea la interfaz gráfica principal"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Panel de control superior
        self.crear_panel_control(main_frame)
        
        # Panel de información y Drive
        self.crear_panel_info(main_frame)
        
        # Tabla de datos
        self.crear_tabla_datos(main_frame)
        
        # Panel de procesamiento
        self.crear_panel_procesamiento(main_frame)
        
        # Barra de estado
        self.crear_barra_estado(main_frame)
    
    def crear_panel_control(self, parent):
        """Crea el panel de control superior"""
        control_frame = ttk.LabelFrame(parent, text="Control Principal", padding="5")
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Selector de año
        ttk.Label(control_frame, text="Año:").grid(row=0, column=0, padx=(0, 5))
        
        self.año_var = tk.StringVar(value=str(self.año_actual))
        año_combo = ttk.Combobox(control_frame, textvariable=self.año_var, width=8)
        año_combo['values'] = [str(año) for año in range(2020, 2030)]
        año_combo.grid(row=0, column=1, padx=(0, 10))
        año_combo.bind('<<ComboboxSelected>>', self.cambiar_año)
        
        # Botones principales
        ttk.Button(control_frame, text="📄 Procesar Documentos", 
                  command=self.procesar_documentos).grid(row=0, column=2, padx=5)
        
        ttk.Button(control_frame, text="💾 Guardar Manual", 
                  command=self.guardar_manual).grid(row=0, column=3, padx=5)
        
        ttk.Button(control_frame, text="🔄 Actualizar Drive", 
                  command=self.sincronizar_drive).grid(row=0, column=4, padx=5)
    
    def crear_panel_info(self, parent):
        """Crea el panel de información y Drive"""
        info_frame = ttk.LabelFrame(parent, text="Información del Sistema", padding="5")
        info_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Estado de Drive
        self.drive_estado_var = tk.StringVar(value=self.drive_manager.obtener_estado())
        ttk.Label(info_frame, textvariable=self.drive_estado_var).grid(row=0, column=0, sticky=tk.W)
        
        # Botones de Drive
        ttk.Button(info_frame, text="📁 Abrir Carpeta Drive", 
                  command=self.abrir_carpeta_drive).grid(row=0, column=1, padx=(10, 5))
        
        # Información de registros
        self.info_registros_var = tk.StringVar(value=f"Registros cargados: {len(self.datos_extraidos)}")
        ttk.Label(info_frame, textvariable=self.info_registros_var).grid(row=0, column=2, padx=(10, 0), sticky=tk.E)
    
    def crear_tabla_datos(self, parent):
        """Crea la tabla de datos principal"""
        tabla_frame = ttk.LabelFrame(parent, text="Vista Previa de Datos", padding="5")
        tabla_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        tabla_frame.columnconfigure(0, weight=1)
        tabla_frame.rowconfigure(0, weight=1)
        
        # Crear Treeview con scrollbars
        tree_frame = ttk.Frame(tabla_frame)
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # Treeview
        columnas = EXCEL_CONFIG['columnas'][:8]  # Mostrar solo primeras 8 columnas
        self.tree = ttk.Treeview(tree_frame, columns=columnas, show='headings', height=12)
        
        # Configurar columnas
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, minwidth=80)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
    
    def crear_panel_procesamiento(self, parent):
        """Crea el panel de procesamiento de documentos"""
        proc_frame = ttk.LabelFrame(parent, text="Procesamiento de Documentos", padding="5")
        proc_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Información de procesamiento
        self.proc_info_var = tk.StringVar(value="Listo para procesar documentos")
        ttk.Label(proc_frame, textvariable=self.proc_info_var).grid(row=0, column=0, sticky=tk.W)
        
        # Botones de procesamiento adicionales
        ttk.Button(proc_frame, text="🖼 Procesar Imágenes", 
                  command=self.procesar_imagenes).grid(row=0, column=1, padx=(10, 5))
        
        ttk.Button(proc_frame, text="📝 Procesar Word", 
                  command=self.procesar_word).grid(row=0, column=2, padx=5)
    
    def crear_barra_estado(self, parent):
        """Crea la barra de estado inferior"""
        self.status_var = tk.StringVar(value=UI_CONFIG['status_default'])
        status_label = ttk.Label(parent, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E))
    
    def cargar_datos_año(self):
        """Carga los datos del año actual"""
        try:
            datos, mensaje = self.excel_manager.cargar_datos_excel(self.año_actual)
            self.datos_extraidos = datos
            self.status_var.set(mensaje)
            self.info_registros_var.set(f"Registros cargados: {len(self.datos_extraidos)}")
        except Exception as e:
            self.status_var.set(f"Error cargando datos: {e}")
    
    def cambiar_año(self, event=None):
        """Cambia el año de trabajo"""
        try:
            nuevo_año = int(self.año_var.get())
            if nuevo_año != self.año_actual:
                self.año_actual = nuevo_año
                self.cargar_datos_año()
                self.actualizar_tabla()
                self.status_var.set(f"Cambiado a año {self.año_actual}")
        except ValueError:
            messagebox.showerror("Error", "Año inválido")
    
    def actualizar_tabla(self):
        """Actualiza la tabla con los datos actuales"""
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Agregar datos
        columnas = EXCEL_CONFIG['columnas'][:8]  # Primeras 8 columnas
        for i, dato in enumerate(self.datos_extraidos):
            valores = [str(dato.get(col, '')) for col in columnas]
            self.tree.insert('', 'end', values=valores)
    
    def procesar_documentos(self):
        """Abre diálogo para seleccionar y procesar documentos"""
        archivos = filedialog.askopenfilenames(
            title="Seleccionar documentos",
            filetypes=[
                ("Todos los soportados", "*.docx;*.doc;*.pdf;*.png;*.jpg;*.jpeg"),
                ("Word", "*.docx;*.doc"),
                ("PDF", "*.pdf"),
                ("Imágenes", "*.png;*.jpg;*.jpeg")
            ]
        )
        
        if archivos:
            self.proc_info_var.set(f"Procesando {len(archivos)} archivos...")
            # TODO: Implementar procesamiento real en hilo separado
            threading.Thread(target=self._procesar_archivos, args=(archivos,), daemon=True).start()
    
    def _procesar_archivos(self, archivos):
        """Procesa archivos en hilo separado (placeholder)"""
        # TODO: Implementar lógica de procesamiento OCR y extracción
        self.root.after(2000, lambda: self.proc_info_var.set("Procesamiento completado (placeholder)"))
    
    def procesar_imagenes(self):
        """Procesa archivos de imagen"""
        # TODO: Implementar procesamiento de imágenes
        messagebox.showinfo("Info", "Función de procesamiento de imágenes (por implementar)")
    
    def procesar_word(self):
        """Procesa documentos Word"""
        # TODO: Implementar procesamiento de Word
        messagebox.showinfo("Info", "Función de procesamiento de Word (por implementar)")
    
    def guardar_manual(self):
        """Guarda manualmente los datos"""
        try:
            exito, mensaje = self.excel_manager.guardar_datos_excel(self.año_actual, self.datos_extraidos)
            
            if exito:
                # Sincronizar con Drive si está disponible
                if self.drive_manager.configurado:
                    from utils.config import obtener_ruta_excel
                    ruta_excel = obtener_ruta_excel(self.año_actual)
                    exito_drive, mensaje_drive = self.drive_manager.guardar_a_drive(str(ruta_excel))
                    
                    if exito_drive:
                        mensaje += f"\\n{mensaje_drive}"
                    else:
                        mensaje += f"\\nAdvertencia Drive: {mensaje_drive}"
                
                messagebox.showinfo("Éxito", mensaje)
                self.status_var.set("Datos guardados correctamente")
            else:
                messagebox.showerror("Error", mensaje)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando datos: {e}")
    
    def sincronizar_drive(self):
        """Sincroniza manualmente con Drive"""
        try:
            if not self.drive_manager.configurado:
                messagebox.showwarning("Drive", "Google Drive no está configurado")
                return
            
            from utils.config import obtener_ruta_excel
            ruta_excel = obtener_ruta_excel(self.año_actual)
            
            # Refrescar desde Drive
            exito, mensaje = self.drive_manager.refrescar_archivo(self.año_actual, str(ruta_excel))
            
            if exito:
                # Recargar datos
                datos_anteriores = len(self.datos_extraidos)
                self.cargar_datos_año()
                self.actualizar_tabla()
                datos_nuevos = len(self.datos_extraidos)
                diferencia = datos_nuevos - datos_anteriores
                
                if diferencia != 0:
                    simbolo = "📈" if diferencia > 0 else "📉"
                    messagebox.showinfo("Actualización OK", 
                                      f"✅ {mensaje}\\n\\n"
                                      f"{simbolo} Registros: {datos_anteriores} → {datos_nuevos}\\n"
                                      f"Cambio: {'+' if diferencia > 0 else ''}{diferencia} registros")
                else:
                    messagebox.showinfo("Actualización OK", f"✅ {mensaje}")
                
                self.status_var.set(f"Actualizado desde Drive - {datos_nuevos} registros")
            else:
                messagebox.showerror("Error Drive", mensaje)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error sincronizando: {e}")
    
    def abrir_carpeta_drive(self):
        """Abre la carpeta de Drive en el explorador"""
        if self.drive_manager.abrir_carpeta_drive():
            self.status_var.set("Carpeta Drive abierta")
        else:
            messagebox.showwarning("Drive", "No se pudo abrir la carpeta de Drive")
    
    def iniciar_sincronizacion_automatica(self):
        """Inicia la sincronización automática cada 5 segundos"""
        if self.drive_manager.configurado:
            self.verificar_cambios_drive()
            # Programar próxima verificación
            self.sync_timer_id = self.root.after(5000, self.iniciar_sincronizacion_automatica)
    
    def verificar_cambios_drive(self):
        """Verifica cambios en Drive y actualiza si es necesario"""
        try:
            if not self.drive_manager.configurado:
                return
            
            # Actualizar estado de Drive
            self.drive_estado_var.set(self.drive_manager.obtener_estado())
            
            # TODO: Implementar verificación real de cambios
            
        except Exception as e:
            print(f"Error verificando cambios Drive: {e}")
    
    def detener_sincronizacion_automatica(self):
        """Detiene la sincronización automática"""
        if self.sync_timer_id:
            self.root.after_cancel(self.sync_timer_id)
            self.sync_timer_id = None
    
    def cerrar_aplicacion(self):
        """Cierra la aplicación limpiamente"""
        self.detener_sincronizacion_automatica()
        self.root.destroy()
    
    def run(self):
        """Ejecuta la aplicación"""
        # Protocolo de cierre
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        
        # Iniciar loop principal
        self.root.mainloop()
