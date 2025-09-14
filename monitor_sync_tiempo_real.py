#!/usr/bin/env python3
"""
Monitor de Sincronización en Tiempo Real
Monitorea archivos de Drive y muestra cambios en tiempo real
"""

import os
import sys
import time
import hashlib
from datetime import datetime
from pathlib import Path

def obtener_hash_archivo(ruta_archivo):
    """Obtiene el hash MD5 de un archivo"""
    if not os.path.exists(ruta_archivo):
        return None
    
    try:
        with open(ruta_archivo, 'rb') as f:
            contenido = f.read()
        return hashlib.md5(contenido).hexdigest()
    except:
        return None

def main():
    print("=" * 80)
    print("🔍 MONITOR DE SINCRONIZACIÓN EN TIEMPO REAL - GOOGLE DRIVE")
    print("=" * 80)
    
    # Configurar archivo a monitorear
    try:
        from drive_simple_funcional import DriveSimple
        drive = DriveSimple()
        
        if not drive.configurado:
            print("❌ Google Drive no configurado")
            return
        
        año_actual = 2025
        archivo_monitor = f"Licencias_Medicas_{año_actual}.xlsx"
        ruta_completa = os.path.join(drive.carpeta_sync, archivo_monitor)
        
        print(f"📁 Carpeta Drive: {drive.carpeta_sync}")
        print(f"📄 Archivo a monitorear: {archivo_monitor}")
        print(f"🔗 Ruta completa: {ruta_completa}")
        
        if not os.path.exists(ruta_completa):
            print(f"❌ Archivo no encontrado: {ruta_completa}")
            return
        
    except Exception as e:
        print(f"❌ Error configurando monitor: {e}")
        return
    
    print(f"\n🚀 INICIANDO MONITOREO EN TIEMPO REAL")
    print(f"   ⏰ Verificación cada 2 segundos")
    print(f"   🔄 Presiona Ctrl+C para detener")
    print(f"   📝 Para probar: Ve a drive.google.com y edita el archivo Excel")
    print("-" * 80)
    
    # Estado inicial
    hash_anterior = obtener_hash_archivo(ruta_completa)
    contador_ciclos = 0
    cambios_detectados = 0
    
    try:
        while True:
            contador_ciclos += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Verificar hash actual
            hash_actual = obtener_hash_archivo(ruta_completa)
            
            if hash_actual is None:
                print(f"⚠️ [{timestamp}] No se pudo leer el archivo")
                time.sleep(2)
                continue
            
            # Detectar cambios
            if hash_anterior and hash_actual != hash_anterior:
                cambios_detectados += 1
                print(f"🎉 [{timestamp}] ¡CAMBIO DETECTADO! #{cambios_detectados}")
                print(f"   📊 Hash anterior: {hash_anterior[:12]}...")
                print(f"   📊 Hash nuevo:    {hash_actual[:12]}...")
                
                # Obtener información del archivo
                try:
                    stat_info = os.stat(ruta_completa)
                    tamaño = stat_info.st_size
                    modificado = datetime.fromtimestamp(stat_info.st_mtime).strftime('%H:%M:%S')
                    print(f"   📏 Tamaño: {tamaño} bytes")
                    print(f"   🕐 Modificado: {modificado}")
                except:
                    pass
                
                # Simular lo que haría el programa principal
                print(f"   🔄 En el programa principal se ejecutaría:")
                print(f"      → cargar_datos_año()")
                print(f"      → actualizar_tabla()")
                print(f"      → mostrar notificación al usuario")
                
                hash_anterior = hash_actual
                
            elif contador_ciclos % 15 == 0:  # Cada 30 segundos
                print(f"🔍 [{timestamp}] Monitoreo activo - Ciclo {contador_ciclos} - Sin cambios")
            
            # Actualizar hash para próxima iteración
            if not hash_anterior:
                hash_anterior = hash_actual
            
            time.sleep(2)  # Misma frecuencia que el programa principal
            
    except KeyboardInterrupt:
        print(f"\n🛑 Monitor detenido por el usuario")
        print(f"📊 Estadísticas:")
        print(f"   • Ciclos ejecutados: {contador_ciclos}")
        print(f"   • Cambios detectados: {cambios_detectados}")
        print(f"   • Duración: {contador_ciclos * 2} segundos")
        
    except Exception as e:
        print(f"❌ Error durante el monitoreo: {e}")

if __name__ == "__main__":
    main()
