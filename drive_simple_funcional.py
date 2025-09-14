"""
GOOGLE DRIVE SIMPLE - VERSIÓN CORREGIDA CON MEJOR MANEJO DE ERRORES
"""
import os
import shutil
from tkinter import messagebox

class DriveSimple:
    """Clase de Google Drive con manejo robusto de errores"""
    
    def __init__(self):
        self.configurado = False
        self.carpeta_sync = None
        self.error_ultimo = None
        self._detectar_drive_con_mejor_manejo()
        
    def _detectar_drive_con_mejor_manejo(self):
        """Detecta Google Drive con mejor manejo de errores"""
        drive_paths = [
            r"G:\Mi unidad",
            r"G:\My Drive",
            os.path.expanduser("~/Google Drive"),
            f"C:\\Users\\{os.getenv('USERNAME')}\\Google Drive",
            # Rutas adicionales comunes
            r"C:\Users\Public\Google Drive",
            os.path.expanduser("~/OneDrive"),  # Fallback a OneDrive
        ]
        
        print("🔍 DETECTANDO GOOGLE DRIVE CON MEJOR MANEJO...")
        
        for path in drive_paths:
            try:
                if os.path.exists(path) and os.access(path, os.W_OK):
                    carpeta_sistema = os.path.join(path, "SistemaScanLic_Excel")
                    
                    # Intentar crear carpeta
                    try:
                        os.makedirs(carpeta_sistema, exist_ok=True)
                        
                        # Probar escritura
                        test_file = os.path.join(carpeta_sistema, "test_acceso.txt")
                        with open(test_file, 'w') as f:
                            f.write("test")
                        os.remove(test_file)
                        
                        self.carpeta_sync = carpeta_sistema
                        self.configurado = True
                        print(f"✅ Drive configurado en: {path}")
                        return True
                        
                    except Exception as e:
                        print(f"⚠️ No se puede escribir en {path}: {e}")
                        continue
                        
            except Exception as e:
                print(f"⚠️ Error accediendo a {path}: {e}")
                continue
        
        # Si no se encuentra Drive, usar carpeta local como fallback
        print("⚠️ Google Drive no encontrado, usando carpeta local...")
        carpeta_local = os.path.join(os.getcwd(), "Excel_Backup")
        try:
            os.makedirs(carpeta_local, exist_ok=True)
            self.carpeta_sync = carpeta_local
            self.configurado = True
            print(f"✅ Usando carpeta local: {carpeta_local}")
            return True
        except Exception as e:
            print(f"❌ Error fatal configurando carpeta: {e}")
            self.error_ultimo = str(e)
            return False
    
    def refrescar_archivo(self, año_actual, archivo_local):
        """Refresca archivo con mejor manejo de errores - CORREGIDO"""
        try:
            if not self.configurado:
                return False, "Drive no configurado correctamente"
            
            nombre_archivo = f"Licencias_Medicas_{año_actual}.xlsx"
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            # CORRECCIÓN: Si las rutas son iguales, no hay nada que refrescar
            if os.path.abspath(archivo_drive) == os.path.abspath(archivo_local):
                print(f"ℹ️ Archivo ya está en Drive, no necesita refrescarse")
                return True, "Archivo ya sincronizado en Drive"
            
            print(f"🔄 Refrescando: {archivo_drive} → {archivo_local}")
            
            # Asegurar carpeta local
            os.makedirs(os.path.dirname(archivo_local), exist_ok=True)
            
            if os.path.exists(archivo_drive):
                # Solo copiar si son archivos diferentes
                try:
                    shutil.copy2(archivo_drive, archivo_local)
                    return True, f"Archivo actualizado desde Drive"
                except shutil.SameFileError:
                    print(f"ℹ️ Archivos son el mismo, no se requiere copia")
                    return True, "Archivo ya sincronizado"
            else:
                print(f"⚠️ Archivo no existe en Drive: {archivo_drive}")
                
                # Si archivo local existe, copiarlo a Drive
                if os.path.exists(archivo_local):
                    try:
                        shutil.copy2(archivo_local, archivo_drive)
                        return True, f"Archivo local copiado a Drive"
                    except shutil.SameFileError:
                        return True, "Archivo ya sincronizado"
                else:
                    return False, f"No existe archivo ni en Drive ni local"
                    
        except Exception as e:
            error_msg = f"Error refrescando archivo: {e}"
            print(f"❌ {error_msg}")
            self.error_ultimo = error_msg
            return False, error_msg
    
    def guardar_a_drive(self, archivo_local, año_opcional=None):
        """Guarda archivo a Drive con mejor manejo de errores - CORREGIDO"""
        try:
            if not self.configurado:
                return False, "Drive no configurado"
            
            if not os.path.exists(archivo_local):
                return False, f"Archivo local no existe: {archivo_local}"
            
            año = año_opcional or "2025"
            nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            # CORRECCIÓN: Verificar si son el mismo archivo
            if os.path.abspath(archivo_local) == os.path.abspath(archivo_drive):
                print(f"ℹ️ Archivo ya está en Drive, no necesita guardarse")
                return True, "Archivo ya está en Drive"
            
            print(f"💾 Guardando: {archivo_local} → {archivo_drive}")
            
            # Copiar archivo con manejo de SameFileError
            try:
                shutil.copy2(archivo_local, archivo_drive)
            except shutil.SameFileError:
                print(f"ℹ️ Archivos son el mismo, no se requiere copia")
                return True, "Archivo ya sincronizado"
            
            # Verificar que se copió correctamente
            if os.path.exists(archivo_drive):
                tamaño_local = os.path.getsize(archivo_local)
                tamaño_drive = os.path.getsize(archivo_drive)
                
                if tamaño_local == tamaño_drive:
                    return True, f"Archivo guardado exitosamente en Drive"
                else:
                    return False, f"Error: tamaños no coinciden (local:{tamaño_local} vs drive:{tamaño_drive})"
            else:
                return False, f"Error: archivo no se copió correctamente"
                
        except Exception as e:
            error_msg = f"Error guardando a Drive: {e}"
            print(f"❌ {error_msg}")
            self.error_ultimo = error_msg
            return False, error_msg
    
    def obtener_estado(self):
        """Obtiene el estado actual de Drive para mostrar en la interfaz"""
        try:
            if not self.configurado:
                return "❌ Drive: No configurado"
            
            if self.error_ultimo:
                return f"❌ Drive: {self.error_ultimo}"
            
            # Verificar que la carpeta sigue siendo accesible
            if self.carpeta_sync and os.path.exists(self.carpeta_sync):
                try:
                    # Contar archivos Excel en la carpeta
                    archivos_excel = [f for f in os.listdir(self.carpeta_sync) if f.endswith('.xlsx')]
                    return f"✅ Drive: {len(archivos_excel)} archivos sincronizados"
                except Exception as e:
                    return f"⚠️ Drive: Error acceso ({str(e)[:30]})"
            else:
                return "⚠️ Drive: Carpeta no accesible"
                
        except Exception as e:
            return f"❌ Drive: Error ({str(e)[:30]})"
