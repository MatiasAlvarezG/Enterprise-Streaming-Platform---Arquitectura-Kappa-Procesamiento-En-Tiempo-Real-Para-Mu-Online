from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, DoubleType, BooleanType, ArrayType

##
# Se definen todos los esquemas a utilizar.
# Dado que se tienen eventos con distintos esquemas es necesaria esta implementación.
# En caso de creación de nuevos eventos, con nuevos esquemas, debe especificarlos aquí.
# Siga el formato establecido de esquemas bases y basado en eventos para la implementación o actualización de esquemas. 
##

##############################
# Esquema Bases
##############################

# Es el esquema de Response del que heredan todos los ResponsesTypes del contenedor mu_online:src/response/ResponseTypes
base_schema = StructType([
    StructField('evento_timestamp', DoubleType(), True),      # Timestamp del evento
    StructField('tipo_evento', StringType(), True),    # Nombre del evento
    StructField('estado', StringType(), True),         # 'success', 'fail', 'error'
    StructField('motivo', StringType(), True),         # Descripción del estado
    StructField('stdout', StringType(), True)          # Mensaje de salida
])

personaje_schema = StructType([
    StructField('id_personaje', StringType(), True),
    StructField('id_cuenta', StringType(), True),
    StructField('estado', StringType(), True),
    StructField('nombre', StringType(), True),
    StructField('raza', StringType(), True),
    StructField('nivel', IntegerType(), True),
    StructField('reset', IntegerType(), True),
    StructField('ubicacion', StringType(), True),
    StructField('ban', IntegerType(), True),
    StructField('fecha_fin_penalizacion', StringType(), True),
    StructField('fecha_creacion', StringType(), True),
    StructField('fecha_inicio_sesion', StringType(), True),
    StructField('fecha_ultima_desconexion', StringType(), True)
])

# Se almacena el ID del Personaje en vez de toda la información
cuenta_sin_personaje_schema = StructType([
    StructField('id_cuenta', StringType(), True),
    StructField('usuario', StringType(), True),
    StructField('contraseña', StringType(), True),
    StructField('estado', StringType(), True),
    StructField('ban', IntegerType(), True),
    StructField('personaje_1', StringType(), True), 
    StructField('personaje_2', StringType(), True), 
    StructField('personaje_3', StringType(), True), 
    StructField('personaje_4', StringType(), True), 
    StructField('personaje_5', StringType(), True), 
    StructField('cant_personajes', IntegerType(), True),
    StructField('usando_personaje', BooleanType(), True),
    StructField('fecha_creacion', StringType(), True),
    StructField('fecha_inicio_sesion', StringType(), True),
    StructField('fecha_ultima_desconexion', StringType(), True),
    StructField('fecha_fin_penalizacion', StringType(), True)
])

cuenta_con_personaje_schema = StructType([
    StructField('id_cuenta', StringType(), True),
    StructField('usuario', StringType(), True),
    StructField('contraseña', StringType(), True),
    StructField('estado', StringType(), True),
    StructField('ban', IntegerType(), True),
    StructField('personaje_1', personaje_schema, True),
    StructField('personaje_2', personaje_schema, True),
    StructField('personaje_3', personaje_schema, True),
    StructField('personaje_4', personaje_schema, True),
    StructField('personaje_5', personaje_schema, True),
    StructField('cant_personajes', IntegerType(), True),
    StructField('usando_personaje', BooleanType(), True),
    StructField('fecha_creacion', StringType(), True),
    StructField('fecha_inicio_sesion', StringType(), True),
    StructField('fecha_ultima_desconexion', StringType(), True),
    StructField('fecha_fin_penalizacion', StringType(), True)
])

guild_schema = StructType([
    StructField('nombre_guild', StringType(), True),
    StructField('master_guild', personaje_schema, True),
    StructField('miembros', ArrayType(personaje_schema), True)
])

##############################
# Esquema de Eventos
##############################

# Tenga en cuenta que algunos eventos pueden abstraerse en un mismo
# Como recomendación permita que todo los datos puedan ser nullables.

###############
# Evento 1 (subir_nivel)
###############
# NOTA: Si fail por no encontrarse un pj => Es un Response Génerico. 
subir_nivel_schema = StructType(
    base_schema.fields + [
    StructField('nivel_anterior', IntegerType(), True),
    StructField('nivel_actual', IntegerType(), True),
    StructField('mapa', StringType(), True),
    StructField('personaje', personaje_schema, True)
])

# Evento 2 (hacer_reset)
realizar_reset_schema = StructType(
    base_schema.fields + [
    StructField('nivel_anterior', IntegerType(), True),
    StructField('nivel_actual', IntegerType(), True),
    StructField('reset_anterior', IntegerType(), True),
    StructField('reset_actual', IntegerType(), True),
    StructField('mapa', StringType(), True),
    StructField('personaje', personaje_schema, True)
])

# # Evento 3 (pedir_trade)
# trade_entre_usuarios__schema = StructType(
#     base_schema.fields + [
#     StructField('mapa', StringType(), True),
#     StructField('personaje_pide_trade', personaje_schema, True),
#     StructField('personaje_recibe_trade', personaje_schema, True),
#     StructField('resultado', StringType(), True)  # Solo en success
# ])

