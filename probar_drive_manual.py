#!/usr/bin/env python3
"""
PRUEBA MANUAL DEL BOTÓN
======================
"""

def probar_drive_simple():
    print("🔧 PROBANDO DRIVESIMPLE MANUALMENTE")
    print("=" * 40)
    
    try:
        from drive_simple_funcional import DriveSimple
        drive = DriveSimple()
        
        print(f"✅ DriveSimple creado")
        print(f"✅ Configurado: {drive.configurado}")
        
        if not drive.configurado:
            print("❌ Drive no configurado")
            return
        
        print(f"📁 Carpeta sync: {drive.carpeta_sync}")
        
        # Probar método forzado
        año = 2025
        archivo_local = f"Licencias_Medicas_{año}.xlsx"
        
        print(f"🔄 Probando refrescar_archivo_forzado...")
        print(f"📂 Archivo objetivo: {archivo_local}")
        
        if hasattr(drive, 'refrescar_archivo_forzado'):
            print("✅ Método refrescar_archivo_forzado disponible")
            
            exito, mensaje = drive.refrescar_archivo_forzado(año, archivo_local)
            print(f"📋 Resultado: {exito}")
            print(f"💬 Mensaje: {mensaje}")
            
            # Verificar si el archivo fue copiado
            import os
            if os.path.exists(archivo_local):
                tamaño = os.path.getsize(archivo_local)
                print(f"✅ Archivo local creado: {tamaño:,} bytes")
            else:
                print(f"❌ Archivo local NO fue creado")
        else:
            print("❌ Método refrescar_archivo_forzado NO disponible")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    probar_drive_simple()
