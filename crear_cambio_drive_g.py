#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CREAR CAMBIO DIRECTO EN DRIVE G:
"""

import os
import pandas as pd
from datetime import datetime
import shutil

def crear_cambio_drive_g():
    """Crea un cambio directo en Drive G:"""
    
    archivo_drive = r"G:\Mi unidad\SistemaScanLic_Excel\Licencias_Medicas_2025.xlsx"
    
    print(f"🎯 CREANDO CAMBIO EN DRIVE G:")
    print(f"📂 Archivo: {archivo_drive}")
    
    if not os.path.exists(archivo_drive):
        print(f"❌ Archivo no existe: {archivo_drive}")
        return False
    
    try:
        # NO crear backup en Drive para evitar confusión
        print(f"� Modificando archivo directamente (sin backup en Drive)")
        
        # Leer archivo
        df = pd.read_excel(archivo_drive)
        registros_antes = len(df)
        print(f"📊 Registros antes: {registros_antes}")
        
        # Agregar fila de prueba
        timestamp = datetime.now().strftime("%H:%M:%S")
        nueva_fila = {
            'FECHA_DOCUMENTO': datetime.now().strftime("%Y-%m-%d"),
            'NUMERO_DOCUMENTO': f"PRUEBA_SYNC_{int(datetime.now().timestamp())}",
            'NOMBRE_FUNCIONARIO': f'PRUEBA SINCRONIZACIÓN - {timestamp}',
            'RUN': '11.111.111-1',
            'CARGO': 'TESTING',
            'UNIDAD': 'SYNC_TEST',
            'FECHA_INICIO': datetime.now().strftime("%Y-%m-%d"),
            'FECHA_TERMINO': datetime.now().strftime("%Y-%m-%d"),
            'DIAS': 1,
            'TIPO_LICENCIA': 'Test',
            'OBSERVACIONES': f'CAMBIO EN DRIVE PARA PROBAR BOTÓN - {timestamp}'
        }
        
        # Agregar columnas faltantes
        for col in nueva_fila.keys():
            if col not in df.columns:
                df[col] = ''
        
        # Agregar fila
        df = pd.concat([df, pd.DataFrame([nueva_fila])], ignore_index=True)
        
        # Guardar
        df.to_excel(archivo_drive, index=False)
        
        registros_despues = len(df)
        print(f"✅ Cambio creado exitosamente!")
        print(f"📊 Registros después: {registros_despues}")
        print(f"📝 Fila agregada: {nueva_fila['NOMBRE_FUNCIONARIO']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 CREANDO CAMBIO DIRECTO EN DRIVE G:")
    print("=" * 50)
    
    exito = crear_cambio_drive_g()
    
    if exito:
        print(f"\n🎯 ¡CAMBIO CREADO EN DRIVE!")
        print(f"✅ AHORA PUEDES PROBAR:")
        print(f"1. Ejecutar: python main.py")
        print(f"2. Presionar 'FORZAR Actualización Drive'")
        print(f"3. Ver si aparece el nuevo registro")
        print(f"4. ¡Debería funcionar perfectamente!")
    else:
        print(f"\n❌ FALLÓ")
