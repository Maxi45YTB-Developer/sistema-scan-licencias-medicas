#!/usr/bin/env python3
"""
Script para probar y forzar la sincronización de cambios desde Drive
"""

import os
import sys
import time
import tkinter as tk
from datetime import datetime

print("🔍 PROBANDO SINCRONIZACIÓN ESPECÍFICA DE CAMBIOS DE CONTENIDO...")

try:
    from main import SistemaScanLic
    
    print("✅ Importación exitosa")
    
    # Crear ventana temporal
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana
    
    # Crear instancia
    sistema = SistemaScanLic()
    
    print("✅ Sistema inicializado")
    print(f"📊 Datos cargados: {len(sistema.datos_extraidos)} registros")
    
    if sistema.datos_extraidos:
        # Mostrar primer registro para ver estado actual
        primer_registro = sistema.datos_extraidos[0]
        nombre = primer_registro.get('NOMBRE_APELLIDOS', 'N/A')
        
        # Campos específicos que pueden haber cambiado
        fecha_autorizacion = primer_registro.get('FECHA_DE_DECRETO_AUTORIZACION', '')
        decreto_autorizacion = primer_registro.get('DECRETO_ALCALDICIO_AUTORIZACION', '')
        
        print(f"\n👤 PRIMER REGISTRO ACTUAL:")
        print(f"   Nombre: {nombre}")
        print(f"   Fecha Autorización: '{fecha_autorizacion}'")
        print(f"   Decreto Autorización: '{decreto_autorizacion}'")
        
        # Probar sincronización manual forzada
        print(f"\n🔄 PROBANDO SINCRONIZACIÓN MANUAL FORZADA...")
        
        if hasattr(sistema, 'sincronizar_manual_desde_drive'):
            try:
                sistema.sincronizar_manual_desde_drive()
                print("✅ Sincronización manual ejecutada")
                
                # Verificar cambios después de sincronización
                if sistema.datos_extraidos:
                    primer_registro_nuevo = sistema.datos_extraidos[0]
                    fecha_autorizacion_nueva = primer_registro_nuevo.get('FECHA_DE_DECRETO_AUTORIZACION', '')
                    decreto_autorizacion_nuevo = primer_registro_nuevo.get('DECRETO_ALCALDICIO_AUTORIZACION', '')
                    
                    print(f"\n👤 PRIMER REGISTRO DESPUÉS DE SYNC:")
                    print(f"   Nombre: {primer_registro_nuevo.get('NOMBRE_APELLIDOS', 'N/A')}")
                    print(f"   Fecha Autorización: '{fecha_autorizacion_nueva}'")
                    print(f"   Decreto Autorización: '{decreto_autorizacion_nuevo}'")
                    
                    # Comparar cambios
                    if fecha_autorizacion != fecha_autorizacion_nueva:
                        print(f"🔄 CAMBIO DETECTADO en Fecha Autorización:")
                        print(f"   Antes: '{fecha_autorizacion}'")
                        print(f"   Ahora: '{fecha_autorizacion_nueva}'")
                    
                    if decreto_autorizacion != decreto_autorizacion_nuevo:
                        print(f"🔄 CAMBIO DETECTADO en Decreto Autorización:")
                        print(f"   Antes: '{decreto_autorizacion}'")
                        print(f"   Ahora: '{decreto_autorizacion_nuevo}'")
                    
                    if fecha_autorizacion == fecha_autorizacion_nueva and decreto_autorizacion == decreto_autorizacion_nuevo:
                        print(f"ℹ️ No se detectaron cambios en los campos de autorización")
                        print(f"💡 Esto puede indicar que:")
                        print(f"   • Los cambios en Drive no se están descargando")
                        print(f"   • El archivo local ya tiene los cambios")
                        print(f"   • Los cambios están en otros campos")
                
            except Exception as e:
                print(f"❌ Error en sincronización manual: {e}")
                import traceback
                traceback.print_exc()
        
        # Verificar archivos directamente
        print(f"\n📁 VERIFICANDO ARCHIVOS DIRECTAMENTE:")
        ruta_local = sistema.obtener_ruta_excel_año()
        ruta_drive = sistema.obtener_ruta_drive_año()
        
        print(f"   📄 Archivo local: {ruta_local}")
        print(f"   ☁️ Archivo Drive: {ruta_drive}")
        
        if os.path.exists(ruta_local) and os.path.exists(ruta_drive):
            timestamp_local = os.path.getmtime(ruta_local)
            timestamp_drive = os.path.getmtime(ruta_drive)
            
            fecha_local = datetime.fromtimestamp(timestamp_local)
            fecha_drive = datetime.fromtimestamp(timestamp_drive)
            
            print(f"   🕒 Última modificación local: {fecha_local}")
            print(f"   🕒 Última modificación Drive: {fecha_drive}")
            
            if timestamp_drive > timestamp_local:
                print(f"⚠️ PROBLEMA: Drive es más reciente pero cambios no se reflejaron")
                print(f"💡 SOLUCIÓN: Forzar copia desde Drive...")
                
                # Forzar copia directa
                import shutil
                try:
                    shutil.copy2(ruta_drive, ruta_local)
                    print(f"✅ Archivo copiado directamente desde Drive")
                    
                    # Recargar datos
                    sistema.cargar_datos_año()
                    sistema.actualizar_tabla()
                    
                    # Verificar cambios ahora
                    if sistema.datos_extraidos:
                        primer_registro_final = sistema.datos_extraidos[0]
                        fecha_autorizacion_final = primer_registro_final.get('FECHA_DE_DECRETO_AUTORIZACION', '')
                        decreto_autorizacion_final = primer_registro_final.get('DECRETO_ALCALDICIO_AUTORIZACION', '')
                        
                        print(f"\n👤 PRIMER REGISTRO DESPUÉS DE COPIA DIRECTA:")
                        print(f"   Fecha Autorización: '{fecha_autorizacion_final}'")
                        print(f"   Decreto Autorización: '{decreto_autorizacion_final}'")
                        
                        if fecha_autorizacion_final != fecha_autorizacion:
                            print(f"🎉 ¡CAMBIO AHORA VISIBLE!")
                        else:
                            print(f"🤔 Aún no se ven cambios - revisar Google Drive")
                    
                except Exception as e:
                    print(f"❌ Error copiando archivo: {e}")
            elif timestamp_local > timestamp_drive:
                print(f"ℹ️ Archivo local es más reciente que Drive")
            else:
                print(f"ℹ️ Archivos tienen el mismo timestamp")
        
    root.destroy()
    
    print(f"\n💡 RECOMENDACIONES:")
    print(f"   1. Asegúrate de GUARDAR el archivo en Google Drive después de hacer cambios")
    print(f"   2. Espera unos segundos para que Google Drive sincronice")
    print(f"   3. Usa el botón 'Actualizar Vista desde Drive' para sincronización manual")
    print(f"   4. Verifica que los cambios están en el archivo de Drive, no solo en tu vista web")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print(f"\n🔍 Prueba completada.")
