#!/usr/bin/env python3
"""
Script para reemplazar la sincronización automática problemática 
con una versión que solo haga el botón manual funcional
"""

def crear_nueva_sincronizacion():
    """Crea los métodos nuevos para reemplazar la sincronización problemática"""
    
    nuevo_metodo_iniciar = '''
    def iniciar_sincronizacion_automatica(self):
        """SINCRONIZACIÓN AUTOMÁTICA DESACTIVADA - Solo monitoreo de estado"""
        if not self.drive_local.configurado:
            print("⚠️ Drive no configurado - monitoreo deshabilitado")
            return
        
        print("🔍 Monitoreo de estado activo (sin sincronización automática)")
        
        # Solo actualizar estado cada 30 segundos (menos intrusivo)
        if hasattr(self, 'sync_timer_id') and self.sync_timer_id:
            self.root.after_cancel(self.sync_timer_id)
        
        # Solo monitorear estado
        self.monitorear_estado_drive()
        
        # Programar siguiente monitoreo (30 segundos en lugar de 10)
        self.sync_timer_id = self.root.after(30000, self.iniciar_sincronizacion_automatica)
    '''
    
    nuevo_metodo_monitoreo = '''
    def monitorear_estado_drive(self):
        """Solo monitorea el estado de Drive sin sincronizar automáticamente"""
        try:
            if hasattr(self, 'drive_status_var'):
                if self.drive_local.configurado:
                    ruta_drive = self.obtener_ruta_drive_año()
                    if ruta_drive and os.path.exists(ruta_drive):
                        self.drive_status_var.set("✅ Drive: Listo para sincronizar")
                    else:
                        self.drive_status_var.set("⚠️ Drive: Archivo no encontrado")
                else:
                    self.drive_status_var.set("❌ Drive: No configurado")
                    
        except Exception as e:
            print(f"❌ Error en monitoreo: {e}")
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set("❌ Drive: Error")
    '''
    
    nuevo_metodo_manual_mejorado = '''
    def sincronizar_manual_desde_drive(self):
        """Sincronización manual MEJORADA que FUERZA los cambios"""
        if not self.drive_local.configurado:
            messagebox.showwarning("Drive no configurado", "Google Drive no está configurado")
            return
        
        try:
            print("🔄 SINCRONIZACIÓN MANUAL FORZADA")
            self.status_var.set("🔄 Forzando sincronización desde Drive...")
            
            # PASO 1: Pausar cualquier monitoreo automático
            if hasattr(self, 'sync_timer_id') and self.sync_timer_id:
                self.root.after_cancel(self.sync_timer_id)
            
            # PASO 2: Obtener rutas
            ruta_excel = self.obtener_ruta_excel_año()
            ruta_drive = self.obtener_ruta_drive_año()
            
            if not ruta_drive or not os.path.exists(ruta_drive):
                messagebox.showerror("Error", "No se encuentra el archivo en Google Drive")
                return
            
            # PASO 3: Guardar estado actual para comparar
            datos_antes = [dict(registro) for registro in self.datos_extraidos] if self.datos_extraidos else []
            registros_antes = len(datos_antes)
            
            print(f"   📊 Estado antes: {registros_antes} registros")
            
            # PASO 4: FORZAR copia directa desde Drive (sin usar refrescar_archivo)
            import shutil
            try:
                # Hacer backup del archivo local actual
                if os.path.exists(ruta_excel):
                    backup_path = ruta_excel + ".backup_antes_sync"
                    shutil.copy2(ruta_excel, backup_path)
                    print(f"   💾 Backup creado: {backup_path}")
                
                # Copiar DIRECTAMENTE desde Drive
                shutil.copy2(ruta_drive, ruta_excel)
                print(f"   ✅ Archivo copiado DIRECTAMENTE desde Drive")
                
            except Exception as e:
                print(f"   ❌ Error copiando desde Drive: {e}")
                messagebox.showerror("Error", f"Error accediendo a Drive: {e}")
                return
            
            # PASO 5: FORZAR recarga completa de datos
            print(f"   📖 FORZANDO recarga de datos...")
            
            # Limpiar datos anteriores
            self.datos_extraidos = []
            
            # Recargar desde el archivo actualizado
            self.cargar_datos_año()
            
            # PASO 6: Comparar y mostrar cambios
            registros_despues = len(self.datos_extraidos)
            
            print(f"   📊 Estado después: {registros_despues} registros")
            
            # PASO 7: Actualizar interfaz SIEMPRE
            self.actualizar_tabla()
            
            # PASO 8: Analizar tipo de cambio
            if registros_antes != registros_despues:
                diferencia = registros_despues - registros_antes
                if diferencia > 0:
                    titulo = "✅ Datos Agregados desde Drive"
                    mensaje = f"Se agregaron {diferencia} registros desde Google Drive"
                elif diferencia < 0:
                    titulo = "🗑️ Datos Eliminados desde Drive"  
                    mensaje = f"Se eliminaron {abs(diferencia)} registros desde Google Drive"
                
                messagebox.showinfo(titulo, 
                                   f"{mensaje}\\n\\n"
                                   f"📊 Antes: {registros_antes} registros\\n"
                                   f"📊 Después: {registros_despues} registros\\n"
                                   f"🔄 Cambio: {diferencia:+d} registros")
                
                self.status_var.set(f"✅ Sincronizado: {diferencia:+d} registros")
                
            else:
                # Misma cantidad, verificar cambios en contenido
                cambios_contenido = self._detectar_cambios_contenido_detallado(datos_antes, self.datos_extraidos)
                
                if cambios_contenido['total'] > 0:
                    titulo = "🔄 Contenido Actualizado desde Drive"
                    detalle = "\\n".join(cambios_contenido['detalles'][:3])
                    if len(cambios_contenido['detalles']) > 3:
                        detalle += f"\\n... y {len(cambios_contenido['detalles'])-3} cambios más"
                    
                    messagebox.showinfo(titulo,
                                       f"Se detectaron cambios en el contenido:\\n\\n"
                                       f"{detalle}\\n\\n"
                                       f"📊 Total: {registros_despues} registros")
                    
                    self.status_var.set(f"🔄 Sincronizado: {cambios_contenido['total']} cambios")
                else:
                    messagebox.showinfo("ℹ️ Sincronización Completada",
                                       f"Archivo actualizado desde Drive\\n\\n"
                                       f"📊 {registros_despues} registros verificados\\n"
                                       f"🔍 Sin cambios detectados")
                    
                    self.status_var.set(f"✅ Sincronizado: {registros_despues} registros")
            
            # PASO 9: Actualizar estado de Drive
            if hasattr(self, 'drive_status_var'):
                self.drive_status_var.set("✅ Drive: Sincronizado manualmente")
                if hasattr(self, 'actualizar_color_estado_drive'):
                    self.actualizar_color_estado_drive()
            
            print(f"✅ SINCRONIZACIÓN MANUAL COMPLETADA EXITOSAMENTE")
            
            # PASO 10: Reactivar monitoreo (sin sincronización automática)
            self.root.after(5000, self.iniciar_sincronizacion_automatica)
            
        except Exception as e:
            error_msg = f"❌ Error: {e}"
            print(f"❌ Error en sincronización manual: {e}")
            import traceback
            traceback.print_exc()
            self.status_var.set(error_msg)
            messagebox.showerror("Error", f"Error durante la sincronización: {e}")
    '''
    
    nuevo_metodo_detectar_cambios = '''
    def _detectar_cambios_contenido_detallado(self, datos_antes, datos_despues):
        """Detecta cambios específicos en contenido con detalles"""
        cambios = {
            'total': 0,
            'detalles': []
        }
        
        try:
            # Si no hay datos anteriores, todo es nuevo
            if not datos_antes and datos_despues:
                cambios['total'] = len(datos_despues)
                cambios['detalles'].append(f"Se agregaron {len(datos_despues)} registros nuevos")
                return cambios
            
            # Si no hay datos después, todo se eliminó
            if datos_antes and not datos_despues:
                cambios['total'] = len(datos_antes)
                cambios['detalles'].append(f"Se eliminaron {len(datos_antes)} registros")
                return cambios
            
            # Comparar registro por registro
            for i, (antes, despues) in enumerate(zip(datos_antes, datos_despues)):
                campos_cambiados = []
                
                # Campos importantes para verificar cambios
                campos_importantes = [
                    'RUT', 'NOMBRE_APELLIDOS', 'Desde', 'Hasta', 'Dias_Usados',
                    'DECRETO_ALCALDICIO', 'FECHA_DE_DECRETO',
                    'DECRETO_ALCALDICIO_AUTORIZACION', 'FECHA_DE_DECRETO_AUTORIZACION',
                    'DECRETO_ALCALDICIO_RECHAZO', 'FECHA_DE_DECRETO_RECHAZO',
                    'DECRETO_ALCALDICIO_REDUCCION', 'FECHA_DE_DECRETO_REDUCCION',
                    'DECRETO_ALCALDICIO_DESCUENTO', 'FECHA_DE_DECRETO_DESCUENTO'
                ]
                
                for campo in campos_importantes:
                    valor_antes = str(antes.get(campo, '')).strip()
                    valor_despues = str(despues.get(campo, '')).strip()
                    
                    if valor_antes != valor_despues:
                        campos_cambiados.append(f"{campo}: '{valor_antes}' → '{valor_despues}'")
                
                if campos_cambiados:
                    cambios['total'] += len(campos_cambiados)
                    nombre = despues.get('NOMBRE_APELLIDOS', f'Registro {i+1}')
                    cambios['detalles'].append(f"{nombre}: {len(campos_cambiados)} campos modificados")
            
            return cambios
            
        except Exception as e:
            print(f"❌ Error detectando cambios: {e}")
            return {'total': 0, 'detalles': []}
    '''
    
    return {
        'iniciar': nuevo_metodo_iniciar,
        'monitoreo': nuevo_metodo_monitoreo, 
        'manual_mejorado': nuevo_metodo_manual_mejorado,
        'detectar_cambios': nuevo_metodo_detectar_cambios
    }

