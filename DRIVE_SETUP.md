# Configuración de Google Drive API

## Pasos para configurar la sincronización con Google Drive:

### 1. Crear proyecto en Google Cloud Console
1. Ve a https://console.cloud.google.com/
2. Crea un nuevo proyecto o selecciona uno existente
3. Habilita la Google Drive API:
   - Ve a "APIs y servicios" > "Biblioteca"
   - Busca "Google Drive API"
   - Haz clic en "Habilitar"

### 2. Crear credenciales
1. Ve a "APIs y servicios" > "Credenciales"
2. Haz clic en "Crear credenciales" > "ID de cliente de OAuth 2.0"
3. Selecciona "Aplicación de escritorio"
4. Dale un nombre (ej: "SistemaScanLic")
5. Descarga el archivo JSON de credenciales
6. Renómbralo a `credentials.json` y ponlo en la carpeta del programa

### 3. Configurar permisos
- El archivo `credentials.json` debe estar en la misma carpeta que `main.py`
- La primera vez que uses Drive, se abrirá un navegador para autorizar
- Acepta todos los permisos solicitados

### 4. Características incluidas:
- ✅ Sincronización automática cada 30 segundos
- ✅ Subida automática cuando modificas archivos localmente
- ✅ Descarga automática cuando alguien modifica en Drive
- ✅ Links de compartir para cada archivo Excel
- ✅ Carpeta dedicada en Drive: "SistemaScanLic_Excel"
- ✅ Backup automático antes de sobrescribir archivos
- ✅ Permisos de edición para cualquier persona con el link

### 5. Uso:
1. Configura las credenciales (pasos 1-3)
2. En el programa, haz clic en "Conectar Drive" 
3. Los archivos Excel se sincronizan automáticamente
4. Comparte los links con otros usuarios
5. Los cambios se reflejan en tiempo real

### 6. Seguridad:
- Solo archivos .xlsx son sincronizados
- Los backups locales se crean automáticamente
- Las credenciales se almacenan de forma segura
- Token de acceso se renueva automáticamente
