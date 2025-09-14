#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de sincronización con Google Drive
Permite subir, descargar y sincronizar archivos Excel en tiempo real
"""
import os
import io
import json
import time
import threading
from datetime import datetime
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Scopes necesarios para Google Drive
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class DriveSync:
    def __init__(self, carpeta_excel, callback_actualizacion=None):
        """
        Inicializa el sincronizador de Google Drive
        
        Args:
            carpeta_excel: Ruta de la carpeta local de Excel
            callback_actualizacion: Función a llamar cuando se detecten cambios
        """
        self.carpeta_excel = carpeta_excel
        self.callback_actualizacion = callback_actualizacion
        self.service = None
        self.carpeta_drive_id = None
        self.archivos_drive = {}  # {nombre_archivo: file_id}
        self.observador = None
        self.sincronizando = False
        self.conectado = False
        
        # Archivos de configuración
        self.credentials_file = os.path.join(os.getcwd(), 'credentials.json')
        self.token_file = os.path.join(os.getcwd(), 'token.json')
        self.config_file = os.path.join(os.getcwd(), 'drive_config.json')
        
    def autenticar(self):
        """Autentica con Google Drive"""
        creds = None
        
        # Cargar token existente
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # Si no hay credenciales válidas, obtener nuevas
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    return False, "Archivo credentials.json no encontrado"
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Guardar las credenciales para la próxima ejecución
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('drive', 'v3', credentials=creds)
            self.conectado = True
            return True, "Conectado a Google Drive exitosamente"
        except Exception as e:
            return False, f"Error conectando a Google Drive: {e}"
    
    def crear_carpeta_drive(self, nombre_carpeta="SistemaScanLic_Excel"):
        """Crea o encuentra la carpeta en Google Drive"""
        try:
            # Buscar si la carpeta ya existe
            results = self.service.files().list(
                q=f"name='{nombre_carpeta}' and mimeType='application/vnd.google-apps.folder'",
                pageSize=10,
                fields="nextPageToken, files(id, name, webViewLink)"
            ).execute()
            
            items = results.get('files', [])
            
            if items:
                # Carpeta ya existe
                self.carpeta_drive_id = items[0]['id']
                link_carpeta = items[0].get('webViewLink', '')
                
                # Guardar información de la carpeta
                self.guardar_info_carpeta(nombre_carpeta, self.carpeta_drive_id, link_carpeta)
                
                return True, f"Carpeta '{nombre_carpeta}' encontrada en Drive\nLink: {link_carpeta}"
            else:
                # Crear nueva carpeta
                folder_metadata = {
                    'name': nombre_carpeta,
                    'mimeType': 'application/vnd.google-apps.folder'
                }
                
                folder = self.service.files().create(
                    body=folder_metadata,
                    fields='id, webViewLink'
                ).execute()
                
                self.carpeta_drive_id = folder.get('id')
                link_carpeta = folder.get('webViewLink', '')
                
                # Hacer la carpeta compartible con permisos de edición
                permission = {
                    'type': 'anyone',
                    'role': 'writer'
                }
                self.service.permissions().create(
                    fileId=self.carpeta_drive_id,
                    body=permission
                ).execute()
                
                # Guardar información de la carpeta
                self.guardar_info_carpeta(nombre_carpeta, self.carpeta_drive_id, link_carpeta)
                
                return True, f"Carpeta '{nombre_carpeta}' creada en Drive\nLink: {link_carpeta}"
                
        except Exception as e:
            return False, f"Error creando carpeta en Drive: {e}"

    def guardar_info_carpeta(self, nombre, carpeta_id, link):
        """Guarda la información de la carpeta en un archivo de configuración"""
        config = {
            'nombre_carpeta': nombre,
            'carpeta_id': carpeta_id,
            'link_carpeta': link,
            'fecha_creacion': datetime.now().isoformat()
        }
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")

    def obtener_link_carpeta(self):
        """Obtiene el link de la carpeta de Drive"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('link_carpeta', '')
        except:
            pass
        
        # Si no hay config, obtener el link directamente
        if self.carpeta_drive_id and self.service:
            try:
                folder = self.service.files().get(
                    fileId=self.carpeta_drive_id,
                    fields='webViewLink'
                ).execute()
                return folder.get('webViewLink', '')
            except:
                pass
        
        return ""

    def compartir_con_usuario(self, email_usuario, rol='writer'):
        """Comparte la carpeta con un usuario específico"""
        if not self.conectado or not self.carpeta_drive_id:
            return False, "No conectado a Drive o carpeta no configurada"
        
        try:
            permission = {
                'type': 'user',
                'role': rol,
                'emailAddress': email_usuario
            }
            
            self.service.permissions().create(
                fileId=self.carpeta_drive_id,
                body=permission,
                sendNotificationEmail=True
            ).execute()
            
            return True, f"Carpeta compartida con {email_usuario} (rol: {rol})"
            
        except Exception as e:
            return False, f"Error compartiendo carpeta: {e}"
    
    def subir_archivo(self, ruta_archivo_local):
        """Sube un archivo Excel a Google Drive"""
        if not self.conectado or not self.carpeta_drive_id:
            return False, "No conectado a Drive o carpeta no configurada"
        
        try:
            nombre_archivo = os.path.basename(ruta_archivo_local)
            
            # Verificar si el archivo ya existe en Drive
            archivo_id = self.archivos_drive.get(nombre_archivo)
            
            media = MediaFileUpload(
                ruta_archivo_local,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            
            if archivo_id:
                # Actualizar archivo existente
                file = self.service.files().update(
                    fileId=archivo_id,
                    media_body=media
                ).execute()
                return True, f"Archivo '{nombre_archivo}' actualizado en Drive"
            else:
                # Crear nuevo archivo
                file_metadata = {
                    'name': nombre_archivo,
                    'parents': [self.carpeta_drive_id]
                }
                
                file = self.service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id'
                ).execute()
                
                # Hacer el archivo editable
                permission = {
                    'type': 'anyone',
                    'role': 'writer'
                }
                self.service.permissions().create(
                    fileId=file.get('id'),
                    body=permission
                ).execute()
                
                self.archivos_drive[nombre_archivo] = file.get('id')
                return True, f"Archivo '{nombre_archivo}' subido a Drive"
                
        except Exception as e:
            return False, f"Error subiendo archivo: {e}"
    
    def descargar_archivo(self, nombre_archivo, ruta_destino):
        """Descarga un archivo desde Google Drive"""
        if not self.conectado:
            return False, "No conectado a Drive"
        
        try:
            archivo_id = self.archivos_drive.get(nombre_archivo)
            if not archivo_id:
                return False, f"Archivo '{nombre_archivo}' no encontrado en Drive"
            
            request = self.service.files().get_media(fileId=archivo_id)
            fh = io.BytesIO()
            downloader = MediaIoBaseDownload(fh, request)
            
            done = False
            while done is False:
                status, done = downloader.next_chunk()
            
            # Escribir el archivo
            with open(ruta_destino, 'wb') as f:
                f.write(fh.getvalue())
            
            return True, f"Archivo '{nombre_archivo}' descargado"
            
        except Exception as e:
            return False, f"Error descargando archivo: {e}"
    
    def listar_archivos_drive(self):
        """Lista todos los archivos Excel en la carpeta de Drive"""
        if not self.conectado or not self.carpeta_drive_id:
            return False, "No conectado a Drive o carpeta no configurada"
        
        try:
            results = self.service.files().list(
                q=f"'{self.carpeta_drive_id}' in parents and name contains '.xlsx'",
                pageSize=50,
                fields="nextPageToken, files(id, name, modifiedTime)"
            ).execute()
            
            items = results.get('files', [])
            self.archivos_drive = {item['name']: item['id'] for item in items}
            
            return True, items
            
        except Exception as e:
            return False, f"Error listando archivos: {e}"
    
    def verificar_cambios_drive(self):
        """Verifica si hay cambios en los archivos de Drive"""
        if not self.conectado:
            return []
        
        archivos_modificados = []
        
        try:
            for nombre_archivo, archivo_id in self.archivos_drive.items():
                # Obtener metadatos del archivo
                file_metadata = self.service.files().get(
                    fileId=archivo_id,
                    fields='modifiedTime'
                ).execute()
                
                tiempo_modificacion_drive = file_metadata.get('modifiedTime')
                ruta_local = os.path.join(self.carpeta_excel, nombre_archivo)
                
                # Comparar con archivo local
                if os.path.exists(ruta_local):
                    tiempo_local = datetime.fromtimestamp(os.path.getmtime(ruta_local))
                    tiempo_drive = datetime.fromisoformat(tiempo_modificacion_drive.replace('Z', '+00:00'))
                    
                    # Si el archivo de Drive es más reciente
                    if tiempo_drive.replace(tzinfo=None) > tiempo_local:
                        archivos_modificados.append(nombre_archivo)
                else:
                    # Archivo no existe localmente
                    archivos_modificados.append(nombre_archivo)
            
            return archivos_modificados
            
        except Exception as e:
            print(f"Error verificando cambios en Drive: {e}")
            return []
    
    def sincronizar_desde_drive(self):
        """Sincroniza archivos desde Drive hacia local"""
        archivos_modificados = self.verificar_cambios_drive()
        
        for nombre_archivo in archivos_modificados:
            ruta_local = os.path.join(self.carpeta_excel, nombre_archivo)
            
            # Hacer backup del archivo local si existe
            if os.path.exists(ruta_local):
                backup_path = f"{ruta_local}.backup_{int(time.time())}"
                os.rename(ruta_local, backup_path)
            
            # Descargar desde Drive
            exito, mensaje = self.descargar_archivo(nombre_archivo, ruta_local)
            
            if exito and self.callback_actualizacion:
                # Notificar al programa principal
                self.callback_actualizacion(nombre_archivo)
    
    def iniciar_sincronizacion_automatica(self, intervalo=30):
        """Inicia la sincronización automática en segundo plano"""
        def sincronizar_periodicamente():
            while self.sincronizando:
                try:
                    self.sincronizar_desde_drive()
                    time.sleep(intervalo)
                except Exception as e:
                    print(f"Error en sincronización automática: {e}")
                    time.sleep(intervalo)
        
        if not self.sincronizando:
            self.sincronizando = True
            thread = threading.Thread(target=sincronizar_periodicamente, daemon=True)
            thread.start()
    
    def detener_sincronizacion(self):
        """Detiene la sincronización automática"""
        self.sincronizando = False
        if self.observador:
            self.observador.stop()
            self.observador.join()
    
    def obtener_link_compartir(self, nombre_archivo):
        """Obtiene el link para compartir un archivo"""
        if not self.conectado:
            return None
        
        try:
            archivo_id = self.archivos_drive.get(nombre_archivo)
            if not archivo_id:
                return None
            
            # Obtener el link de visualización
            file_metadata = self.service.files().get(
                fileId=archivo_id,
                fields='webViewLink'
            ).execute()
            
            return file_metadata.get('webViewLink')
            
        except Exception as e:
            print(f"Error obteniendo link: {e}")
            return None

    def obtener_todos_los_links(self):
        """Obtiene todos los links de los archivos Excel"""
        links = {}
        
        # Link de la carpeta principal
        link_carpeta = self.obtener_link_carpeta()
        if link_carpeta:
            links['CARPETA_PRINCIPAL'] = link_carpeta
        
        # Links de archivos individuales
        for nombre_archivo in self.archivos_drive.keys():
            link = self.obtener_link_compartir(nombre_archivo)
            if link:
                links[nombre_archivo] = link
        
        return links

    def obtener_estado_conexion(self):
        """Obtiene el estado actual de la conexión y carpeta"""
        estado = {
            'conectado': self.conectado,
            'carpeta_id': self.carpeta_drive_id,
            'link_carpeta': self.obtener_link_carpeta(),
            'archivos_sincronizados': len(self.archivos_drive),
            'sincronizacion_activa': self.sincronizando
        }
        return estado
        
        try:
            archivo_id = self.archivos_drive.get(nombre_archivo)
            if not archivo_id:
                return None
            
            # Obtener el link de sharing
            file_metadata = self.service.files().get(
                fileId=archivo_id,
                fields='webViewLink'
            ).execute()
            
            return file_metadata.get('webViewLink')
            
        except Exception as e:
            print(f"Error obteniendo link: {e}")
            return None
    
    def guardar_configuracion(self):
        """Guarda la configuración actual"""
        config = {
            'carpeta_drive_id': self.carpeta_drive_id,
            'archivos_drive': self.archivos_drive,
            'conectado': self.conectado
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def cargar_configuracion(self):
        """Carga la configuración guardada"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                
                self.carpeta_drive_id = config.get('carpeta_drive_id')
                self.archivos_drive = config.get('archivos_drive', {})
                
                return True
            except Exception as e:
                print(f"Error cargando configuración: {e}")
                return False
        return False

class FileChangeHandler(FileSystemEventHandler):
    """Manejador de cambios en archivos locales"""
    
    def __init__(self, drive_sync):
        self.drive_sync = drive_sync
        self.ultimo_cambio = {}
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if event.src_path.endswith('.xlsx'):
            # Evitar subidas múltiples del mismo archivo
            ahora = time.time()
            if (event.src_path not in self.ultimo_cambio or 
                ahora - self.ultimo_cambio[event.src_path] > 5):
                
                self.ultimo_cambio[event.src_path] = ahora
                
                # Subir archivo modificado
                threading.Thread(
                    target=self.drive_sync.subir_archivo,
                    args=(event.src_path,),
                    daemon=True
                ).start()
