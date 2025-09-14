"""
Script de diagnóstico para rastrear el bug de datos incompletos en Excel
"""
import os
import pandas as pd
from config import EXCEL_CONFIG

def diagnosticar_bug_excel():
    """Diagnostica por qué los datos no se guardan completos en Excel"""
    print("🔍 DIAGNÓSTICANDO BUG DE DATOS INCOMPLETOS EN EXCEL")
    print("=" * 60)
    
    # 1. Verificar si hay archivos Excel recientes
    base_datos_path = r"base_datos_excel"
    if os.path.exists(base_datos_path):
        archivos_excel = [f for f in os.listdir(base_datos_path) if f.endswith('.xlsx')]
        print(f"📁 Archivos Excel encontrados: {len(archivos_excel)}")
        for archivo in archivos_excel:
            ruta_completa = os.path.join(base_datos_path, archivo)
            size = os.path.getsize(ruta_completa)
            mtime = os.path.getmtime(ruta_completa)
            from datetime import datetime
            fecha_mod = datetime.fromtimestamp(mtime).strftime('%d/%m/%Y %H:%M:%S')
            print(f"   - {archivo}: {size} bytes, modificado: {fecha_mod}")
    else:
        print("❌ No se encontró carpeta base_datos_excel")
        return
    
    # 2. Leer el Excel más reciente y analizar su contenido
    if archivos_excel:
        archivo_mas_reciente = max(archivos_excel, key=lambda x: os.path.getmtime(os.path.join(base_datos_path, x)))
        ruta_excel = os.path.join(base_datos_path, archivo_mas_reciente)
        
        print(f"\n📊 ANALIZANDO: {archivo_mas_reciente}")
        print("-" * 40)
        
        try:
            df = pd.read_excel(ruta_excel, sheet_name='Licencias_Medicas')
            
            print(f"📋 Filas en Excel: {len(df)}")
            print(f"📋 Columnas en Excel: {len(df.columns)}")
            print(f"📋 Columnas: {list(df.columns)}")
            
            # Analizar cada fila para ver qué campos están vacíos
            print(f"\n🔍 ANÁLISIS DE DATOS POR FILA:")
            for idx, row in df.iterrows():
                print(f"\n--- FILA {idx + 1} ---")
                campos_vacios = []
                campos_llenos = []
                
                for col in df.columns:
                    valor = row[col]
                    if pd.isna(valor) or str(valor).strip() == '' or str(valor) == 'nan':
                        campos_vacios.append(col)
                    else:
                        campos_llenos.append(f"{col}: {valor}")
                
                print(f"✅ Campos con datos ({len(campos_llenos)}):")
                for campo in campos_llenos:
                    print(f"   {campo}")
                
                if campos_vacios:
                    print(f"❌ Campos vacíos ({len(campos_vacios)}):")
                    for campo in campos_vacios:
                        print(f"   {campo}")
                
                # Verificar específicamente fechas y decretos
                campos_criticos = ['Desde', 'Hasta', 'DECRETO_ALCALDICIO', 'FECHA_DE_DECRETO']
                print(f"\n🎯 Campos críticos:")
                for campo in campos_criticos:
                    if campo in df.columns:
                        valor = row[campo]
                        estado = "✅ OK" if not pd.isna(valor) and str(valor).strip() != '' else "❌ VACÍO"
                        print(f"   {campo}: {valor} [{estado}]")
            
            # 3. Comparar con la configuración esperada
            print(f"\n⚙️ CONFIGURACIÓN ESPERADA:")
            print(f"Columnas esperadas: {EXCEL_CONFIG['columnas']}")
            
            columnas_faltantes = set(EXCEL_CONFIG['columnas']) - set(df.columns)
            columnas_extra = set(df.columns) - set(EXCEL_CONFIG['columnas'])
            
            if columnas_faltantes:
                print(f"❌ Columnas faltantes: {columnas_faltantes}")
            if columnas_extra:
                print(f"⚠️ Columnas extra: {columnas_extra}")
            if not columnas_faltantes and not columnas_extra:
                print("✅ Todas las columnas están presentes")
                
        except Exception as e:
            print(f"❌ Error leyendo Excel: {e}")
    
    print(f"\n" + "=" * 60)
    print("🎯 POSIBLES CAUSAS DEL BUG:")
    print("1. Los datos se extraen bien pero se pierden al convertir a DataFrame")
    print("2. Los campos se están sobrescribiendo con valores vacíos")
    print("3. Error en el mapeo de columnas en guardar_datos_automatico")
    print("4. Problema con el formato de los datos al guardar en Excel")
    print("5. Los datos están en self.datos_extraidos pero no se guardan completos")

def verificar_datos_en_memoria():
    """Intenta verificar qué datos hay en memoria del programa"""
    print(f"\n🧠 VERIFICANDO DATOS EN MEMORIA:")
    print("Para hacer esto necesitas ejecutar el programa y luego ejecutar:")
    print("1. Procesar algunos documentos Word")
    print("2. Ver la vista previa (que debe mostrar datos completos)")
    print("3. Inmediatamente revisar el Excel generado")
    print("4. Comparar línea por línea qué datos faltan")

if __name__ == "__main__":
    diagnosticar_bug_excel()
    verificar_datos_en_memoria()