# # Evento 4 (pedir_party)
# solicitud_party_schema = StructType(
#     base_schema.fields + [
#     StructField('mapa', StringType(), True),
#     StructField('personaje_pide_party', personaje_schema, True),
#     StructField('personaje_recibe_party', personaje_schema, True),
#     StructField('resultado', StringType(), True)  # Solo en success
# ])

solicitud_entre_usuarios_schema = StructType(
    base_schema.fields + [
    StructField('mapa', StringType(), True),
    StructField('realiza', personaje_schema, True),
    StructField('decide', personaje_schema, True),
    StructField('resultado', StringType(), True)  
])

# Evento 5 (cambiar_mapa)
cambio_de_mapa_schema = StructType(
    base_schema.fields + [
    StructField('mapa_original', StringType(), True),
    StructField('mapa_nuevo', StringType(), True),
    StructField('mapa_esperado', StringType(), True),  # Solo en fail
    StructField('personaje', personaje_schema, True)
])

# # Evento 6 (escribir_chat)
# schema_6 = StructType(
#     base_schema.fields + [
#     StructField('texto', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])

# # Evento 7 (escribir_post)
# schema_7 = StructType(
#     base_schema.fields + [
#     StructField('texto', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])

escribir_chat_schema = StructType(
    base_schema.fields + [
    StructField('texto', StringType(), True),
    StructField('personaje', personaje_schema, True)
])


# Evento 8 (escribir_por_privado)
escribir_chat_privado_schema = StructType(
    base_schema.fields + [
    StructField('texto', StringType(), True),
    StructField('personaje_1', personaje_schema, True),
    StructField('personaje_2', personaje_schema, True)
])

# # Evento 9 (asesinar_a_jugador)
# schema_9 = StructType(
#     base_schema.fields + [
#     StructField('cantidad_daño', IntegerType(), True),
#     StructField('ubicacion', StringType(), True),
#     StructField('victimario', personaje_schema, True),
#     StructField('victima', personaje_schema, True)
# ])


# # Evento 16 y 9 son iguales en esquema
# # Evento 16 (atacar_otro_pj)
# schema_16 = StructType(
#     base_schema.fields + [
#     StructField('cantidad_daño', IntegerType(), True),
#     StructField('ubicacion', StringType(), True),
#     StructField('victimario', personaje_schema, True),
#     StructField('victima', personaje_schema, True)
# ])

ataques_y_asesinatos_schema = StructType(
    base_schema.fields + [
    StructField('cantidad_daño', IntegerType(), True),
    StructField('ubicacion', StringType(), True),
    StructField('victimario', personaje_schema, True),
    StructField('victima', personaje_schema, True)
])


# Evento 10 (ingresar_evento_servidor)
ingreso_evento_schema = StructType(
    base_schema.fields + [
    StructField('evento', StringType(), True),
    StructField('personaje', personaje_schema, True)
])

# Evento 11 (iniciar_quest_evolucion)
quest_evolucion_schema = StructType(
    base_schema.fields + [
    StructField('personaje', personaje_schema, True),
    StructField('valor_evolucion', StringType(), True)  # Solo en error
])

# ## Evento 12 y 13 cambiar valor_evolucion y arma_obtenida por 'item/objeto' y utilizar mismo esquema
# # Evento 12 (crear_arma_chaos)
# schema_12 = StructType(
#     base_schema.fields + [
#     StructField('probabilidad_exito', IntegerType(), True),
#     StructField('arma_obtenida', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])

# # Evento 13 (perder_arma_chaos)
# schema_13 = StructType(
#     base_schema.fields + [
#     StructField('probabilidad_exito', IntegerType(), True),
#     StructField('arma_que_se_podia_obtener', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])

chaos_machine_creacion_schema = StructType(
    base_schema.fields + [
    StructField('probabilidad_exito', IntegerType(), True),
    StructField('objeto', StringType(), True),
    StructField('personaje', personaje_schema, True)
])

# # Evento 14 (utilizar_baul)
# schema_14 = StructType(
#     base_schema.fields + [
#     StructField('accion', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])

# # Evento 15 (obtener_zen)
# schema_15 = StructType(
#     base_schema.fields + [
#     StructField('accion', StringType(), True),
#     StructField('personaje', personaje_schema, True)
# ])


accion_basica_schema = StructType(
    base_schema.fields + [
    StructField('accion', StringType(), True),
    StructField('personaje', personaje_schema, True)
])


# Evento 17 (desconexion_involuntaria)
desconexion_involuntaria_schema = StructType(
    base_schema.fields + [ 
    StructField('informacion', StructType([
        StructField('generado_por', StringType(), True),
        StructField('motivo', StringType(), True),
        StructField('objeto_alcanzado', StringType(), True)
    ]), True),
    StructField('cuenta', cuenta_con_personaje_schema, True)
])


