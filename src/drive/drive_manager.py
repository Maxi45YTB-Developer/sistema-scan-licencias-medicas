#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gestor simplificado de Google Drive
Basado en el código funcional del repositorio del usuario
"""
import os
import shutil
from pathlib import Path
from tkinter import messagebox

class DriveManager:
    """Gestor simple y funcional de Google Drive"""
    
    def __init__(self):
        self.carpeta_sync = None
        self.configurado = self._detectar_drive()
        
    def _detectar_drive(self):
        """Detecta si Google Drive está disponible"""
        drive_paths = [
            r"G:\Mi unidad",
            r"G:\My Drive", 
            os.path.expanduser("~/Google Drive"),
            f"C:\\Users\\{os.getenv('USERNAME')}\\Google Drive"
        ]
        
        for path in drive_paths:
            if os.path.exists(path):
                self.carpeta_sync = os.path.join(path, "SistemaScanLic_Excel")
                os.makedirs(self.carpeta_sync, exist_ok=True)
                return True
        return False
    
    def refrescar_archivo(self, año, archivo_local):
        """Refresca archivo desde Drive"""
        try:
            if not self.configurado:
                return False, "Drive no configurado"
                
            nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            if os.path.exists(archivo_drive):
                shutil.copy(archivo_drive, archivo_local)
                return True, "Archivo actualizado desde Drive"
            else:
                return False, f"Archivo no existe en Drive: {archivo_drive}"
                
        except Exception as e:
            return False, f"Error refrescando archivo: {e}"
    
    def guardar_a_drive(self, archivo_local):
        """Guarda archivo a Drive"""
        try:
            if not self.configurado:
                return False, "Drive no configurado"
                
            nombre_archivo = os.path.basename(archivo_local)
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(archivo_drive), exist_ok=True)
            
            shutil.copy(archivo_local, archivo_drive)
            return True, f"Guardado en Drive: {archivo_drive}"
            
        except Exception as e:
            return False, f"Error guardando en Drive: {e}"
    
    def obtener_estado(self):
        """Obtiene el estado actual de Drive"""
        if not self.configurado:
            return "❌ Drive no configurado"
        
        try:
            if os.path.exists(self.carpeta_sync):
                archivos = len([f for f in os.listdir(self.carpeta_sync) if f.endswith('.xlsx')])
                return f"✅ Drive activo - {archivos} archivos"
            else:
                return "⚠️ Carpeta Drive no accesible"
        except:
            return "⚠️ Drive configurado pero inaccesible"
    
    def abrir_carpeta_drive(self):
        """Abre la carpeta de Drive en el explorador"""
        if self.configurado and os.path.exists(self.carpeta_sync):
            os.startfile(self.carpeta_sync)
            return True
        return False
    
    def obtener_ruta_carpeta(self):
        """Obtiene la ruta de la carpeta de sincronización"""
        return self.carpeta_sync if self.configurado else None
