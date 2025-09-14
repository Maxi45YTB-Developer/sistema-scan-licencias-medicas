#!/usr/bin/env python3
"""
Script para detectar métodos duplicados en main.py que causan problemas
"""
import re

def detectar_metodos_duplicados():
    print("🔍 DETECTANDO MÉTODOS DUPLICADOS EN MAIN.PY")
    print("=" * 50)
    
    try:
        with open('main.py', 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        # Buscar todos los métodos
        patron_metodos = r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\('
        metodos = re.findall(patron_metodos, contenido)
        
        # Contar ocurrencias
        contador_metodos = {}
        for metodo in metodos:
            contador_metodos[metodo] = contador_metodos.get(metodo, 0) + 1
        
        # Identificar duplicados
        duplicados = {metodo: count for metodo, count in contador_metodos.items() if count > 1}
        
        if duplicados:
            print("❌ MÉTODOS DUPLICADOS ENCONTRADOS:")
            for metodo, count in duplicados.items():
                print(f"   • {metodo}(): {count} veces")
                
                # Mostrar líneas donde aparecen
                lineas = []
                for i, linea in enumerate(contenido.split('\n'), 1):
                    if f'def {metodo}(' in linea:
                        lineas.append(i)
                print(f"     Líneas: {lineas}")
            
            print(f"\n💡 MÉTODOS PROBLEMÁTICOS IDENTIFICADOS:")
            print("   Los métodos duplicados pueden causar:")
            print("   • Comportamiento impredecible")
            print("   • Métodos que no se ejecutan")
            print("   • Errores silenciosos")
            
            # Verificar métodos críticos para sincronización
            metodos_criticos = [
                'sincronizar_manual_desde_drive',
                'actualizar_tabla', 
                'cargar_datos_año',
                'obtener_ruta_excel_año',
                'obtener_ruta_drive_año'
            ]
            
            print(f"\n🎯 VERIFICACIÓN DE MÉTODOS CRÍTICOS:")
            for metodo in metodos_criticos:
                if metodo in duplicados:
                    print(f"   ❌ {metodo}(): DUPLICADO - PROBLEMÁTICO")
                else:
                    print(f"   ✅ {metodo}(): OK")
            
        else:
            print("✅ No se encontraron métodos duplicados")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    detectar_metodos_duplicados()
