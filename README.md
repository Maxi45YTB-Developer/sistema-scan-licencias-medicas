# Sistema de Escaneo de Licencias Médicas 🏥

Un sistema integral para el procesamiento automático de decretos alcaldicios y licencias médicas, con extracción de datos mediante OCR y sincronización en tiempo real con Google Drive.

## 📋 Descripción

Este sistema automatiza el proceso de escaneo y análisis de documentos de licencias médicas, extrayendo información clave y organizándola en una base de datos Excel. Incluye funcionalidades avanzadas de sincronización con Google Drive y una interfaz gráfica intuitiva.

## ✨ Características Principales

- **🔍 Reconocimiento OCR**: Extracción automática de texto de documentos PDF e imágenes
- **📊 Gestión de Datos**: Organización automática en Excel con validación de datos
- **☁️ Sincronización Drive**: Integración completa con Google Drive para colaboración
- **🖥️ Interfaz Gráfica**: Aplicación de escritorio fácil de usar
- **📄 Múltiples Formatos**: Soporte para PDF, DOC, DOCX, imágenes (JPG, PNG, etc.)
- **⚡ Tiempo Real**: Monitoreo y sincronización automática de cambios
- **🔐 Seguridad**: Manejo seguro de credenciales y datos sensibles
- **Interfaz gráfica amigable**: Fácil de usar con ventanas intuitivas
- **Conversión de documentos**: Convierte .doc a .docx automáticamente
## 🚀 Características Técnicas

### Procesamiento de Documentos
- Extracción automática de datos de decretos alcaldicios
- Reconocimiento de patrones específicos (RUT, fechas, nombres, etc.)
- Conversión automática de documentos Word a PDF
- Procesamiento por lotes de múltiples archivos

### Base de Datos
- Gestión automática de archivo Excel
- Validación de datos y detección de duplicados
- Campos específicos para licencias médicas:
  - RUT y datos personales
  - Información médica (prestador, diagnóstico)
  - Decretos alcaldicios (autorización, rechazo, etc.)
  - Fechas y períodos de licencia

### Sincronización Google Drive
- Detección automática de carpeta Drive
- Sincronización bidireccional en tiempo real
- Sistema de backups automáticos
- Control de versiones y conflictos
- Monitoreo de colaboradores activos

## 📦 Instalación

### Prerrequisitos
- Python 3.8 o superior
- Tesseract OCR
- LibreOffice (opcional, para conversión de documentos)
- Conexión a internet (para Google Drive)

### Instalación Automática

1. **Clonar el repositorio:**
```bash
git clone https://github.com/tu-usuario/SistemaScanLic.git
cd SistemaScanLic
```

2. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

3. **Configurar Tesseract OCR:**
   - Descargar desde: https://github.com/tesseract-ocr/tesseract
   - Instalar en la ruta por defecto o configurar manualmente

### Configuración Google Drive (Opcional)

1. **Crear proyecto en Google Cloud Console**
2. **Habilitar Google Drive API**
3. **Descargar credenciales como `credentials.json`**
4. **Colocar el archivo en la carpeta raíz del proyecto**

## 🎯 Uso

### Ejecución Básica

**Método 1 - Archivo Batch (Windows):**
```bash
# Hacer doble clic en:
ejecutar.bat
```

**Método 2 - Python directo:**
```bash
python main.py
```

### Flujo de Trabajo

1. **Iniciar la aplicación**
2. **Cargar documentos** (PDF, imágenes, Word)
3. **Procesar automáticamente** con OCR
4. **Revisar y validar** datos extraídos
5. **Guardar** en Excel con sincronización automática
6. **Monitorear cambios** en tiempo real

## Sistema de Archivos Excel por Año

### **Guardado Automático**
- Cada vez que procesas documentos, los datos se guardan automáticamente
- No hay botón "Exportar", el Excel se actualiza en tiempo real
- Los archivos se nombran como: `Licencias_Medicas_2024.xlsx`, `Licencias_Medicas_2025.xlsx`, etc.

### **Organización por Años**
```
base_datos_excel/
├── Licencias_Medicas_2024.xlsx
├── Licencias_Medicas_2025.xlsx
└── Licencias_Medicas_2026.xlsx
```

### **Cambio de Año**
- Selector de año en la esquina superior derecha
- Al cambiar año, se guardan automáticamente los datos del año actual
- Se cargan automáticamente los datos del nuevo año seleccionado
- Cada año mantiene su propia base de datos independiente

