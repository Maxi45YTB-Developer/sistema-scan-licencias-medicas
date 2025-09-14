#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MONITOR DE SINCRONIZACIÓN
Monitorea los archivos para ver qué pasa cuando presionas el botón
"""

import os
import time
from datetime import datetime

def monitorear_carpeta():
    """Monitorea la carpeta para ver cambios"""
    
    carpeta = "base_datos_excel"
    
    print("🔍 MONITOR DE SINCRONIZACIÓN")
    print("=" * 40)
    print(f"📂 Monitoreando: {carpeta}")
    print(f"⏰ Iniciado: {datetime.now().strftime('%H:%M:%S')}")
    print("\n💡 INSTRUCCIONES:")
    print("1. Ejecuta este script")
    print("2. En otra terminal: python main.py")
    print("3. Presiona el botón 'FORZAR Actualización Drive'")
    print("4. Observa este monitor")
    print("\n🔄 Monitoreando... (Ctrl+C para parar)")
    
    archivos_anteriores = set()
    if os.path.exists(carpeta):
        archivos_anteriores = set(os.listdir(carpeta))
        print(f"📁 Archivos iniciales: {len(archivos_anteriores)}")
        for archivo in sorted(archivos_anteriores):
            print(f"   📄 {archivo}")
    
    try:
        while True:
            time.sleep(1)  # Verificar cada segundo
            
            if os.path.exists(carpeta):
                archivos_actuales = set(os.listdir(carpeta))
                
                # Detectar archivos nuevos
                nuevos = archivos_actuales - archivos_anteriores
                eliminados = archivos_anteriores - archivos_actuales
                
                if nuevos:
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"\n🆕 [{timestamp}] ARCHIVOS NUEVOS:")
                    for archivo in nuevos:
                        archivo_path = os.path.join(carpeta, archivo)
                        if os.path.exists(archivo_path):
                            size = os.path.getsize(archivo_path)
                            print(f"   ✅ {archivo} ({size} bytes)")
                            
                            # Si es un backup, resaltar
                            if '.backup_' in archivo:
                                print(f"      🎯 ¡BACKUP DETECTADO!")
                
                if eliminados:
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"\n🗑️ [{timestamp}] ARCHIVOS ELIMINADOS:")
                    for archivo in eliminados:
                        print(f"   ❌ {archivo}")
                
                archivos_anteriores = archivos_actuales
            
    except KeyboardInterrupt:
        print(f"\n\n⏹️ Monitor detenido")
        print(f"⏰ {datetime.now().strftime('%H:%M:%S')}")
        
        # Mostrar estado final
        if os.path.exists(carpeta):
            archivos_finales = os.listdir(carpeta)
            backups = [f for f in archivos_finales if '.backup_' in f]
            
            print(f"\n📊 ESTADO FINAL:")
            print(f"   📁 Total archivos: {len(archivos_finales)}")
            print(f"   💾 Backups: {len(backups)}")
            
            if backups:
                print(f"   📋 Lista de backups:")
                for backup in sorted(backups):
                    backup_path = os.path.join(carpeta, backup)
                    if os.path.exists(backup_path):
                        stat_info = os.stat(backup_path)
                        mod_time = datetime.fromtimestamp(stat_info.st_mtime)
                        print(f"      💾 {backup}")
                        print(f"         ⏰ {mod_time.strftime('%H:%M:%S')}")

if __name__ == "__main__":
    monitorear_carpeta()
