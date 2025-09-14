# 🧹 PLAN DE REORGANIZACIÓN COMPLETA - SistemaScanLic

## 📁 ESTRUCTURA MODULAR PROPUESTA

```
SistemaScanLic/
├── 📂 src/                    # Código fuente principal
│   ├── main.py               # Aplicación principal
│   ├── gui/                  # Interfaz gráfica
│   │   ├── __init__.py
│   │   ├── main_window.py    # Ventana principal
│   │   └── dialogs.py        # Diálogos auxiliares
│   ├── core/                 # Lógica de negocio
│   │   ├── __init__.py
│   │   ├── ocr_processor.py  # Procesamiento OCR
│   │   ├── excel_manager.py  # Gestión de Excel
│   │   └── document_parser.py # Análisis de documentos
│   ├── drive/                # Sincronización Drive
│   │   ├── __init__.py
│   │   ├── drive_manager.py  # Gestor principal
│   │   └── sync_service.py   # Servicio de sincronización
│   └── utils/                # Utilidades
│       ├── __init__.py
│       ├── config.py         # Configuración
│       └── helpers.py        # Funciones auxiliares
├── 📂 data/                   # Datos del programa
│   ├── excel/                # Archivos Excel
│   ├── temp/                 # Archivos temporales
│   └── docs/                 # Documentos procesados
├── 📂 scripts/               # Scripts de instalación
│   ├── install_dependencies.bat
│   ├── setup_drive.bat
│   └── run_program.bat
├── 📂 docs/                  # Documentación
│   ├── README.md
│   ├── SETUP.md
│   └── USER_GUIDE.md
├── requirements.txt          # Dependencias Python
└── config.json              # Configuración principal
```

## 🗑️ ARCHIVOS A ELIMINAR

### Tests y Debug (50+ archivos):
- Todos los test_*.py
- Todos los debug_*.py
- Todos los aplicar_*.py
- Todos los crear_*.py
- Todos los verificar_*.py
- monitor_sync.py, solucion_*.py, etc.

### Backups y versiones antiguas:
- main_backup.py, main_fixed.py, main_simple_funcional.py
- main.py.backup_*
- Todos los archivos SOLUCION_*.md, MEJORAS_*.md

### Documentación duplicada:
- 20+ archivos .md duplicados
- Mantener solo: README.md, SETUP.md, USER_GUIDE.md

### Archivos de configuración obsoletos:
- drive_config.json, drive_local_config.txt
- credentials_example.json
- Mantener solo: config.json, credentials.json

## ✅ ARCHIVOS A MANTENER Y REORGANIZAR

### Código principal:
- main.py → src/main.py (refactorizado)
- config.py → src/utils/config.py
- drive_local.py → src/drive/drive_manager.py
- drive_simple_funcional.py → src/drive/sync_service.py

### Scripts útiles:
- ejecutar.bat → scripts/run_program.bat
- instalar_drive_desktop.bat → scripts/setup_drive.bat
- instalar_libreoffice.bat → scripts/install_dependencies.bat

### Datos:
- base_datos_excel/ → data/excel/
- documentos_convertidos/ → data/docs/
- imagenes_extraidas/ → data/temp/

## 🎯 BENEFICIOS DE LA REORGANIZACIÓN

✅ **Código modular** separado por responsabilidades
✅ **Fácil mantenimiento** con estructura clara
✅ **Imports limpios** siguiendo convenciones Python
✅ **Documentación consolidada** en un solo lugar
✅ **Scripts organizados** para instalación y ejecución
✅ **Eliminación de 80+ archivos** innecesarios
