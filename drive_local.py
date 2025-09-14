#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuración para Google Drive Local
"""
import os

class DriveLocal:
    def __init__(self):
        self.drive_path = None
        self.carpeta_sync = None
        self.configurado = False
        self.detectar_drive()
    
    def detectar_drive(self):
        """Detecta la instalación de Google Drive Desktop"""
        posibles_rutas = [
            os.path.expanduser("~/Google Drive"),
            "G:\\Mi unidad",
            "G:\\My Drive",
            os.path.expanduser("~/GoogleDrive"),
            "C:\\Users\\{}\\Google Drive".format(os.getenv('USERNAME')),
        ]
        
        for ruta in posibles_rutas:
            if os.path.exists(ruta):
                self.drive_path = ruta
                self.carpeta_sync = os.path.join(ruta, "SistemaScanLic_Excel")
                self.configurado = True
                break
        
        # Crear carpeta si no existe
        if self.configurado and not os.path.exists(self.carpeta_sync):
            try:
                os.makedirs(self.carpeta_sync, exist_ok=True)
            except:
                self.configurado = False
    
    def obtener_ruta_excel(self, año):
        """Obtiene la ruta del archivo Excel en Drive local"""
        if not self.configurado:
            return None
        
        nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
        return os.path.join(self.carpeta_sync, nombre_archivo)
    
    def copiar_excel_a_drive(self, ruta_local, año):
        """Copia un archivo Excel local a Google Drive"""
        if not self.configurado:
            return False, "Google Drive Desktop no configurado"
        
        try:
            ruta_drive = self.obtener_ruta_excel(año)
            if not ruta_drive:
                return False, "Error obteniendo ruta de Drive"
            
            # Verificar si los archivos son el mismo (misma ruta)
            import os
            if os.path.abspath(ruta_local) == os.path.abspath(ruta_drive):
                return True, f"Archivo ya está en Google Drive: {ruta_drive}"
            
            # Copiar solo si son archivos diferentes
            import shutil
            shutil.copy2(ruta_local, ruta_drive)
            return True, f"Archivo copiado a Google Drive: {ruta_drive}"
        except Exception as e:
            return False, f"Error copiando archivo: {e}"
    
    def sincronizar_desde_drive(self, ruta_local, año):
        """Sincroniza desde Google Drive a local si el archivo de Drive es más reciente"""
        if not self.configurado:
            return False, "Google Drive Desktop no configurado"
        
        try:
            ruta_drive = self.obtener_ruta_excel(año)
            if not ruta_drive or not os.path.exists(ruta_drive):
                return False, "Archivo no existe en Google Drive"
            
            # Comparar fechas de modificación y tamaños
            from datetime import datetime
            import shutil
            
            debe_actualizar = False
            razon = ""
            
            if os.path.exists(ruta_local):
                tiempo_local = os.path.getmtime(ruta_local)
                tiempo_drive = os.path.getmtime(ruta_drive)
                tamaño_local = os.path.getsize(ruta_local)
                tamaño_drive = os.path.getsize(ruta_drive)
                
                # Actualizar si Drive es más reciente O si el tamaño es diferente
                if tiempo_drive > tiempo_local:
                    debe_actualizar = True
                    razon = f"Drive más reciente (Local: {datetime.fromtimestamp(tiempo_local)}, Drive: {datetime.fromtimestamp(tiempo_drive)})"
                elif tamaño_drive != tamaño_local:
                    debe_actualizar = True
                    razon = f"Tamaño diferente (Local: {tamaño_local}b, Drive: {tamaño_drive}b)"
                else:
                    return True, "Archivo local está actualizado"
            else:
                # No existe local, copiar desde Drive
                debe_actualizar = True
                razon = "Archivo local no existe"
            
            if debe_actualizar:
                # Hacer backup del archivo local si existe
                if os.path.exists(ruta_local):
                    backup_path = ruta_local + f".backup_{int(datetime.now().timestamp())}"
                    shutil.copy2(ruta_local, backup_path)
                    print(f"📂 Backup creado: {backup_path}")
                
                # Copiar desde Drive
                shutil.copy2(ruta_drive, ruta_local)
                print(f"🔄 Archivo actualizado desde Drive: {razon}")
                return True, f"Archivo actualizado desde Google Drive - {razon}"
            
            return True, "Archivo local está actualizado"
                
        except Exception as e:
            return False, f"Error sincronizando: {e}"
    
    def obtener_estado(self):
        """Obtiene el estado de la configuración"""
        return {
            'configurado': self.configurado,
            'drive_path': self.drive_path,
            'carpeta_sync': self.carpeta_sync,
            'archivos_sincronizados': self.contar_archivos_sincronizados()
        }
    
    def contar_archivos_sincronizados(self):
        """Cuenta los archivos Excel en la carpeta de Drive"""
        if not self.configurado or not os.path.exists(self.carpeta_sync):
            return 0
        
        try:
            archivos = [f for f in os.listdir(self.carpeta_sync) if f.endswith('.xlsx')]
            return len(archivos)
        except:
            return 0
    
    def obtener_link_carpeta(self):
        """Obtiene instrucciones para compartir la carpeta"""
        if not self.configurado:
            return None
        
        return {
            'ruta_local': self.carpeta_sync,
            'instrucciones': [
                "1. Ve a drive.google.com",
                "2. Busca la carpeta 'SistemaScanLic_Excel'",
                "3. Haz clic derecho → Compartir",
                "4. Configura permisos y copia el link",
                "5. Envía el link a otros usuarios"
            ]
        }
    
    def migrar_archivos_locales(self, carpeta_local):
        """Migra archivos Excel existentes a Google Drive"""
        if not self.configurado:
            return False, "Google Drive Desktop no configurado"
        
        try:
            migrados = 0
            for archivo in os.listdir(carpeta_local):
                if archivo.endswith('.xlsx'):
                    ruta_origen = os.path.join(carpeta_local, archivo)
                    ruta_destino = os.path.join(self.carpeta_sync, archivo)
                    
                    import shutil
                    shutil.copy2(ruta_origen, ruta_destino)
                    migrados += 1
            
            return True, f"{migrados} archivos migrados a Google Drive"
        except Exception as e:
            return False, f"Error migrando archivos: {e}"
