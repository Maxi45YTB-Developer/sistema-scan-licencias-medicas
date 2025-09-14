"""
IMPLEMENTACIÓN SIMPLE DE GOOGLE DRIVE
Basada en el código funcional de MaxLicenciasScan-Pro
"""
import os
import shutil
from tkinter import messagebox

# Ruta de Google Drive (como en tu repo funcional)
GDRIVE_SYNC_PATH = r"G:\Mi unidad\SistemaScanLic_Excel"

class DriveSimple:
    """Clase simple para Google Drive basada en tu implementación funcional"""
    
    def __init__(self):
        self.configurado = self.detectar_drive()
        
    def detectar_drive(self):
        """Detecta si Google Drive está disponible"""
        drive_paths = [
            r"G:\Mi unidad",
            r"G:\My Drive",
            os.path.expanduser("~/Google Drive"),
            "C:\\Users\\{}\\Google Drive".format(os.getenv('USERNAME'))
        ]
        
        for path in drive_paths:
            if os.path.exists(path):
                # Crear carpeta SistemaScanLic_Excel si no existe
                self.carpeta_sync = os.path.join(path, "SistemaScanLic_Excel")
                os.makedirs(self.carpeta_sync, exist_ok=True)
                return True
        return False
    
    def refrescar_archivo(self, año_actual, archivo_local):
        """Refresca archivo desde Drive con sincronización bidireccional inteligente"""
        try:
            nombre_archivo = f"Licencias_Medicas_{año_actual}.xlsx"
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            print(f"🔄 SINCRONIZACIÓN BIDIRECCIONAL INTELIGENTE")
            print(f"   📂 Drive: {archivo_drive}")
            print(f"   💻 Local: {archivo_local}")
            
            # Asegurar que la carpeta local existe
            os.makedirs(os.path.dirname(archivo_local), exist_ok=True)
            
            # Caso 1: Archivo no existe en Drive - subir desde local si existe
            if not os.path.exists(archivo_drive):
                if os.path.exists(archivo_local):
                    print("   📤 Subiendo archivo local a Drive (Drive vacío)")
                    shutil.copy2(archivo_local, archivo_drive)
                    return True, f"Archivo subido a Drive desde local"
                else:
                    print("   ⚠️ No existe ni en Drive ni local - crear vacío")
                    # Crear archivo vacío en ambos lugares
                    self._crear_archivo_vacio(año_actual, archivo_local)
                    shutil.copy2(archivo_local, archivo_drive)
                    return True, "Archivo Excel vacío creado en Drive y local"
            
            # Caso 2: Archivo no existe local - descargar desde Drive
            if not os.path.exists(archivo_local):
                print("   📥 Descargando desde Drive (local vacío)")
                shutil.copy2(archivo_drive, archivo_local)
                return True, f"Archivo descargado desde Drive"
            
            # Caso 3: Ambos archivos existen - sincronización inteligente
            return self._sincronizacion_bidireccional(archivo_drive, archivo_local)
                
        except Exception as e:
            print(f"❌ Error en sincronización: {e}")
            return False, f"Error refrescando: {e}"
    
    def _sincronizacion_bidireccional(self, archivo_drive, archivo_local):
        """Sincronización bidireccional inteligente entre Drive y local"""
        try:
            # Obtener estadísticas de ambos archivos
            drive_stat = os.stat(archivo_drive)
            local_stat = os.stat(archivo_local)
            
            print(f"   📊 Drive: {drive_stat.st_size} bytes, {drive_stat.st_mtime}")
            print(f"   📊 Local: {local_stat.st_size} bytes, {local_stat.st_mtime}")
            
            # Estrategia 1: Comparar por tamaño (indicador más confiable de cambios)
            if drive_stat.st_size != local_stat.st_size:
                if drive_stat.st_size > local_stat.st_size:
                    print("   📥 Drive tiene más datos - descargando")
                    shutil.copy2(archivo_drive, archivo_local)
                    return True, f"Drive tenía más datos ({drive_stat.st_size} vs {local_stat.st_size} bytes)"
                else:
                    print("   📤 Local tiene más datos - subiendo")
                    shutil.copy2(archivo_local, archivo_drive)
                    return True, f"Local tenía más datos ({local_stat.st_size} vs {drive_stat.st_size} bytes)"
            
            # Estrategia 2: Si mismo tamaño, comparar por fecha (con ventana de tolerancia)
            tiempo_diferencia = abs(drive_stat.st_mtime - local_stat.st_mtime)
            
            # Ventana de 30 segundos para compensar sincronización de Google Drive
            if tiempo_diferencia > 30:
                if drive_stat.st_mtime > local_stat.st_mtime:
                    print(f"   📥 Drive más reciente por {tiempo_diferencia:.0f}s - descargando")
                    shutil.copy2(archivo_drive, archivo_local)
                    return True, f"Drive más reciente (diferencia: {tiempo_diferencia:.0f}s)"
                else:
                    print(f"   📤 Local más reciente por {tiempo_diferencia:.0f}s - subiendo")
                    shutil.copy2(archivo_local, archivo_drive)
                    return True, f"Local más reciente (diferencia: {tiempo_diferencia:.0f}s)"
            
            # Estrategia 3: Verificación por contenido (hash MD5) como último recurso
            return self._verificar_por_contenido(archivo_drive, archivo_local)
            
        except Exception as e:
            print(f"❌ Error en sincronización bidireccional: {e}")
            return False, f"Error en sincronización bidireccional: {e}"
    
    def _verificar_por_contenido(self, archivo_drive, archivo_local):
        """Verifica archivos por contenido usando hash MD5"""
        try:
            import hashlib
            
            def obtener_hash(archivo):
                with open(archivo, 'rb') as f:
                    return hashlib.md5(f.read()).hexdigest()
            
            hash_drive = obtener_hash(archivo_drive)
            hash_local = obtener_hash(archivo_local)
            
            print(f"   🔍 Hash Drive: {hash_drive[:8]}...")
            print(f"   🔍 Hash Local: {hash_local[:8]}...")
            
            if hash_drive != hash_local:
                # Contenido diferente - preguntar al usuario o usar estrategia por defecto
                print("   ⚠️ Contenido diferente - usando Drive como fuente de verdad")
                shutil.copy2(archivo_drive, archivo_local)
                return True, "Contenido diferente - sincronizado desde Drive"
            else:
                print("   ✅ Contenido idéntico - no se requiere sincronización")
                return True, "Archivos idénticos - sin cambios"
                
        except Exception as e:
            print(f"❌ Error verificando contenido: {e}")
            return True, "Error verificando contenido - asumiendo sincronizado"
    
    def _crear_archivo_vacio(self, año, ruta_archivo):
        """Crea un archivo Excel vacío con la estructura correcta"""
        try:
            import pandas as pd
            from config import EXCEL_CONFIG
            
            # Crear DataFrame vacío con las columnas correctas
            df = pd.DataFrame(columns=EXCEL_CONFIG['columnas'])
            
            # Guardar archivo con formato correcto
            with pd.ExcelWriter(ruta_archivo, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
            
            print(f"   ✅ Archivo Excel vacío creado: {os.path.basename(ruta_archivo)}")
            
        except Exception as e:
            print(f"❌ Error creando archivo vacío: {e}")
            # Crear archivo vacío básico como fallback
            open(ruta_archivo, 'w').close()
    
    def guardar_a_drive(self, archivo_local, año_opcional=None):
        """Guarda archivo a Drive con verificación inteligente de cambios"""
        try:
            if not self.configurado:
                return False, "Drive no configurado"
                
            if not os.path.exists(archivo_local):
                return False, f"Archivo local no existe: {archivo_local}"
                
            nombre_archivo = os.path.basename(archivo_local)
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            print(f"💾 GUARDANDO A DRIVE: {nombre_archivo}")
            print(f"   📂 Origen: {archivo_local}")
            print(f"   📁 Destino: {archivo_drive}")
            
            # Normalizar rutas para comparar
            archivo_drive_norm = os.path.normpath(os.path.abspath(archivo_drive))
            archivo_local_norm = os.path.normpath(os.path.abspath(archivo_local))
            
            # Si son el mismo archivo, no hacer nada
            if archivo_drive_norm == archivo_local_norm:
                print("   ℹ️ Mismo archivo - no se requiere copia")
                return True, f"Archivo ya está en Drive (mismo archivo)"
            
            # Obtener estadísticas del archivo local
            local_stat = os.stat(archivo_local)
            print(f"   📊 Local: {local_stat.st_size} bytes")
            
            # Verificar si el archivo existe en Drive
            if os.path.exists(archivo_drive):
                drive_stat = os.stat(archivo_drive)
                print(f"   📊 Drive: {drive_stat.st_size} bytes")
                
                # Comparar contenido por tamaño primero
                if drive_stat.st_size == local_stat.st_size:
                    # Mismo tamaño - verificar por hash MD5 para estar seguros
                    try:
                        import hashlib
                        
                        def obtener_hash(archivo):
                            with open(archivo, 'rb') as f:
                                return hashlib.md5(f.read()).hexdigest()
                        
                        hash_local = obtener_hash(archivo_local)
                        hash_drive = obtener_hash(archivo_drive)
                        
                        if hash_local == hash_drive:
                            print("   ✅ Contenido idéntico - no se requiere actualización")
                            return True, "Archivo ya está actualizado en Drive (contenido idéntico)"
                        else:
                            print("   🔄 Contenido diferente - actualizando Drive")
                    except:
                        print("   ⚠️ No se pudo verificar contenido - actualizando por seguridad")
                else:
                    print(f"   🔄 Tamaño diferente - actualizando Drive")
            else:
                print("   📤 Archivo nuevo - copiando a Drive")
            
            # Crear backup del archivo existente en Drive (si existe y es diferente)
            if os.path.exists(archivo_drive):
                try:
                    backup_name = f"{nombre_archivo}.backup_{int(os.path.getmtime(archivo_drive))}"
                    backup_path = os.path.join(self.carpeta_sync, backup_name)
                    shutil.copy2(archivo_drive, backup_path)
                    print(f"   💾 Backup creado: {backup_name}")
                except:
                    print("   ⚠️ No se pudo crear backup")
            
            # Copiar archivo preservando metadatos
            shutil.copy2(archivo_local, archivo_drive)
            
            # Verificar que la copia fue exitosa
            if os.path.exists(archivo_drive):
                new_size = os.path.getsize(archivo_drive)
                print(f"   ✅ Guardado exitoso: {new_size} bytes")
                return True, f"Archivo guardado en Drive exitosamente ({new_size} bytes)"
            else:
                return False, "Error: archivo no se guardó correctamente"
            
        except Exception as e:
            print(f"❌ Error guardando a Drive: {e}")
            return False, f"Error copiando a Drive: {e}"
    
    def obtener_estado(self):
        """Obtiene el estado actual de Drive"""
        if not self.configurado:
            return "❌ Drive no configurado"
        
        try:
            archivos = len([f for f in os.listdir(self.carpeta_sync) if f.endswith('.xlsx')])
            return f"✅ Drive activo - {archivos} archivos"
        except:
            return "⚠️ Drive configurado pero inaccesible"
    
    def obtener_ruta_excel(self, año):
        """Obtiene la ruta del archivo Excel para un año específico en Drive"""
        if not self.configurado:
            return None
        nombre_archivo = f"Licencias_Medicas_{año}.xlsx"
        return os.path.join(self.carpeta_sync, nombre_archivo)
    
    # Propiedades de compatibilidad para el código existente
    @property
    def drive_path(self):
        """Compatibilidad: ruta base de Drive"""
        return getattr(self, '_drive_path', self.carpeta_sync if self.configurado else None)
    
    @drive_path.setter
    def drive_path(self, value):
        """Compatibilidad: setter para drive_path"""
        self._drive_path = value
    
    def refrescar_archivo_forzado(self, año_actual, archivo_local):
        """Fuerza la actualización desde Drive ignorando comparaciones de fecha/tamaño"""
        try:
            nombre_archivo = f"Licencias_Medicas_{año_actual}.xlsx"
            archivo_drive = os.path.join(self.carpeta_sync, nombre_archivo)
            
            if not os.path.exists(archivo_drive):
                return False, f"Archivo no existe en Drive:\n{archivo_drive}"
            
            # Normalizar rutas para comparar
            archivo_drive_norm = os.path.normpath(os.path.abspath(archivo_drive))
            archivo_local_norm = os.path.normpath(os.path.abspath(archivo_local))
            
            # Si son el mismo archivo, no hacer nada
            if archivo_drive_norm == archivo_local_norm:
                return True, f"Archivo ya está actualizado (mismo archivo)"
            
            # FORZAR la copia sin comparaciones
            shutil.copy2(archivo_drive, archivo_local)
            return True, f"Archivo FORZADO desde Drive"
                
        except Exception as e:
            return False, f"Error forzando actualización: {e}"
    
    def contar_archivos_sincronizados(self):
        """Cuenta los archivos Excel sincronizados en Drive"""
        if not self.configurado:
            return 0
        
        try:
            archivos = [f for f in os.listdir(self.carpeta_sync) if f.endswith('.xlsx')]
            return len(archivos)
        except:
            return 0

# Funciones globales para integrar en main.py
def integrar_drive_simple_en_main():
    """
    INSTRUCCIONES PARA INTEGRAR EN MAIN.PY:
    
    1. Importar al inicio de main.py:
    from drive_simple_funcional import DriveSimple
    
    2. En __init__ agregar:
    self.drive_simple = DriveSimple()
    
    3. Reemplazar función sincronizar_manual_desde_drive con:
    Ver función sincronizar_manual_simple() abajo
    
    4. En guardar_datos_automatico agregar:
    if self.drive_simple.configurado:
        self.drive_simple.guardar_a_drive(ruta_excel)
    """
    pass

def sincronizar_manual_simple(self):
    """Función para reemplazar sincronizar_manual_desde_drive en main.py"""
    try:
        archivo_local = self.obtener_ruta_excel_año()
        
        # Refrescar como en tu repo funcional
        exito, mensaje = self.drive_simple.refrescar_archivo(self.año_actual, archivo_local)
        
        if exito:
            # Recargar datos (como en tu repo)
            datos_anteriores = len(self.datos_extraidos)
            self.cargar_datos_año()
            self.actualizar_tabla()
            datos_nuevos = len(self.datos_extraidos)
            diferencia = datos_nuevos - datos_anteriores
            
            # Mensaje como en tu repo
            if diferencia != 0:
                simbolo = "📈" if diferencia > 0 else "📉"
                messagebox.showinfo("Refresco OK", 
                                  f"✅ Archivo actualizado desde Drive.\n\n"
                                  f"{simbolo} Registros: {datos_anteriores} → {datos_nuevos}\n"
                                  f"Cambio: {'+' if diferencia > 0 else ''}{diferencia} registros")
            else:
                messagebox.showinfo("Refresco OK", "✅ Archivo actualizado desde Drive.")
            
            self.status_var.set(f"Actualizado desde Drive - {datos_nuevos} registros")
        else:
            messagebox.showerror("Refresco fallido", f"No se pudo refrescar:\n{mensaje}")
            
    except Exception as e:
        messagebox.showerror("Refresco fallido", f"No se pudo refrescar:\n{e}")