# Evento 18 (cambiar_jugador)
cambiar_jugador_schema = StructType(
    base_schema.fields + [
    StructField('cuenta', cuenta_con_personaje_schema, True),
    StructField('personaje_anterior', personaje_schema, True),
    StructField('personaje_a_cambiar', personaje_schema, True)
])

# Evento 19 (borrar_personaje)
personaje_eliminado_schema = StructType(
    base_schema.fields + [
    StructField('estado_anterior', StringType(), True),
    StructField('personaje', personaje_schema, True)
])

# Evento 20 (crear_cuenta)
creacion_cuenta_schema = StructType(
    base_schema.fields + [
    StructField('cuenta', cuenta_sin_personaje_schema, True)
])

# Evento 21 (enviar_duelo)
duelo_entre_personaje_schema = StructType(
    base_schema.fields + [
    StructField('motivo', StringType(), True),  # Solo en fail, hace referencia al porque no aceptó (a proposito o no)
    StructField('ubicacion', StringType(), True),
    StructField('personaje_1', personaje_schema, True),
    StructField('personaje_2', personaje_schema, True)
])

personajes_y_cuentas_onlines_schema = StructType(
    base_schema.fields + [
    StructField('online_pjs', IntegerType(), True),
    StructField('online_cuentas', IntegerType(), True)
])


# Evento 24 (denunciar_jugador)
denuncia_a_jugador_schema = StructType(
    base_schema.fields + [
    StructField('motivo', StringType(), True),
    StructField('denunciante', personaje_schema, True),
    StructField('denunciado', personaje_schema, True)
])

denuncia_a_jugador_error_schema = StructType(
    base_schema.fields + [
    StructField('obj_1', StringType(), True),
    StructField('obj_2', StringType(), True),
])

# # Evento 25 (subir_nivel_objeto)
# schema_25 = StructType(
#     base_schema.fields + [
#     StructField('objeto', StructType([
#         StructField('nombre', StringType(), True),
#         StructField('nivel_anterior', IntegerType(), True),
#         StructField('nivel_actual', IntegerType(), True)
#     ]), True),
#     StructField('personaje', personaje_schema, True)
# ])

# # Evento 26 (sin_exito_subir_nivel_objeto)
# schema_26 = StructType(
#     base_schema.fields + [
#     StructField('objeto', StructType([
#         StructField('nombre', StringType(), True),
#         StructField('nivel_anterior', IntegerType(), True)
#     ]), True),
#     StructField('personaje', personaje_schema, True)
# ])

resultado_aumentar_nivel_item_schema = StructType(
    base_schema.fields + [
    StructField('objeto', StructType([
        StructField('nombre', StringType(), True),
        StructField('nivel_anterior', IntegerType(), True),
        StructField('nivel_actual', IntegerType(), True)
    ]), True),
    StructField('personaje', personaje_schema, True)
])

# Evento 27 (comprar_npc)
compra_a_npc_schema = StructType(
    base_schema.fields + [
    StructField('objeto_comprado', ArrayType(StringType()), True),
    StructField('zen_gastado', IntegerType(), True),
    StructField('personaje', personaje_schema, True)
])

# Evento 28 (iniciar_evento_admin)
evento_admin_schema = StructType(
    base_schema.fields + [
    StructField('admin', StringType(), True),
    StructField('evento', StringType(), True)
])

# # Evento 29 (crear_guild)
# # Mismo esquema que 30
# schema_29 = StructType(
#     base_schema.fields + [
#     StructField('personaje', personaje_schema, True),
#     StructField('guild', guild_schema, True)
# ])

# # Evento 30 (unirse_guild)
# schema_30 = StructType(
#     base_schema.fields + [
#     StructField('personaje', personaje_schema, True),
#     StructField('guild', guild_schema, True)
# ])

union_y_creacion_guild_schema = StructType(
    base_schema.fields + [
    StructField('personaje', personaje_schema, True),
    StructField('guild', guild_schema, True)
])


# Evento 31 (inicio_sesion_cuenta)
inicio_sesion_cuenta_schema = StructType(
    base_schema.fields + [
    StructField('estado_original', StringType(), True),
    StructField('cuenta', cuenta_con_personaje_schema, True),
    StructField('personaje_1', personaje_schema, True),
    StructField('personaje_2', personaje_schema, True),
    StructField('personaje_3', personaje_schema, True),
    StructField('personaje_4', personaje_schema, True),
    StructField('personaje_5', personaje_schema, True)
])

# # Evento 32 (inicio_sesion_personaje)
# schema_32 = StructType(
#     base_schema.fields + [
#     StructField('cuenta', cuenta_con_personaje_schema, True),
#     StructField('personaje', personaje_schema, True)
# ])

# # Evento 33 (crear_personaje)
# schema_33 = StructType(
#     base_schema.fields + [
#     StructField('cuenta', cuenta_con_personaje_schema, True),
#     StructField('personaje', personaje_schema, True)
# ])

cuenta_y_un_personaje_schema = StructType(
    base_schema.fields + [
    StructField('cuenta', cuenta_con_personaje_schema, True),
    StructField('personaje', personaje_schema, True)
])