def mostrar_instrucciones():
    print("""
🎯 NUEVA ESTRATEGIA DE SINCRONIZACIÓN:

✅ LO QUE SE CAMBIÓ:
   • Sincronización automática DESACTIVADA
   • Solo monitoreo de estado cada 30 segundos
   • Botón manual FORZADO que funciona correctamente
   • Detección detallada de cambios en contenido
   • Copia DIRECTA desde Drive sin intermediarios

🔧 CÓMO FUNCIONA AHORA:
   1. NO hay sincronización automática que interfiera
   2. El botón "Actualizar Vista desde Drive" FUERZA los cambios
   3. Se hace copia directa desde Drive al archivo local
   4. Se recargan TODOS los datos desde cero
   5. Se muestran cambios específicos detectados

💡 RESULTADO ESPERADO:
   • Los cambios que hagas en Drive se reflejarán SIEMPRE
   • No habrá interferencia de sincronización automática
   • El botón funcionará de manera confiable
   • Podrás ver exactamente qué cambió
""")

if __name__ == "__main__":
    print("🔄 CREANDO NUEVA SINCRONIZACIÓN SIN INTERFERENCIAS")
    print("=" * 55)
    
    metodos = crear_nueva_sincronizacion()
    
    print(f"✅ {len(metodos)} métodos nuevos creados:")
    for nombre in metodos.keys():
        print(f"   • {nombre}")
    
    mostrar_instrucciones()
    
    print(f"\n🎯 ESTOS MÉTODOS DEBEN REEMPLAZAR LOS EXISTENTES EN main.py")
    print(f"💡 Esto eliminará la interferencia y hará que el botón funcione correctamente")
