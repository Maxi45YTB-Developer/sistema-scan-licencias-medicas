#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FUNCIÓN DE SINCRONIZACIÓN SIMPLIFICADA
Reemplaza la función compleja con una versión simple que FUNCIONA
"""

import os
import shutil
from datetime import datetime
from tkinter import messagebox

def sincronizar_manual_desde_drive_SIMPLE(self):
    """VERSIÓN SIMPLE Y FUNCIONAL - Sincronización directa desde Drive"""
    if not self.drive_local.configurado:
        messagebox.showwarning("Drive no configurado", 
                             "Primero configura Google Drive usando 'Abrir Carpeta Drive'")
        return
    
    # Mostrar estado
    self.status_var.set("🔄 Sincronizando desde Drive...")
    self.root.update()
    
    try:
        # Obtener rutas
        ruta_local = self.obtener_ruta_excel_año()
        ruta_drive = self.drive_local.obtener_ruta_excel(self.año_actual)
        
        print(f"\n🔄 SINCRONIZACIÓN:")
        print(f"📂 Local: {ruta_local}")
        print(f"📂 Drive: {ruta_drive}")
        
        # Verificar que Drive existe
        if not ruta_drive or not os.path.exists(ruta_drive):
            messagebox.showerror("Archivo no encontrado", 
                               f"No se encontró el archivo en Google Drive:\n\n"
                               f"Archivo: Licencias_Medicas_{self.año_actual}.xlsx\n"
                               f"Carpeta: {self.drive_local.carpeta_sync}\n\n"
                               f"• Verifica que Google Drive Desktop esté sincronizando\n"
                               f"• Comprueba en drive.google.com que el archivo existe")
            self.status_var.set("❌ Archivo no encontrado en Drive")
            return
        
        # Guardar cantidad actual
        datos_antes = len(self.datos_extraidos)
        
        # PASO 1: Backup del local
        if os.path.exists(ruta_local):
            import shutil
            backup = ruta_local + f".backup_{int(datetime.now().timestamp())}"
            shutil.copy2(ruta_local, backup)
            print(f"💾 Backup: {os.path.basename(backup)}")
        
        # PASO 2: Copiar desde Drive
        import shutil
        import os
        os.makedirs(os.path.dirname(ruta_local), exist_ok=True)
        shutil.copy2(ruta_drive, ruta_local)
        print(f"✅ Copiado desde Drive")
        
        # PASO 3: Recargar datos
        print(f"📖 Recargando datos...")
        self.datos_extraidos = []  # Limpiar
        self.cargar_datos_año()    # Recargar
        self.actualizar_tabla()    # Actualizar vista
        
        datos_despues = len(self.datos_extraidos)
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # PASO 4: Mostrar resultado
        if datos_despues != datos_antes:
            messagebox.showinfo("✅ Sincronización Exitosa", 
                              f"✅ Datos actualizados desde Google Drive!\n\n"
                              f"📊 Registros: {datos_antes} → {datos_despues}\n"
                              f"⏰ {timestamp}")
            self.status_var.set(f"✅ Sincronizado: {datos_despues} registros")
            print(f"✅ Éxito: {datos_antes} → {datos_despues}")
        else:
            messagebox.showinfo("✅ Datos Recargados", 
                              f"✅ Sincronización completada\n\n"
                              f"📊 Registros: {datos_despues}\n"
                              f"⏰ {timestamp}\n\n"
                              f"Archivo recargado desde Google Drive")
            self.status_var.set(f"✅ Recargado desde Drive")
            print(f"✅ Recargado: {datos_despues} registros")
            
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error: {error_msg}")
        messagebox.showerror("Error", f"Error sincronizando:\n\n{error_msg}")
        self.status_var.set(f"❌ Error: {error_msg}")

# INSTRUCCIONES PARA REEMPLAZAR:
# Busca la función "def sincronizar_manual_desde_drive(self):" en main.py
# Reemplázala completamente con esta versión SIMPLE
# Esta versión es mucho más corta y directa, sin debug excesivo
