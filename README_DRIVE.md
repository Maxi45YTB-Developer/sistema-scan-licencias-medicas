# 🏥 Sistema de Escaneo de Licencias Médicas con Google Drive

Sistema automatizado para extraer información de decretos alcaldicios de licencias médicas y exportarlos a Excel con **sincronización en tiempo real con Google Drive**.

## ✨ Características Principales

### 📄 Procesamiento de Documentos
- **Conversión automática**: .doc → .docx usando LibreOffice
- **Extracción inteligente**: Datos desde tablas estructuradas de Word
- **OCR avanzado**: Procesamiento de imágenes con Tesseract
- **Batch processing**: Múltiples documentos simultáneamente

### 📊 Gestión de Datos
- **Excel por año**: Organización automática por años
- **Campos detectados**: RUT, Nombre, Grado, Escalafón, Fechas, Prestador, etc.
- **Validación automática**: Formato correcto de datos
- **Backup automático**: Antes de sobrescribir archivos

### ☁️ **NUEVO: Sincronización Google Drive**
- **Tiempo real**: Cambios instantáneos entre local y Drive
- **Colaboración**: Múltiples usuarios pueden editar Excel online
- **Auto-sync**: Sincronización automática cada 30 segundos
- **Links compartibles**: Acceso directo a archivos para edición
- **Backup automático**: Antes de sobrescribir con versiones remotas

## 🚀 Instalación Rápida

### 1. Dependencias del Sistema
```bash
verificar_instalacion.bat    # Verifica dependencias
instalar_libreoffice.bat     # Instala LibreOffice si es necesario
```

### 2. **Configurar Google Drive** (5 minutos)

#### Paso 1: Crear proyecto en Google Cloud Console
1. Ve a https://console.cloud.google.com/
2. Crea un nuevo proyecto
3. Habilita la **Google Drive API**

#### Paso 2: Crear credenciales
1. APIs y servicios → Credenciales
2. Crear credenciales → **ID de cliente OAuth 2.0**
3. Tipo: **Aplicación de escritorio**
4. **Descargar JSON** → renombrar a `credentials.json`
5. Colocar en carpeta del programa

#### Paso 3: Primera conexión
1. Ejecutar programa: `ejecutar.bat`
2. Clic en **"Conectar Drive"**
3. Autorizar en el navegador
4. ¡Listo! 🎉

## 🎯 Uso del Sistema

### Trabajo Local + Drive Sincronizado

```bash
# Ejecutar programa
ejecutar.bat
```

#### **Flujo Colaborativo**
1. **Procesar documentos** → Datos se guardan localmente
2. **Auto-subida a Drive** → Excel se sincroniza automáticamente  
3. **Compartir links** → Otros usuarios editan online
4. **Sync tiempo real** → Cambios aparecen al instante en el programa

#### **Botones nuevos en el programa:**
- 🔗 **Conectar Drive**: Primera configuración
- ⬆️ **Subir Excel a Drive**: Fuerza subida del año actual
- 🔄 **Sincronizar Ahora**: Descarga cambios remotos
- 📋 **Obtener Links**: Links para compartir archivos

## 📁 Estructura de Archivos

```
SistemaScanLic/
├── main.py                     # Programa principal
├── drive_sync.py              # 🆕 Módulo sincronización Drive
├── credentials.json           # 🆕 Credenciales Google (crear)
├── token.json                # 🆕 Token acceso (auto-generado)
├── DRIVE_SETUP.md           # 🆕 Instrucciones detalladas
├── ejecutar.bat              # Script ejecución
├── base_datos_excel/         # 📊 Excel sincronizados
│   ├── Licencias_Medicas_2024.xlsx ↔️ Google Drive
│   └── Licencias_Medicas_2025.xlsx ↔️ Google Drive
└── documentos_convertidos/   # Archivos procesados
```

## 💡 Características Avanzadas

### Campos Extraídos Automáticamente
- ✅ **RUT**: Formato con guión (12345678-9)
- ✅ **Nombre Completo**: Limpieza automática
- ✅ **Escalafón**: ADMINISTRATIVO, PROFESIONAL, etc.
- ✅ **Grado**: Sin decimales (6, no 6.0)
- ✅ **N° Licencia**: Identificador único
- ✅ **Fechas**: Desde/Hasta + cálculo días usados
- ✅ **Prestador**: FONASA, ISAPRE, etc.
- ✅ **Decreto**: Número limpio (62, no 62.0)
- ✅ **Tipo Enfermedad**: "Enfermedad Común" automático

### Sincronización Inteligente
- **Bidireccional**: Local ↔ Google Drive
- **Detección cambios**: Solo sincroniza archivos modificados
- **Backups automáticos**: Antes de sobrescribir
- **Multi-usuario**: Edición colaborativa sin conflictos
- **Tiempo real**: Cambios reflejados en segundos

## 🔧 Solución de Problemas

### Google Drive
| Problema | Solución |
|----------|----------|
| "credentials.json no encontrado" | Descargar desde Google Cloud Console |
| "Error autenticación" | Eliminar `token.json` y reconectar |
| "Sin conexión" | Verificar internet y firewall |

### Extracción Datos
| Problema | Solución |
|----------|----------|
| Datos no detectados | Verificar formato tabla Word |
| RUT incorrecto | Formato debe ser 12345678-9 |
| Decreto con .0 | Actualizar programa (ya corregido) |

## 🎉 Ejemplo de Uso Colaborativo

### Escenario: Equipo de 3 personas

**👨‍💼 Persona A** (Oficina Principal):
```
1. Procesa documentos nuevos
2. Datos se suben automáticamente a Drive
3. Comparte links con el equipo
```

**👩‍💼 Persona B** (Trabajo remoto):
```
1. Recibe link de Drive
2. Edita Excel online (corrige datos, agrega notas)
3. Cambios aparecen automáticamente en programa de A
```

**👨‍⚕️ Persona C** (Supervisor):
```
1. Accede a Excel compartido
2. Revisa y valida información
3. Agrega observaciones en tiempo real
```

### Resultado: **Colaboración perfecta sin conflictos** ✨

## 🚀 ¡Comenzar Ahora!

### Para usuarios existentes:
```bash
# 1. Actualizar dependencias
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib watchdog

# 2. Configurar Google Drive (seguir pasos arriba)

# 3. Ejecutar programa actualizado
ejecutar.bat
```

### Para nuevos usuarios:
1. Descargar proyecto completo
2. Seguir instalación paso a paso
3. Configurar Google Drive
4. ¡Empezar a procesar documentos con sync automático!

---

🎯 **El sistema ahora es 100% colaborativo con sincronización en tiempo real**

📊 **Tus datos están seguros en local Y en la nube**

⚡ **Productividad maximizada con trabajo en equipo**
