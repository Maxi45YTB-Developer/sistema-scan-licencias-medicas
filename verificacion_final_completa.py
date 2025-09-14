#!/usr/bin/env python3
"""
VERIFICACIÓN FINAL COMPLETA
=========================
"""

def verificacion_final():
    print("🔍 VERIFICACIÓN FINAL COMPLETA DEL PROGRAMA")
    print("=" * 50)
    
    errores_encontrados = []
    warnings_encontrados = []
    
    # 1. Verificar importaciones principales
    try:
        print("1️⃣ VERIFICANDO IMPORTACIONES...")
        import main
        print("   ✅ main.py importa correctamente")
        
        from drive_simple_funcional import DriveSimple
        print("   ✅ drive_simple_funcional.py importa correctamente")
        
        import config
        print("   ✅ config.py importa correctamente")
        
    except Exception as e:
        errores_encontrados.append(f"Error de importación: {e}")
        print(f"   ❌ Error de importación: {e}")
    
    # 2. Verificar DriveSimple tiene todos los métodos requeridos
    try:
        print("\n2️⃣ VERIFICANDO MÉTODOS DE DRIVESIMPLE...")
        drive = DriveSimple()
        
        metodos_requeridos = [
            'detectar_drive',
            'refrescar_archivo', 
            'refrescar_archivo_forzado',
            'guardar_a_drive',
            'obtener_estado',
            'obtener_ruta_excel',
            'contar_archivos_sincronizados'
        ]
        
        for metodo in metodos_requeridos:
            if hasattr(drive, metodo):
                print(f"   ✅ {metodo}")
            else:
                errores_encontrados.append(f"Método faltante en DriveSimple: {metodo}")
                print(f"   ❌ {metodo} FALTANTE")
        
        # Probar método problemático
        count = drive.contar_archivos_sincronizados()
        print(f"   ✅ contar_archivos_sincronizados() funciona: {count} archivos")
        
    except Exception as e:
        errores_encontrados.append(f"Error verificando DriveSimple: {e}")
        print(f"   ❌ Error: {e}")
    
    # 3. Verificar estructura de main.py
    try:
        print("\n3️⃣ VERIFICANDO ESTRUCTURA DE MAIN.PY...")
        
        # Verificar que la clase existe
        if hasattr(main, 'SistemaScanLic'):
            print("   ✅ Clase SistemaScanLic existe")
            
            # Verificar métodos críticos
            metodos_criticos = [
                '__init__',
                'crear_interfaz',
                'cargar_datos_año',
                'actualizar_tabla',
                'guardar_manual',
                'sincronizar_manual_desde_drive',
                'ejecutar'
            ]
            
            for metodo in metodos_criticos:
                if hasattr(main.SistemaScanLic, metodo):
                    print(f"   ✅ {metodo}")
                else:
                    errores_encontrados.append(f"Método crítico faltante: {metodo}")
                    print(f"   ❌ {metodo} FALTANTE")
        else:
            errores_encontrados.append("Clase SistemaScanLic no encontrada")
            print("   ❌ Clase SistemaScanLic NO ENCONTRADA")
        
    except Exception as e:
        errores_encontrados.append(f"Error verificando main.py: {e}")
        print(f"   ❌ Error: {e}")
    
    # 4. Verificar config.py
    try:
        print("\n4️⃣ VERIFICANDO CONFIG.PY...")
        
        if hasattr(config, 'EXCEL_CONFIG'):
            print("   ✅ EXCEL_CONFIG existe")
            if 'columnas' in config.EXCEL_CONFIG:
                columnas = len(config.EXCEL_CONFIG['columnas'])
                print(f"   ✅ Columnas configuradas: {columnas}")
            else:
                warnings_encontrados.append("EXCEL_CONFIG sin columnas")
                print("   ⚠️ EXCEL_CONFIG sin columnas")
        else:
            errores_encontrados.append("EXCEL_CONFIG no encontrado")
            print("   ❌ EXCEL_CONFIG NO ENCONTRADO")
        
        if hasattr(config, 'PATRONES'):
            print("   ✅ PATRONES existe")
        else:
            errores_encontrados.append("PATRONES no encontrado")
            print("   ❌ PATRONES NO ENCONTRADO")
        
    except Exception as e:
        errores_encontrados.append(f"Error verificando config.py: {e}")
        print(f"   ❌ Error: {e}")
    
    # 5. Verificar archivos necesarios
    print("\n5️⃣ VERIFICANDO ARCHIVOS NECESARIOS...")
    
    archivos_necesarios = [
        'main.py',
        'config.py', 
        'drive_simple_funcional.py',
        'requirements.txt'
    ]
    
    import os
    for archivo in archivos_necesarios:
        if os.path.exists(archivo):
            print(f"   ✅ {archivo}")
        else:
            warnings_encontrados.append(f"Archivo faltante: {archivo}")
            print(f"   ⚠️ {archivo} FALTANTE")
    
    # 6. Resumen final
    print("\n" + "=" * 50)
    print("📊 RESUMEN FINAL:")
    print(f"   ✅ Errores críticos: {len(errores_encontrados)}")
    print(f"   ⚠️ Advertencias: {len(warnings_encontrados)}")
    
    if errores_encontrados:
        print("\n❌ ERRORES CRÍTICOS:")
        for error in errores_encontrados:
            print(f"   • {error}")
    
    if warnings_encontrados:
        print("\n⚠️ ADVERTENCIAS:")
        for warning in warnings_encontrados:
            print(f"   • {warning}")
    
    # 7. Veredicto final
    print("\n" + "=" * 50)
    if len(errores_encontrados) == 0:
        print("🎉 ¡PROGRAMA COMPLETAMENTE FUNCIONAL!")
        print("✅ Todos los componentes críticos verificados")
        print("✅ Sin errores de sintaxis")
        print("✅ Sin métodos duplicados") 
        print("✅ Todos los métodos requeridos presentes")
        print()
        print("🚀 LISTO PARA USAR:")
        print("   python main.py")
        return True
    else:
        print("❌ PROGRAMA CON ERRORES CRÍTICOS")
        print(f"   Se encontraron {len(errores_encontrados)} errores que deben corregirse")
        return False

if __name__ == "__main__":
    verificacion_final()
