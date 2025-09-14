#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RESUMEN: CONFIGURACIÓN DE BACKUPS MEJORADA
═══════════════════════════════════════════════════════

📋 PROBLEMA SOLUCIONADO:
• Los archivos backup aparecían en Google Drive
• Creaban confusión y había que eliminarlos manualmente
• Los scripts de prueba creaban backups innecesarios en Drive

✅ SOLUCIÓN IMPLEMENTADA:
═══════════════════════════════════════════════════════

1. NUEVA CONFIGURACIÓN EN config.py:
   ✓ BACKUP_CONFIG añadido
   ✓ crear_backup_local: True (backups solo locales)
   ✓ crear_backup_drive: False (NO backups en Drive)
   ✓ max_backups_locales: 5 (límite de backups)

2. FUNCIÓN sincronizar_manual_desde_drive() MEJORADA:
   ✓ Respeta la configuración de backup
   ✓ Solo crea backups localmente
   ✓ Limpia backups antiguos automáticamente

3. FUNCIÓN limpiar_backups_antiguos() NUEVA:
   ✓ Mantiene solo los últimos 5 backups locales
   ✓ Elimina backups antiguos automáticamente
   ✓ Previene acumulación de archivos

4. SCRIPTS DE PRUEBA ACTUALIZADOS:
   ✓ crear_cambio_drive_g.py ya no crea backups en Drive
   ✓ Evita crear confusión en Google Drive

5. UTILIDAD DE LIMPIEZA:
   ✓ limpiar_backups_drive.py para limpiar Drive cuando sea necesario
   ✓ Detecta y elimina archivos backup en Drive

🎯 RESULTADO FINAL:
═══════════════════════════════════════════════════════

✅ BACKUPS SOLO LOCALES:
   • Se crean en: base_datos_excel/
   • Máximo 5 backups por archivo
   • Limpieza automática de backups antiguos

✅ GOOGLE DRIVE LIMPIO:
   • Solo archivos Excel principales
   • No más archivos .backup_ confusos
   • Experiencia de colaboración más clara

✅ SINCRONIZACIÓN MEJORADA:
   • Funciona exactamente igual
   • Backup de seguridad antes de sobrescribir
   • Sin archivos innecesarios en Drive

🚀 CÓMO USAR:
═══════════════════════════════════════════════════════

1. Los backups se crean automáticamente al sincronizar
2. Solo aparecen en la carpeta base_datos_excel/ local
3. Google Drive mantiene solo los archivos principales
4. La colaboración es más limpia y clara

💡 BENEFICIOS:
• Drive más organizado
• Colaboración sin confusión
• Backup de seguridad mantenido
• Limpieza automática de archivos antiguos
"""

def mostrar_configuracion_actual():
    """Muestra la configuración actual de backups"""
    try:
        from config import BACKUP_CONFIG
        print("📋 CONFIGURACIÓN ACTUAL DE BACKUPS:")
        print("=" * 40)
        print(f"• Backup local: {BACKUP_CONFIG.get('crear_backup_local', True)}")
        print(f"• Backup Drive: {BACKUP_CONFIG.get('crear_backup_drive', False)}")
        print(f"• Max backups: {BACKUP_CONFIG.get('max_backups_locales', 5)}")
        
        # Contar backups actuales
        import os
        import glob
        
        patron = "base_datos_excel/*.backup_*"
        backups_locales = glob.glob(patron)
        print(f"• Backups actuales: {len(backups_locales)}")
        
        for backup in backups_locales[-3:]:  # Mostrar últimos 3
            nombre = os.path.basename(backup)
            print(f"  - {nombre}")
            
    except Exception as e:
        print(f"Error mostrando configuración: {e}")

if __name__ == "__main__":
    print(__doc__)
    mostrar_configuracion_actual()
    print(f"\n✅ CONFIGURACIÓN COMPLETADA")
    print(f"🎉 ¡Ya no aparecerán más backups en Google Drive!")
