#!/usr/bin/env python3
"""
REEMPLAZO SIMPLE DE SINCRONIZACIÓN - PARA DEBUG
==============================================
"""

def crear_metodos_debug():
    """Crea versiones simplificadas para debug"""
    
    metodo_manual_debug = '''
    def sincronizar_manual_desde_drive(self):
        """VERSION DEBUG - SUPER SIMPLE"""
        print("BOTON PRESIONADO: Actualizar Vista desde Drive")
        
        try:
            messagebox.showinfo("Debug", "Boton presionado correctamente!")
            self.status_var.set("Boton funcionando...")
            
            if not self.drive_local.configurado:
                messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
                return
            
            # Rutas simples
            ruta_drive = r"G:\\Mi unidad\\SistemaScanLic_Excel\\Licencias_Medicas_2025.xlsx"
            ruta_local = r"base_datos_excel\\Licencias_Medicas_2025.xlsx"
            
            print(f"Ruta Drive: {ruta_drive}")
            print(f"Ruta Local: {ruta_local}")
            
            if not os.path.exists(ruta_drive):
                messagebox.showerror("Error", f"No existe archivo en Drive")
                return
            
            # Copia simple
            import shutil
            shutil.copy2(ruta_drive, ruta_local)
            print("Archivo copiado exitosamente")
            
            # Actualizar
            self.cargar_datos_año()
            self.actualizar_tabla()
            
            messagebox.showinfo("Exito", "Sincronizacion completada!")
            self.status_var.set("Sincronizado exitosamente")
            
        except Exception as e:
            print(f"Error: {e}")
            messagebox.showerror("Error", f"Error: {e}")
'''
    
    metodo_completa_debug = '''
    def forzar_sincronizacion_completa(self):
        """VERSION DEBUG - SUPER SIMPLE"""
        print("BOTON PRESIONADO: Sincronizacion Completa")
        
        try:
            messagebox.showinfo("Debug", "Sincronizacion Completa presionada!")
            self.status_var.set("Sincronizacion completa...")
            
            if not self.drive_local.configurado:
                messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
                return
            
            # Paso 1: Guardar
            self.guardar_datos_automatico()
            print("Datos guardados")
            
            # Paso 2: Sincronizar
            self.sincronizar_manual_desde_drive()
            print("Sincronizacion completada")
            
            messagebox.showinfo("Exito", "Sincronizacion completa exitosa!")
            
        except Exception as e:
            print(f"Error: {e}")
            messagebox.showerror("Error", f"Error: {e}")
'''
    
    return metodo_manual_debug, metodo_completa_debug

if __name__ == "__main__":
    print("METODOS DEBUG CREADOS")
    print("Si los botones siguen sin funcionar, podemos reemplazar")
    print("los métodos complejos con estos simples para hacer debug")
    
    metodo_manual, metodo_completa = crear_metodos_debug()
    print("Listo para reemplazar en main.py si es necesario")
