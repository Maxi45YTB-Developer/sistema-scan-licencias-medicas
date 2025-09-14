#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT PARA PROBAR LA SINCRONIZACIÓN SIMPLIFICADA
Modifica el archivo de Drive para crear una diferencia y probar el botón
"""

import os
import pandas as pd
from datetime import datetime

def crear_cambio_en_drive():
    """Crea un cambio en el archivo de Drive para probar la sincronización"""
    
    # Buscar la carpeta de Drive
    posibles_rutas_drive = [
        os.path.expanduser("~/Google Drive/Licencias_Medicas_Sistema"),
        os.path.expanduser("~/GoogleDrive/Licencias_Medicas_Sistema"),
        "C:/Users/9491230019/Google Drive/Licencias_Medicas_Sistema",
        "C:/Users/9491230019/GoogleDrive/Licencias_Medicas_Sistema"
    ]
    
    carpeta_drive = None
    for ruta in posibles_rutas_drive:
        if os.path.exists(ruta):
            carpeta_drive = ruta
            break
    
    if not carpeta_drive:
        print("❌ No se encontró la carpeta de Google Drive")
        print("Rutas buscadas:")
        for ruta in posibles_rutas_drive:
            print(f"  - {ruta}")
        return False
    
    archivo_drive = os.path.join(carpeta_drive, "Licencias_Medicas_2025.xlsx")
    
    if not os.path.exists(archivo_drive):
        print(f"❌ No se encontró el archivo: {archivo_drive}")
        return False
    
    print(f"📂 Encontrado: {archivo_drive}")
    
    try:
        # Leer archivo actual
        df = pd.read_excel(archivo_drive)
        print(f"📊 Registros actuales: {len(df)}")
        
        # Agregar una fila de prueba al final
        nueva_fila = {
            'FECHA_DOCUMENTO': datetime.now().strftime("%Y-%m-%d"),
            'NUMERO_DOCUMENTO': f"PRUEBA_{int(datetime.now().timestamp())}",
            'NOMBRE_FUNCIONARIO': 'PRUEBA SINCRONIZACIÓN',
            'RUN': '12.345.678-9',
            'CARGO': 'PRUEBA',
            'UNIDAD': 'TEST',
            'FECHA_INICIO': datetime.now().strftime("%Y-%m-%d"),
            'FECHA_TERMINO': datetime.now().strftime("%Y-%m-%d"),
            'DIAS': 1,
            'TIPO_LICENCIA': 'Médica',
            'OBSERVACIONES': f'Prueba sincronización - {datetime.now().strftime("%H:%M:%S")}'
        }
        
        # Agregar columnas que falten
        for col in nueva_fila.keys():
            if col not in df.columns:
                df[col] = ''
        
        # Agregar la nueva fila
        df = pd.concat([df, pd.DataFrame([nueva_fila])], ignore_index=True)
        
        # Crear backup
        backup = archivo_drive + f".backup_test_{int(datetime.now().timestamp())}"
        import shutil
        shutil.copy2(archivo_drive, backup)
        print(f"💾 Backup: {os.path.basename(backup)}")
        
        # Guardar con cambio
        df.to_excel(archivo_drive, index=False)
        print(f"✅ Registro de prueba agregado")
        print(f"📊 Nuevos registros: {len(df)}")
        print(f"🔄 Ahora puedes probar el botón 'FORZAR Actualización Drive'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 CREANDO CAMBIO EN DRIVE PARA PROBAR SINCRONIZACIÓN")
    print("=" * 60)
    
    exito = crear_cambio_en_drive()
    
    if exito:
        print(f"\n🎯 CAMBIO CREADO EXITOSAMENTE!")
        print(f"✅ AHORA PUEDES:")
        print(f"1. Ejecutar: python main.py")
        print(f"2. Presionar 'FORZAR Actualización Drive'") 
        print(f"3. Verificar que el nuevo registro aparece")
        print(f"4. ¡La sincronización debería funcionar!")
    else:
        print(f"\n❌ NO SE PUDO CREAR EL CAMBIO")
        print(f"Verifica que Google Drive esté sincronizando")
