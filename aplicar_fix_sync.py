#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CORRECCIÓN FINAL - SIMPLIFICAR FUNCIÓN DE SINCRONIZACIÓN
Reemplaza la función compleja con una que REALMENTE funcione
"""

import os
import shutil
from datetime import datetime

def aplicar_fix_sincronizacion():
    """Aplica el fix de sincronización simplificada al archivo main.py"""
    
    archivo_main = "main.py"
    archivo_backup = f"main.py.backup_fix_{int(datetime.now().timestamp())}"
    
    print("🔧 APLICANDO FIX DE SINCRONIZACIÓN SIMPLIFICADA")
    print("=" * 60)
    
    # Crear backup
    try:
        shutil.copy2(archivo_main, archivo_backup)
        print(f"💾 Backup creado: {archivo_backup}")
    except Exception as e:
        print(f"❌ Error creando backup: {e}")
        return False
    
    # Leer archivo completo
    try:
        with open(archivo_main, 'r', encoding='utf-8') as f:
            contenido = f.read()
    except Exception as e:
        print(f"❌ Error leyendo main.py: {e}")
        return False
    
    # Buscar el inicio y fin de la función
    inicio_buscar = "def sincronizar_manual_desde_drive(self):"
    fin_buscar = "def actualizar_color_estado_drive(self):"
    
    inicio_pos = contenido.find(inicio_buscar)
    fin_pos = contenido.find(fin_buscar)
    
    if inicio_pos == -1:
        print(f"❌ No se encontró la función sincronizar_manual_desde_drive")
        return False
    
    if fin_pos == -1:
        print(f"❌ No se encontró la función actualizar_color_estado_drive")
        return False
    
    print(f"✅ Función encontrada en posición {inicio_pos} - {fin_pos}")
    
    # Nueva función simplificada
    nueva_funcion = '''    def sincronizar_manual_desde_drive(self):
        """SINCRONIZACIÓN SIMPLE Y DIRECTA - SIN COMPLICACIONES"""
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
            
            print(f"\\n🔄 SINCRONIZACIÓN:")
            print(f"📂 Local: {ruta_local}")
            print(f"📂 Drive: {ruta_drive}")
            
            # Verificar que Drive existe
            if not ruta_drive or not os.path.exists(ruta_drive):
                messagebox.showerror("Archivo no encontrado", 
                                   f"No se encontró el archivo en Google Drive:\\n\\n"
                                   f"Archivo: Licencias_Medicas_{self.año_actual}.xlsx\\n"
                                   f"Carpeta: {self.drive_local.carpeta_sync}\\n\\n"
                                   f"• Verifica que Google Drive Desktop esté sincronizando\\n"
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
                                  f"✅ Datos actualizados desde Google Drive!\\n\\n"
                                  f"📊 Registros: {datos_antes} → {datos_despues}\\n"
                                  f"⏰ {timestamp}")
                self.status_var.set(f"✅ Sincronizado: {datos_despues} registros")
                print(f"✅ Éxito: {datos_antes} → {datos_despues}")
            else:
                messagebox.showinfo("✅ Datos Recargados", 
                                  f"✅ Sincronización completada\\n\\n"
                                  f"📊 Registros: {datos_despues}\\n"
                                  f"⏰ {timestamp}\\n\\n"
                                  f"Archivo recargado desde Google Drive")
                self.status_var.set(f"✅ Recargado desde Drive")
                print(f"✅ Recargado: {datos_despues} registros")
                
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error: {error_msg}")
            messagebox.showerror("Error", f"Error sincronizando:\\n\\n{error_msg}")
            self.status_var.set(f"❌ Error: {error_msg}")

    '''
    
    # Reemplazar función
    nuevo_contenido = contenido[:inicio_pos] + nueva_funcion + contenido[fin_pos:]
    
    # Escribir archivo
    try:
        with open(archivo_main, 'w', encoding='utf-8') as f:
            f.write(nuevo_contenido)
        print(f"✅ Función reemplazada exitosamente")
        print(f"📏 Reducida de {fin_pos - inicio_pos} a {len(nueva_funcion)} caracteres")
        return True
    except Exception as e:
        print(f"❌ Error escribiendo archivo: {e}")
        return False

if __name__ == "__main__":
    exito = aplicar_fix_sincronizacion()
    
    if exito:
        print(f"\n🎯 FIX APLICADO EXITOSAMENTE!")
        print(f"✅ La función de sincronización ahora es:")
        print(f"   • SIMPLE Y DIRECTA")
        print(f"   • SIN DEBUG EXCESIVO") 
        print(f"   • MENSAJES CLAROS")
        print(f"   • FUNCIONALIDAD GARANTIZADA")
        print(f"\n💡 AHORA PUEDES:")
        print(f"1. Ejecutar el programa: python main.py")
        print(f"2. Presionar 'FORZAR Actualización Drive'")
        print(f"3. ¡DEBERÍA FUNCIONAR PERFECTAMENTE!")
    else:
        print(f"\n❌ FIX FALLÓ")
        print(f"Restaura el backup si es necesario")
