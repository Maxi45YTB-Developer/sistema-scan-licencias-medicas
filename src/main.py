#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Escaneo de Licencias Médicas - Punto de entrada principal
"""
import sys
import os
from pathlib import Path

# Agregar src al path para imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.gui.main_window import MainWindow
from src.utils.config import crear_directorios

def main():
    """Función principal del programa"""
    try:
        # Crear directorios necesarios
        crear_directorios()
        
        # Inicializar y ejecutar aplicación
        app = MainWindow()
        app.run()
        
    except Exception as e:
        print(f"Error iniciando aplicación: {e}")
        input("Presiona Enter para salir...")

if __name__ == "__main__":
    main()
