#!/usr/bin/env python3
"""
Simulación del botón "Actualizar Vista desde Drive"
"""
import os
import shutil
from datetime import datetime
import traceback

def simular_boton_actualizar():
    print("🔄 SIMULANDO BOTÓN 'ACTUALIZAR VISTA DESDE DRIVE'")
    print("=" * 60)
    
    try:
        # Importar módulos
        from drive_simple_funcional import DriveSimple
        from main import SistemaScanLic
        
        # Crear instancia de Drive
        drive = DriveSimple()
        print(f"Drive configurado: {drive.configurado}")
        
        if not drive.configurado:
            print("❌ Drive no configurado")
            return
        
        # Simular los pasos del método
        año_actual = 2025
        
        print(f"\n🔍 PASO 1: Obtener rutas")
        ruta_excel_local = f"Licencias_Medicas_{año_actual}.xlsx"
        ruta_excel_drive = os.path.join(drive.carpeta_sync, f"Licencias_Medicas_{año_actual}.xlsx")
        
        print(f"   Local: {ruta_excel_local}")
        print(f"   Drive: {ruta_excel_drive}")
        print(f"   Drive existe: {os.path.exists(ruta_excel_drive)}")
        
        if not os.path.exists(ruta_excel_drive):
            print("❌ No existe archivo en Drive")
            return
        
        print(f"\n💾 PASO 2: Backup archivo local")
        if os.path.exists(ruta_excel_local):
            backup_path = ruta_excel_local + f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(ruta_excel_local, backup_path)
            print(f"   Backup creado: {backup_path}")
        else:
            print("   No hay archivo local para hacer backup")
        
        print(f"\n📋 PASO 3: Copiar desde Drive")
        os.makedirs(os.path.dirname(ruta_excel_local) if os.path.dirname(ruta_excel_local) else ".", exist_ok=True)
        
        # Comparar tamaños ANTES de copiar
        tamaño_drive = os.path.getsize(ruta_excel_drive)
        tamaño_local_antes = os.path.getsize(ruta_excel_local) if os.path.exists(ruta_excel_local) else 0
        
        print(f"   Tamaño Drive: {tamaño_drive} bytes")
        print(f"   Tamaño Local (antes): {tamaño_local_antes} bytes")
        
        # Copiar archivo
        shutil.copy2(ruta_excel_drive, ruta_excel_local)
        print(f"   ✅ Archivo copiado")
        
        # Verificar después de copiar
        if os.path.exists(ruta_excel_local):
            tamaño_local_despues = os.path.getsize(ruta_excel_local)
            print(f"   Tamaño Local (después): {tamaño_local_despues} bytes")
            
            if tamaño_local_despues == tamaño_drive:
                print("   ✅ Copia exitosa - Tamaños coinciden")
            else:
                print("   ⚠️ Advertencia - Tamaños no coinciden")
        else:
            print("   ❌ Error - Archivo local no se creó")
            return
        
        print(f"\n📊 PASO 4: Verificar contenido del Excel")
        try:
            import pandas as pd
            df = pd.read_excel(ruta_excel_local)
            print(f"   Filas: {len(df)}")
            print(f"   Columnas: {len(df.columns)}")
            print(f"   Columnas: {list(df.columns)}")
            
            # Mostrar algunas filas
            if len(df) > 0:
                print(f"   Primera fila:")
                for col in df.columns:
                    print(f"     {col}: {df.iloc[0][col]}")
        except Exception as e:
            print(f"   ❌ Error leyendo Excel: {e}")
        
        print(f"\n✅ SIMULACIÓN COMPLETADA")
        
    except Exception as e:
        print(f"❌ Error en simulación: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    simular_boton_actualizar()
