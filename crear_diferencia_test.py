#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test para crear una diferencia real y probar la sincronización
"""

import os
import sys
import pandas as pd
from datetime import datetime
import shutil

def crear_diferencia_y_probar():
    """Crea una diferencia real entre archivos y prueba la sincronización"""
    print("🧪 TEST: CREAR DIFERENCIA REAL Y PROBAR SINCRONIZACIÓN")
    print("=" * 60)
    
    try:
        # Importar módulos
        from drive_local import DriveLocal
        from config import EXCEL_CONFIG
        
        # Configurar Drive
        drive = DriveLocal()
        if not drive.configurado:
            print("❌ Drive no configurado")
            return False
        
        # Obtener rutas
        año_actual = datetime.now().year
        ruta_local = os.path.join("base_datos_excel", f"Licencias_Medicas_{año_actual}.xlsx")
        ruta_drive = drive.obtener_ruta_excel(año_actual)
        
        print(f"📂 Local: {ruta_local}")
        print(f"📂 Drive: {ruta_drive}")
        
        # Verificar archivos
        if not os.path.exists(ruta_local) or not os.path.exists(ruta_drive):
            print("❌ Archivos no encontrados")
            return False
        
        # PASO 1: Leer datos actuales
        print(f"\n📖 PASO 1: LEER DATOS ACTUALES")
        df_local = pd.read_excel(ruta_local, sheet_name=EXCEL_CONFIG['sheet_name'])
        df_drive = pd.read_excel(ruta_drive, sheet_name=EXCEL_CONFIG['sheet_name'])
        
        print(f"Local: {len(df_local)} registros")
        print(f"Drive: {len(df_drive)} registros")
        
        # PASO 2: CREAR UNA DIFERENCIA ARTIFICIAL
        print(f"\n🔧 PASO 2: CREANDO DIFERENCIA ARTIFICIAL")
        
        # Agregar un registro de prueba al archivo Drive
        nuevo_registro = {
            'RUT': '99999999-9',
            'NOMBRE_COMPLETO': 'PRUEBA SINCRONIZACION TEST',
            'ESCALAFON': 'PROFESIONAL',
            'GRADO': '15',
            'TIPO_DE_ENFERMEDAD': 'Enfermedad Común',
            'PRESTADOR': 'FONASA',
            'N_De_Licencia': '9999999999',
            'Desde': '29/07/2025',
            'Hasta': '30/07/2025',
            'Dias_Usados': '2',
            'DECRETO_ALCALDICIO': '999',
            'FECHA_DE_DECRETO': '29/07/2025'
        }
        
        # Agregar todas las columnas requeridas
        for col in EXCEL_CONFIG['columnas']:
            if col not in nuevo_registro:
                nuevo_registro[col] = ''
        
        # Agregar el registro al DataFrame de Drive
        df_drive_modificado = pd.concat([df_drive, pd.DataFrame([nuevo_registro])], ignore_index=True)
        
        # Crear backup del archivo Drive original
        backup_drive = ruta_drive + f".backup_test_{int(datetime.now().timestamp())}"
        shutil.copy2(ruta_drive, backup_drive)
        print(f"📂 Backup Drive creado: {backup_drive}")
        
        # Guardar el archivo Drive modificado
        with pd.ExcelWriter(ruta_drive, engine='openpyxl') as writer:
            df_drive_modificado.to_excel(writer, index=False, sheet_name=EXCEL_CONFIG['sheet_name'])
        
        print(f"✅ Archivo Drive modificado: {len(df_drive)} → {len(df_drive_modificado)} registros")
        print(f"➕ Agregado registro de prueba: {nuevo_registro['NOMBRE_COMPLETO']}")
        
        # PASO 3: VERIFICAR DIFERENCIA
        print(f"\n🔍 PASO 3: VERIFICAR DIFERENCIA CREADA")
        df_local_check = pd.read_excel(ruta_local, sheet_name=EXCEL_CONFIG['sheet_name'])
        df_drive_check = pd.read_excel(ruta_drive, sheet_name=EXCEL_CONFIG['sheet_name'])
        
        print(f"Local después: {len(df_local_check)} registros")
        print(f"Drive después: {len(df_drive_check)} registros")
        print(f"Diferencia: {len(df_drive_check) - len(df_local_check)} registros")
        
        if len(df_drive_check) > len(df_local_check):
            print(f"✅ DIFERENCIA CREADA EXITOSAMENTE")
            print(f"\n💡 AHORA PUEDES:")
            print(f"1. Ejecutar el programa: python main.py")
            print(f"2. Presionar el botón 'FORZAR Actualización Drive'")
            print(f"3. Deberías ver el nuevo registro en la vista previa")
            print(f"4. El registro agregado es: {nuevo_registro['NOMBRE_COMPLETO']}")
            
            return True
        else:
            print(f"❌ No se pudo crear la diferencia")
            return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    resultado = crear_diferencia_y_probar()
    
    print("\n" + "=" * 60)
    if resultado:
        print("✅ TEST COMPLETADO - DIFERENCIA CREADA")
        print("\n🎯 SIGUIENTE PASO:")
        print("Ejecuta el programa y presiona 'FORZAR Actualización Drive'")
        print("para verificar que la sincronización funciona correctamente.")
    else:
        print("❌ TEST FALLÓ")

if __name__ == "__main__":
    main()