## Cómo usar el programa

### **1. Iniciar el programa**
```bash
ejecutar.bat
```

### **2. Interfaz Principal**

La aplicación incluye:
- **Panel de carga**: Arrastrar y soltar archivos
- **Vista previa**: Visualización de documentos e imágenes
- **Tabla de datos**: Edición y validación de información extraída
- **Panel de sincronización**: Estado de Google Drive
- **Barra de progreso**: Seguimiento de procesamiento

## 📁 Estructura del Proyecto

```
SistemaScanLic/
├── main.py                 # Aplicación principal
├── config.py              # Configuraciones y patrones OCR
├── drive_sync.py          # Sincronización Google Drive API
├── drive_simple_funcional.py  # Drive Simple (alternativa)
├── requirements.txt       # Dependencias Python
├── ejecutar.bat          # Launcher Windows
├── .gitignore            # Archivos excluidos
├── README.md             # Este archivo
├── credentials_example.json  # Ejemplo de credenciales
└── [carpetas de trabajo] # Se crean automáticamente
    ├── base_datos_excel/     # Archivos Excel
    ├── documentos_convertidos/  # PDFs convertidos
    ├── imagenes_extraidas/      # Imágenes procesadas
    └── temp/                    # Archivos temporales
```

## ⚙️ Configuración

### Patrones OCR (config.py)
El sistema incluye patrones predefinidos para:
- RUT chileno
- Fechas (múltiples formatos)
- Nombres y apellidos
- Números de decreto
- Prestadores médicos

### Configuración Excel
- Columnas automáticas para licencias médicas
- Validación de tipos de datos
- Formato de fechas estándar
- Control de duplicados

## 🔧 Solución de Problemas

### Problemas Comunes

**1. Error de Tesseract:**
```bash
# Verificar instalación
tesseract --version
```

**2. Error de permisos Google Drive:**
- Verificar `credentials.json`
- Reautorizar aplicación
- Revisar permisos de carpeta

**3. Error de dependencias:**
```bash
pip install --upgrade -r requirements.txt
```

### Logs y Debug

El sistema genera logs detallados para:
- Procesamiento OCR
- Sincronización Drive
- Errores de validación
- Estado de conexiones

## 🤝 Contribuir

1. Fork del proyecto
2. Crear rama para feature (`git checkout -b feature/AmazingFeature`)
3. Commit cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 🆘 Soporte

Para problemas o sugerencias:
- Abrir un Issue en GitHub
- Revisar la documentación técnica
- Consultar logs de error

## 🔄 Actualizaciones

### Versión Actual: 2.0
- Sincronización en tiempo real
- Interfaz mejorada
- Mejor manejo de errores
- Soporte para múltiples formatos

### Próximas Características
- [ ] API REST para integración
- [ ] Móvil responsive
- [ ] ML para mejora de OCR
- [ ] Dashboard de estadísticas

---

**Desarrollado para optimizar el procesamiento de licencias médicas y decretos alcaldicios** 🏥✨

### **2. Seleccionar año de trabajo**
- En la esquina superior derecha, verás el año actual
- Para cambiar año: modifica el número y haz clic en "Cambiar Año"
- El programa carga automáticamente los datos de ese año

### **3. Procesar documentos**
**Opción A - Documentos Word:**
- "Procesar Documentos Word" → Selecciona .doc o .docx
- Se procesan automáticamente y se guardan en el Excel del año actual

**Opción B - Conversión previa:**
- "Convertir .doc a .docx" → Convierte archivos antiguos
- Luego "Procesar Documentos Word"

**Opción C - Imágenes individuales:**
- "Seleccionar Imagen" → "Procesar Imagen"

### **4. Acceder a los datos**
- **"Abrir Excel Actual"**: Abre el Excel del año seleccionado
- **"Abrir Excel"**: (botón junto al selector de año) Mismo efecto
- **"Ver Carpeta Excel"**: Abre la carpeta con todos los archivos Excel

## Interfaz del Programa

### **Barra superior:**
- **Título del programa** + **Selector de año** + **Botones de Excel**

### **Primera fila de botones (Documentos Word):**
- **Convertir .doc a .docx**: Conversión masiva de archivos antiguos
- **Procesar Documentos Word**: Proceso principal para .doc/.docx
- **Ver Carpeta Convertidos**: Documentos convertidos
- **Ver Carpeta Excel**: Archivos Excel por año

