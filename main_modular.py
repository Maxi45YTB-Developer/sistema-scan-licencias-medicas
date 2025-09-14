#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Escaneo de Licencias Médicas - Launcher Modular
"""
import sys
import os
from pathlib import Path

# Agregar src al path para imports
current_dir = Path(__file__).parent
src_dir = current_dir / 'src'
sys.path.insert(0, str(src_dir))

def main():
    """Función principal del programa"""
    try:
        print("🚀 Iniciando Sistema de Escaneo de Licencias (Versión Modular)...")
        
        # Importar y ejecutar aplicación modular
        from utils.config import crear_directorios
        from gui.main_window import MainWindow
        
        # Crear directorios necesarios
        crear_directorios()
        print("✅ Directorios creados")
        
        # Inicializar y ejecutar aplicación
        print("📱 Inicializando interfaz...")
        app = MainWindow()
        app.run()
        
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        print("\n🔧 Posibles soluciones:")
        print("1. Instalar dependencias: pip install -r requirements.txt")
        print("2. Verificar estructura de carpetas src/")
        input("\nPresiona Enter para salir...")
    except Exception as e:
        print(f"❌ Error iniciando aplicación: {e}")
        import traceback
        traceback.print_exc()
        input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()
