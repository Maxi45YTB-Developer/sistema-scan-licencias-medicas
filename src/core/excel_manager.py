#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gestor de archivos Excel para el sistema de licencias
"""
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment
from datetime import datetime
import os
from utils.config import EXCEL_CONFIG, obtener_ruta_excel

class ExcelManager:
    """Gestor de archivos Excel"""
    
    def __init__(self):
        self.columnas = EXCEL_CONFIG['columnas']
        self.sheet_name = EXCEL_CONFIG['sheet_name']
    
    def crear_archivo_excel(self, año, datos=None):
        """Crea un nuevo archivo Excel para el año especificado"""
        try:
            ruta_excel = obtener_ruta_excel(año)
            
            # Crear DataFrame con columnas definidas
            if datos is None:
                df = pd.DataFrame(columns=self.columnas)
            else:
                df = pd.DataFrame(datos, columns=self.columnas)
            
            # Guardar archivo Excel
            with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=self.sheet_name, index=False)
                
                # Formatear hoja
                worksheet = writer.sheets[self.sheet_name]
                self._formatear_hoja(worksheet)
            
            return True, f"Excel creado: {ruta_excel}"
            
        except Exception as e:
            return False, f"Error creando Excel: {e}"
    
    def cargar_datos_excel(self, año):
        """Carga datos desde archivo Excel"""
        try:
            ruta_excel = obtener_ruta_excel(año)
            
            if not os.path.exists(ruta_excel):
                return [], f"Archivo no existe: {ruta_excel}"
            
            # Intentar diferentes nombres de hoja
            nombres_hoja = [self.sheet_name, 'Sheet1', 'Hoja1']
            
            for nombre in nombres_hoja:
                try:
                    df = pd.read_excel(ruta_excel, sheet_name=nombre)
                    break
                except:
                    continue
            else:
                # Si no se encuentra ninguna hoja, usar la primera
                df = pd.read_excel(ruta_excel)
            
            # Convertir a lista de diccionarios
            datos = df.fillna('').to_dict('records')
            return datos, f"Cargados {len(datos)} registros"
            
        except Exception as e:
            return [], f"Error cargando Excel: {e}"
    
    def guardar_datos_excel(self, año, datos):
        """Guarda datos en archivo Excel"""
        try:
            ruta_excel = obtener_ruta_excel(año)
            
            # Crear DataFrame
            df = pd.DataFrame(datos)
            
            # Asegurar que tenemos todas las columnas
            for columna in self.columnas:
                if columna not in df.columns:
                    df[columna] = ''
            
            # Reordenar columnas
            df = df[self.columnas]
            
            # Formatear fechas
            df = self._formatear_fechas(df)
            
            # Guardar archivo
            with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=self.sheet_name, index=False)
                
                # Formatear hoja
                worksheet = writer.sheets[self.sheet_name]
                self._formatear_hoja(worksheet)
            
            return True, f"Guardados {len(datos)} registros en {ruta_excel}"
            
        except Exception as e:
            return False, f"Error guardando Excel: {e}"
    
    def agregar_registro(self, año, nuevo_registro):
        """Agrega un nuevo registro al archivo Excel"""
        try:
            # Cargar datos existentes
            datos_existentes, _ = self.cargar_datos_excel(año)
            
            # Agregar nuevo registro
            datos_existentes.append(nuevo_registro)
            
            # Guardar datos actualizados
            return self.guardar_datos_excel(año, datos_existentes)
            
        except Exception as e:
            return False, f"Error agregando registro: {e}"
    
    def _formatear_fechas(self, df):
        """Formatea las columnas de fecha"""
        columnas_fecha = [col for col in df.columns if 'FECHA' in col or col in ['Desde', 'Hasta']]
        
        for columna in columnas_fecha:
            if columna in df.columns:
                df[columna] = df[columna].apply(self._formato_fecha_simple)
        
        return df
    
    def _formato_fecha_simple(self, fecha):
        """Convierte fecha a formato simple DD/MM/YYYY"""
        if pd.isna(fecha) or fecha == '':
            return ''
        
        # Si ya es string con formato correcto, devolver tal como está
        if isinstance(fecha, str) and '/' in fecha:
            return fecha
        
        # Si es datetime, convertir a string
        if isinstance(fecha, (pd.Timestamp, datetime)):
            return fecha.strftime('%d/%m/%Y')
        
        return str(fecha)
    
    def _formatear_hoja(self, worksheet):
        """Aplica formato a la hoja Excel"""
        # Formato para encabezados
        header_font = Font(bold=True, size=11)
        header_alignment = Alignment(horizontal='center', vertical='center')
        
        # Aplicar formato a la primera fila (encabezados)
        for cell in worksheet[1]:
            cell.font = header_font
            cell.alignment = header_alignment
        
        # Ajustar ancho de columnas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            
            adjusted_width = min(max_length + 2, 20)  # Máximo 20 caracteres
            worksheet.column_dimensions[column_letter].width = adjusted_width
