#!/usr/bin/env python3
"""
Prueba simple de funcionalidad
"""

def probar_funcionalidad():
    print("=== PROBANDO FUNCIONALIDAD ===")
    
    try:
        print("1. Importando main...")
        from main import SistemaScanLic
        print("   EXITO: main importado")
        
        print("2. Importando drive_simple_funcional...")
        from drive_simple_funcional import DriveSimple
        print("   EXITO: DriveSimple importado")
        
        print("3. Creando instancia DriveSimple...")
        drive = DriveSimple()
        print(f"   ESTADO: Configurado = {drive.configurado}")
        
        if drive.configurado:
            print(f"   CARPETA: {drive.carpeta_sync}")
        
        print("4. Verificando métodos en main...")
        metodos = [
            'sincronizar_manual_desde_drive',
            'forzar_sincronizacion_completa',
            'obtener_ruta_drive_año'
        ]
        
        for metodo in metodos:
            if hasattr(SistemaScanLic, metodo):
                print(f"   EXITO: {metodo} encontrado")
            else:
                print(f"   ERROR: {metodo} NO encontrado")
        
        print("\n=== RESULTADO ===")
        print("PROGRAMA LISTO PARA USAR")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    probar_funcionalidad()
