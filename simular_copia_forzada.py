#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulación de la nueva copia forzada para verificar que funciona
"""

import os
import sys
import shutil
import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def simular_copia_forzada():
    print("🧪 SIMULACIÓN DE COPIA FORZADA")
    print("=" * 40)
    
    try:
        # Importar para obtener configuración
        from drive_local import DriveLocal
        
        drive_local = DriveLocal()
        if not drive_local.configurado:
            print("❌ Drive no configurado - no se puede simular")
            return
        
        # Rutas
        año_actual = 2025
        ruta_local = os.path.join("base_datos_excel", f"Licencias_Medicas_{año_actual}.xlsx")
        ruta_drive = drive_local.obtener_ruta_excel(año_actual)
        
        print(f"📂 Local: {ruta_local}")
        print(f"📂 Drive: {ruta_drive}")
        
        # Verificar existencia
        local_existe = os.path.exists(ruta_local)
        drive_existe = os.path.exists(ruta_drive) if ruta_drive else False
        
        print(f"📄 Local existe: {local_existe}")
        print(f"📄 Drive existe: {drive_existe}")
        
        if not drive_existe:
            print("❌ No se puede simular - archivo Drive no existe")
            return
        
        # Información ANTES
        if local_existe:
            local_stat = os.stat(ruta_local)
            print(f"📊 Local antes: {local_stat.st_size} bytes")
        
        drive_stat = os.stat(ruta_drive)
        print(f"📊 Drive: {drive_stat.st_size} bytes")
        
        # SIMULAR los pasos (SIN ejecutar realmente)
        print(f"\n🔄 PASOS QUE EJECUTARÁ LA FUNCIÓN:")
        print(f"1. 💾 Crear backup: {ruta_local}.backup_TIMESTAMP")
        
        if local_existe:
            print(f"2. 🗑️ Eliminar: {ruta_local}")
        else:
            print(f"2. ➡️ No hay archivo local que eliminar")
        
        print(f"3. 📥 Copiar: {ruta_drive} → {ruta_local}")
        print(f"4. ✅ Verificar tamaño coincide: {drive_stat.st_size} bytes")
        print(f"5. 🔄 Recargar datos en programa")
        
        # Verificar si son el mismo archivo (para diagnóstico)
        if local_existe:
            try:
                mismo_archivo = os.path.samefile(ruta_local, ruta_drive)
                print(f"\n🔍 DIAGNÓSTICO:")
                print(f"   samefile(): {mismo_archivo}")
                
                if mismo_archivo:
                    print(f"   ⚠️ SON EL MISMO ARCHIVO")
                    print(f"   ✅ La eliminación previa resolverá esto")
                else:
                    print(f"   ✅ Son archivos diferentes")
                    print(f"   ✅ No habrá problema de 'same file'")
            except Exception as e:
                print(f"   ❌ Error verificando: {e}")
        
        print(f"\n🎯 RESULTADO ESPERADO:")
        print(f"• Sin error 'are the same file'")
        print(f"• Archivo actualizado desde Drive")
        print(f"• Vista previa con cambios de Drive")
        
    except Exception as e:
        print(f"❌ Error en simulación: {e}")

if __name__ == "__main__":
    simular_copia_forzada()