### **Segunda fila de botones (Procesamiento):**
- **Seleccionar Imagen**: Para imágenes individuales
- **Procesar Imagen**: Procesa la imagen seleccionada
- **Ver Datos Debug**: Muestra datos extraídos para verificación
- **Abrir Excel Actual**: Abre el Excel del año seleccionado
- **Limpiar Datos**: Borra todos los datos del año actual

## Datos que extrae

- RUT del funcionario
- Nombre y apellidos
- Escalafón (Administrativo, Profesional, etc.)
- Grado
- Tipo de enfermedad
- Prestador (FONASA, ISAPRE, etc.)
- Número de licencia
- Fechas (desde/hasta)
- Número de decreto alcaldicio
- Fecha del decreto
- **Archivo fuente** (qué documento originó cada registro)

## Estructura del Proyecto

```
SistemaScanLic/
├── main.py                      # Programa principal
├── ejecutar.bat                 # Ejecutar programa
├── base_datos_excel/           # Excel por año (SE CREA AUTOMÁTICAMENTE)
│   ├── Licencias_Medicas_2024.xlsx
│   ├── Licencias_Medicas_2025.xlsx
│   └── ...
├── documentos_convertidos/      # Archivos .docx convertidos
├── imagenes_extraidas/         # Imágenes extraídas de Word
├── temp/                       # Archivos temporales
└── README.md                   # Esta documentación
```

## Flujo de trabajo recomendado

### **Trabajo diario:**
1. **Ejecutar programa** → `ejecutar.bat`
2. **Verificar año** → Asegurar que estás en el año correcto
3. **Procesar documentos** → "Procesar Documentos Word"
4. **Verificar datos** → Los datos aparecen automáticamente en la tabla
5. **Acceder a Excel** → "Abrir Excel Actual" cuando necesites el archivo

### **Cambio de año:**
1. **Cambiar año** → Usar selector de año + "Cambiar Año"
2. **Confirmar cambio** → Los datos del año anterior se guardan automáticamente
3. **Trabajar normalmente** → El año nuevo carga sus propios datos

### **Revisión de años anteriores:**
1. **Cambiar a año anterior** → Selector de año
2. **Ver datos** → Se cargan automáticamente
3. **Abrir Excel** → "Abrir Excel Actual"
4. **Volver al año actual** → Cambiar año nuevamente

## Ventajas del Sistema

### **Sin pérdida de datos:**
- ✅ Guardado automático constante
- ✅ Cada año tiene su archivo independiente
- ✅ No hay riesgo de sobrescribir datos de otros años

### **Facilidad de uso:**
- ✅ No necesitas recordar exportar manualmente
- ✅ Cambio rápido entre años
- ✅ Acceso directo a los archivos Excel

### **Organización:**
- ✅ Un archivo Excel por año
- ✅ Nombres de archivo consistentes
- ✅ Carpeta dedicada para todos los Excel

## Requisitos del Sistema

### Software necesario:
1. **Python 3.7 o superior**
2. **Tesseract OCR** (https://github.com/UB-Mannheim/tesseract/wiki)
3. **LibreOffice** (https://www.libreoffice.org/)

### Instalación verificada:
- Ejecuta `verificar_instalacion.bat` para verificar que todo esté instalado

## Solución de problemas

### **No se guardan los datos:**
- Verifica que tengas permisos de escritura en la carpeta
- Revisa que no tengas el Excel abierto en otra aplicación

### **No aparecen datos de años anteriores:**
- Asegúrate de cambiar al año correcto
- Verifica que existe el archivo Excel para ese año en `base_datos_excel/`

### **Error al cambiar año:**
- Cierra el Excel si lo tienes abierto
- Reinicia el programa si es necesario

### **Datos duplicados:**
- Usa "Ver Datos Debug" para verificar qué se está extrayendo
- Limpia datos duplicados manualmente en Excel si es necesario

## Estructura del archivo Excel

Cada archivo `Licencias_Medicas_YYYY.xlsx` contiene:
- **ARCHIVO_FUENTE**
- **RUT**
- **NOMBRE_APELLIDOS**
- **ESCALAFON**
- **GRADO**
- **TIPO_DE_ENFERMEDAD**
- **PRESTADOR**
- **N_De_Licencia**
- **Desde**
- **Hasta**
- **DECRETO_ALCALDICIO**
- **FECHA_DE_DECRETO**

El sistema está diseñado para ser tu base de datos permanente de licencias médicas, organizada automáticamente por años y siempre actualizada.
