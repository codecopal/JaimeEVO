# Herramientas de conexion a planillas
from tools_planillas.tools_proveedores import sheet_pedido_proveedores_efectivo
import gspread

# Herramientas para procesar afip
from tools.tools_datos import convertir_string_a_dicc
from tools.tools_resumenes import generar_resumen
from tools.tools_tgrm import define_inline_markup

# Herramientas con rutas de planillas
from staging_routes.tgrm_routes import bot,bot2,tt_internacional_group_id,pagos_entre_clientes_usd,pagos_entre_clientes_ars
from staging_routes.vars import *
# Herramientas de librerias generales
import time


print("Iniciado chequeo planilla proveedores.")
print("------------------------------")
n = 0

while True:
    n+= 1
    contador_rPP = 4
    contador_ePP = 4
    contador_pDE = 4
    contador_cEC = 4

    planillas_efectivo = ['EFECTIVO']
    
    
    for planilla in planillas_efectivo:
        contador_eFE = 4
        print("Ciclo " + str(n) + " de proveedores de EFECTIVO corriendo:\n")
        #::::::::::::::::::::::::::::::::::::::::::::::Efectivo PP PLANILLA::::::::::::::::::::::::::::::::::::::::::::
        for i in range(5):
            try:
                # Simulamos la conexión con Google Sheets
                valores_de_la_hoja_efectivo = sheet_pedido_proveedores_efectivo.worksheet(planilla)
                gsEfe = valores_de_la_hoja_efectivo.get_values("A4:$T")               
                break  # Salimos del for
            except gspread.exceptions.APIError as e:
                print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
                time.sleep(60)  # Esperamos antes de reintentar

        for x in gsEfe:
            if x[12] and x[17]:
                
                body = x[-3] # x es String 
                protocolo = x[-2] #>>>> con estos datos se va a relizar el condicional de protocolo y tipo de operacion
                status = x[-1]
                comentario_validador = x[-7] 
                mensaje = "ESPERANDO ACCION"
                operador = x[1] 
                importe = x[5]
                proveedor = x[4]
                cuenta_cliente = x[2]
                body = convertir_string_a_dicc(body)
                

                if protocolo == '103':
                    valores_de_la_hoja_efectivo.update(f'T{contador_eFE}', [["CANCELADO"]])
                    valores_de_la_hoja_efectivo.update(f'Q{contador_eFE}', [[0]])
                    
                    mensaje = "CANCELADO"
                    
                elif protocolo == '204':
                    valores_de_la_hoja_efectivo.update(f'T{contador_eFE}', [["NOTIFICADO: ENVIADO AL GRUPO"]])
                    valores_de_la_hoja_efectivo.update(f'Q{contador_eFE}', [[0]])
                
                    mensaje = "NOTIFICADO: ENVIADO AL GRUPO"
    
                elif protocolo == '306':

                    msg= generar_resumen(operador,cuenta_cliente,body) + f"- COMENTARIO VALIDADOR = {comentario_validador}" 
                    msg+= "\n"
                    msg+= f'* Identificador: {x[10]}'
                    
                    for t in acronimos_pesos.keys():
                        if t in importe.upper():
                            bot.send_message(pagos_entre_clientes_ars,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                            break
                    
                    for t in acronimos_dolar_u_otros.keys():
                        if t in importe.upper():
                            bot.send_message(pagos_entre_clientes_usd,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                            break
                            
                    #bot.send_message(pagos_clientes_group_id,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                    valores_de_la_hoja_efectivo.update(f'T{contador_eFE}', [["NOTIFICADO: LIQUIDADO"]])
                    valores_de_la_hoja_efectivo.update(f'Q{contador_eFE}', [[0]])
                    
                    mensaje = "NOTIFICADO: LIQUIDADO"

                if x[10] != "": print(f"{x[10]}:{status}")
                
            contador_eFE += 1

        print("------------------------------\n")
        #_______________________________________Fin efectivo__________________________________________________________
    
    print("Ciclo " + str(n) + " de PROVEEDOR DEPOSITA EFECTIVO corriendo:\n")
    #::::::::::::::::::::::::::::::::::::::::::::::Proveedor deposita efectivo PLANILLA::::::::::::::::::::::::::::::::::::::::::::
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            valores_de_la_hoja_deposito_efectivo = sheet_pedido_proveedores_efectivo.worksheet(PROVEEDOR_DEPOSITA_EFECTIVO_OP)
            gsPde = valores_de_la_hoja_deposito_efectivo.get_values("A4:$T")
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
            
    for x in gsPde:
        if x[12] and x[17]:
            body = x[-3] # x es String 
            protocolo = x[-2] #>>>> con estos datos se va a relizar el condicional de protocolo y tipo de operacion
            status = x[-1]
            mensaje = "ESPERANDO ACCION"
            comentario_validador = x[-7] 
            operador = x[1] 
            proveedor = x[5]
            importe = x[4]
            cuenta_cliente = x[2]
            body = convertir_string_a_dicc(body)
                

            if protocolo == '103':
                valores_de_la_hoja_deposito_efectivo.update(f'Q{contador_pDE}', [[0]])
                valores_de_la_hoja_deposito_efectivo.update(f'T{contador_pDE}', [["CANCELADO"]])

                mensaje = "CANCELADO"

            elif protocolo == '204':
                valores_de_la_hoja_deposito_efectivo.update(f'Q{contador_pDE}', [[0]])
                valores_de_la_hoja_deposito_efectivo.update(f'T{contador_pDE}', [["NOTIFICADO: ENVIADO AL GRUPO"]])

                mensaje = "NOTIFICADO: ENVIADO AL GRUPO"
            elif protocolo == '306':

                msg= generar_resumen(operador,cuenta_cliente,body) + f"- COMENTARIO VALIDADOR = {comentario_validador}" 
                msg+= "\n"
                msg+= f'Identificador: {x[12]}'
                
                for t in acronimos_pesos.keys():
                    if t in importe.upper():
                        bot.send_message(pagos_entre_clientes_ars,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                        break
                        
                for t in acronimos_dolar_u_otros.keys():
                    if t in importe.upper():
                        bot.send_message(pagos_entre_clientes_usd,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                        break
                            
                valores_de_la_hoja_deposito_efectivo.update(f'Q{contador_pDE}', [[0]])
                valores_de_la_hoja_deposito_efectivo.update(f'T{contador_pDE}', [["NOTIFICADO: LIQUIDADO"]])                        
                mensaje = "NOTIFICADO: LIQUIDADO"

            
            if x[11] != "": print(f"{x[11]}:{status}")
        contador_pDE += 1
    print("------------------------------\n")
    #__________________________________________Fin Proveedor deposita efectivo_____________________________________________________________________________
    
    print("Ciclo " + str(n) + " de CRUCE ENTRE CLIENTES corriendo:\n")
    #::::::::::::::::::::::::::::::::::::::::::::::Proveedor deposita efectivo PLANILLA::::::::::::::::::::::::::::::::::::::::::::
    
    for i in range(5):
        try:
            # Simulamos la conexión con Google Sheets
            valores_de_la_hoja_cruce_entre_clientes = sheet_pedido_proveedores_efectivo.worksheet(CRUCE_ENTRE_CLIENTES_OP)
            gsCec = valores_de_la_hoja_cruce_entre_clientes.get_values("A4:$U")
            break  # Salimos del for
        except gspread.exceptions.APIError as e:
            print(f"Error al conectarse: {e}. Reintentando en 10 segundos...")
            time.sleep(60)  # Esperamos antes de reintentar
    
    for x in gsCec:
        if x[13] and x[18]:
            body = x[-3] # x es String 
            protocolo = x[-2] #>>>> con estos datos se va a relizar el condicional de protocolo y tipo de operacion
            status = x[-1]
            importe = x[4]
            mensaje = "ESPERANDO ACCION"
            comentario_validador = x[-7] 
            operador = x[1] 
            body = convertir_string_a_dicc(body)
                
            cliente_paga = x[5] 
            cliente_cobra = x[8] 
            
            if protocolo == '103':
                valores_de_la_hoja_cruce_entre_clientes.update(f'R{contador_cEC}', [[0]])
                valores_de_la_hoja_cruce_entre_clientes.update(f'U{contador_cEC}', [["CANCELADO"]])
                
                mensaje = "CANCELADO"
                
            elif protocolo == '204':
                valores_de_la_hoja_cruce_entre_clientes.update(f'R{contador_cEC}', [[0]])
                valores_de_la_hoja_cruce_entre_clientes.update(f'U{contador_cEC}', [["NOTIFICADO: ENVIADO AL GRUPO"]])
                
                mensaje = "NOTIFICADO: ENVIADO AL GRUPO"
  
            elif protocolo == '306':
                msg= generar_resumen(operador,cuenta_cliente,body) + f"- COMENTARIO VALIDADOR = {comentario_validador}" 
                msg+= "\n"
                msg+= f'Identificador: {x[13]}'
                
                for t in acronimos_pesos.keys():
                    if t in importe.upper():
                        bot.send_message(pagos_entre_clientes_ars,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                        break
                        
                for t in acronimos_dolar_u_otros.keys():
                    if t in importe.upper():
                        bot.send_message(pagos_entre_clientes_usd,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                        break
            
                #bot.send_message(pagos_clientes_group_id,msg,reply_markup=define_inline_markup(['HECHO','NO HECHO']))
                valores_de_la_hoja_cruce_entre_clientes.update(f'R{contador_cEC}', [[0]])
                valores_de_la_hoja_cruce_entre_clientes.update(f'U{contador_cEC}', [["NOTIFICADO: LIQUIDADO"]])                        
                mensaje = "NOTIFICADO: LIQUIDADO"
            if x[13] != "": print(f"{x[13]}:{status}")
        contador_cEC += 1
    print("------------------------------\n")
    time.sleep(50)


"""
    ESPERANDO ACCION
    CANCELADO 103
    NOTIFICADO: ENVIADO AL GRUPO 204
    NOTIFICADO: LIQUIDADO 306
"""