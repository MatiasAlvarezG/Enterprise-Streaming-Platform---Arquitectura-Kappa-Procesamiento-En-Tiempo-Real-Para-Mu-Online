#!/bin/bash
# gestor_proyecto.sh

# =======================================================================
# Funciones
# =======================================================================

funcion_de_ayuda() {
  echo "Uso: $0 OPCION [SERVICIO]"
  echo "OPCIONES:"
  echo "  instalar                          - Realiza docker compose up --build --no-start."
  echo "  instalar_iniciar                  - Instala el proyecto y inicia todos los servicios."
  echo "  iniciar_servicio                  - Inicia un servicio específico o todos (ALL)."
  echo "  apagar_servicio                   - Apaga un servicio específico o todos (ALL)."
  echo "  iniciar_consumer                  - Inicia el consumer de eventos."
  echo "  finalizar_consumer                - Finaliza el consumer de eventos."
  echo "  iniciar_generacion_eventos        - Inicia la generación de eventos del Mu Online."
  echo "  finalizar_generacion_eventos      - Apaga la generación de eventos del Mu Online."
  echo "  iniciar_procesamiento_streaming   - Inicia el procesamiento en streaming con Spark."
  echo "  finalizar_procesamiento_streaming - Finaliza el procesamiento en streaming con Spark."
  echo "  desinstalar                       - Elimina todos los servicios con sus volúmenes."
  echo "  ver_urls_webui                    - Muestra la URL de las WebUI."
  echo "  ver_info_contenedores             - Muestra información de los contenedores."
  echo ""
  echo "Nombre de servicios a utilizar: "
  echo "  mu_online, kafka_1, kafka_2, kafka_3, "
  echo "  spark_master, spark_worker_1, spark_worker_2, "
  echo "  spark_history_server, mongodb, mongo_express, ALL"
  echo "ALL referencia a todos los servicios mencionados." 
  echo ""
  echo "Ejemplos:"
  echo "  $0 instalar"
  echo "  $0 iniciar_servicio mu_online -> Inicia el 'servidor' de MuOnline."
  echo "  $0 apagar_servicio ALL -> Apaga todos los servicios."
  echo ""
  echo "ORDEN DE EJECUCIÓN PARA PROCESAR EVENTOS: "
  echo "  $0 iniciar_consumer                  "
  echo "  $0 iniciar_procesamiento_streaming   "
  echo "  $0 iniciar_generacion_eventos        "
  echo "  $0 finalizar_procesamiento_streaming "
  echo "  $0 finalizar_generacion_eventos      "
  echo "  $0 finalizar_consumer                "
  echo ""
  echo "IMPORTANTE: "
  echo "  El streaming fallará si el consumer no esta iniciado previamente."
  echo "  Por defecto, el consumer se inicia al iniciar el contenedor mu_online."
  echo "  "iniciar_consumer" verifica si el consumer está ejecutandose.  "
  echo "  Si el mismo esta en ejecución no lo ejecuta."
  echo ""
}


_verificar_carpetas_necesarias(){
  # Se verifica que existan las carpetas necesarias del proyecto
  # Algunas veces el .gitkeep puede no cargarse al repositorio
  local LISTA=("data/python/logs"
               "data/spark/logs" 
               "data/python/src/GameObjects/test/db_test")

  echo "INFO ::: Verificando que existan todas las carpetas necesarias ..." && sleep 0.3

  for RUTA in ${LISTA[@]}; do
    local RUTA_MKDIR="${DIR_PROYECTO}/${RUTA}"
    echo "  Verificando: ${RUTA_MKDIR}"
    mkdir -p "${RUTA_MKDIR}"
    if [[ $? -eq 0 ]]; then
      echo "  [OK]"
    else
      echo "  [FAIL]"
    fi
  done

  echo "INFO ::: Proceso finalizado!"
}


_actualizar_archivo_de_configuracion(){
  # ARGs $NOMBRE_PROPIEDAD_MODIFICAR $VALOR_A_ALMACENAR
  # NOTA: Archivo de configuración LOCAL.
  local PROPIEDAD_MODIFICAR=$1
  local VALOR_A_ALMACENAR=$2
  $SED -i "s/^${PROPIEDAD_MODIFICAR}=.*/${PROPIEDAD_MODIFICAR}=${VALOR_A_ALMACENAR}/" "$FILE_CONF"
}


_resetear_archivo_de_configuracion(){
  local PROPIEDADES=("INSTALADO")
  for prop in "${PROPIEDADES[@]}"; do
    _actualizar_archivo_de_configuracion "$prop" "0"
  done
}


_verificar_estado_salida(){
  # Verifica el stdout y permite actualizar el archivo (local) de configuración, en caso de éxito.
  # ARGs $ESTADO_STDOUT $MSG_EXITO $MSG_ERROR $PROPIEDAD_MODIFICAR $VALOR_A_ALMACENAR
  local ESTADO_STDOUT=$1
  local MSG_EXITO=$2
  local MSG_ERROR=$3

  if [[ $ESTADO_STDOUT -eq 0 ]]; then
    # Si hay que actualizar el archivo de configuración
    if [[ -n "$4" && -n "$5" ]]; then
      _actualizar_archivo_de_configuracion "$4" "$5"
    fi
    echo "$MSG_EXITO"
  else
    echo "$MSG_ERROR"
    exit 1
  fi
}


_obtener_nombre_del_contenedor() {
  local servicio=$1
  echo "${servicio}_${NOMBRE_PROYECTO}"
}


instalar() {
  if [[ $(grep '^INSTALADO=' "${FILE_CONF}" | cut -d'=' -f2) -eq 0 ]]; then
    echo "INFO ::: Instalando proyecto..."
    # Se verifica que existan las carpetas vacias del proyecto
    _verificar_carpetas_necesarias
    $DOCKER compose up --build --no-start
    _verificar_estado_salida "$?" "INFO ::: Instalación completada exitosamente" "ERROR ::: Error en la instalación." "INSTALADO" "1" # $ESTADO_STDOUT $MSG_EXITO $MSG_ERROR $PROPIEDAD_MODIFICAR $VALOR_A_ALMACENAR
  else 
    echo "INFO ::: El proyecto ya se encuentra instalado!"
  fi 
}


_ejecutar_script_contenedor(){
  # ARGs $NOMBRE_CONTENEDOR $DIR_SCRIPT $MSG_INICIAL $PROPIEDAD_MODIFICAR $VALOR_A_ALMACENAR $CANT_SEG_ESP_ANT_EJECUCION $CANT_SEG_ESP_DSP_EJECUCION
  # NOTA: DIR_SCRIPT Debe ser la ruta completa del script!

  local NOMBRE_CONTENEDOR=$1
  local DIR_SCRIPT=$2
  local MSG_INICIAL=$3
  local PROPIEDAD_MODIFICAR=$4
  local VALOR_A_ALMACENA=$5
  local CANT_SEG_ESP_ANT_EJECUCION=${6:-0} 
  local CANT_SEG_ESP_DSP_EJECUCION=${7:-1} 

  echo "${MSG_INICIAL}"
  sleep $CANT_SEG_ESP_ANT_EJECUCION
  $DOCKER exec -ti $NOMBRE_CONTENEDOR bash -c "${DIR_SCRIPT}"
  sleep $CANT_SEG_ESP_DSP_EJECUCION

  _verificar_estado_salida "$?" "  [OK]" "  [ERROR]" "${PROPIEDAD_MODIFICAR}" "${VALOR_A_ALMACENA}" # $ESTADO_STDOUT $MSG_EXITO $MSG_ERROR $PROPIEDAD_MODIFICAR $VALOR_A_ALMACENAR
}

_iniciar_contenedor(){
  # ARGS $NOMBRE_CONTENEDOR
  local NOMBRE_CONTENEDOR=$1

  # A diferencia de otros proyectos no hace falta ninguna configuración previa
  # Se mantiene esta función para extensibilidad en un futuro.

  $DOCKER start "$NOMBRE_CONTENEDOR"
}


iniciar_servicio() {
  # ARG $NOMBRE_SERVICIO
  local NOMBRE_SERVICIO=$1

  if [[ "$NOMBRE_SERVICIO" = "ALL" ]]; then
    echo "INFO ::: Iniciando todos los servicios..."
    for s in "${SERVICIOS[@]}"; do
      local CONTENEDOR=$(_obtener_nombre_del_contenedor "$s")
      echo "Iniciando $CONTENEDOR ..."
      sleep 2.5
      _iniciar_contenedor "$CONTENEDOR"
      _verificar_estado_salida "$?" "INFO ::: $CONTENEDOR iniciado" "ERROR ::: Error al iniciar $CONTENEDOR"
    done
  else
    if [[ " ${SERVICIOS[@]} " =~ " ${NOMBRE_SERVICIO} " ]]; then # La idea es verificar que el servicio sea válido
      local CONTENEDOR=$(_obtener_nombre_del_contenedor "$NOMBRE_SERVICIO")
      echo "INFO ::: Iniciando $CONTENEDOR ..."
      sleep 0.5
      _iniciar_contenedor "$CONTENEDOR"
      _verificar_estado_salida "$?" "INFO ::: $CONTENEDOR iniciado exitosamente" "ERROR ::: Error al iniciar $NOMBRE_SERVICIO"
    else
      echo "ERROR ::: Servicio no válido: $NOMBRE_SERVICIO"
      echo "INFO ::: Los servicios válidos son: ${SERVICIOS[*]}, ALL"
      exit 1
    fi
  fi
}


apagar_servicio() {
  # ARG $NOMBRE_SERVICIO
  local NOMBRE_SERVICIO=$1
  local SERVICIOS_EN_ORDEN=("${MU_ONLINE}" "${MONGODB}" "${KAFKA_1}" "${KAFKA_2}" "${KAFKA_3}" "${SPARK_HISTORY}" "${SPARK_WORKER_1}" "${SPARK_WORKER_2}" "${SPARK_MASTER}" "${MONGO_EXPRESS}")

  if [ "$NOMBRE_SERVICIO" = "ALL" ]; then
    echo "INFO ::: Apagando todos los servicios..."
    for s in "${SERVICIOS_EN_ORDEN[@]}"; do
      local CONTENEDOR=$(_obtener_nombre_del_contenedor "$s")
      echo "Apagando $CONTENEDOR..."
      sleep 0.5
      $DOCKER stop "$CONTENEDOR"
      _verificar_estado_salida "$?" "INFO ::: $CONTENEDOR apagado!" "ERROR ::: No se pudo apagar $CONTENEDOR (puede que no esté ejecutándose)"
    done
  else
    if [[ " ${SERVICIOS[@]} " =~ " ${NOMBRE_SERVICIO} " ]]; then
      local CONTENEDOR=$(_obtener_nombre_del_contenedor "$NOMBRE_SERVICIO")
      echo "INFO ::: Apagando $CONTENEDOR..."
      sleep 0.5
      $DOCKER stop "$CONTENEDOR"
      _verificar_estado_salida "$?" "INFO ::: $CONTENEDOR apagado exitosamente" "ERROR ::: No se pudo apagar $CONTENEDOR (puede que no esté ejecutándose)"
    else
      echo "ERROR ::: Servicio no válido: $NOMBRE_SERVICIO"
      echo "INFO ::: Los servicios válidos son: ${SERVICIOS[*]}, ALL"
      exit 1
    fi
  fi
}


instalar_iniciar(){
  instalar
  if [[ $(grep '^INSTALADO=' "${FILE_CONF}" | cut -d'=' -f2) -eq 1 ]]; then
    echo ""
    sleep 1
    iniciar_servicio "ALL"
    echo "INFO ::: Recuerde iniciar primero el procesamiento en streaming y luego de un minuto iniciar la generación de eventos!"
  else 
    echo "ERROR ::: No se puede iniciar los servicios. Algo falló en la instalación."
  fi 
}


desinstalar() {
  if [[ $(grep '^INSTALADO=' "${FILE_CONF}" | cut -d'=' -f2) -eq 1 ]]; then
    echo "INFO ::: Desinstalando proyecto y eliminando toda su información..."
    sleep 0.5
    $DOCKER compose down -v
    _verificar_estado_salida "$?" "INFO ::: Desinstalación completada exitosamente" "ERROR ::: Error en la desinstalación." 
    _resetear_archivo_de_configuracion
  else 
    echo "INFO ::: El proyecto ya se encuentra desistalado!"
  fi 
    
}


ver_urls_webui(){
  echo "Spark Master:"
  echo "    Spark UI: http://localhost:8080 | http://${IP_LOCAL}:8080 | http://${IP_SPARK_MASTER}:8080"
  echo "    Spark Jobs : http://localhost:4040 | http://${IP_LOCAL}:4040  | http://${IP_SPARK_MASTER}:4040"
  echo "        NOTA: Se debe estar ejecutando un JOB para que pueda visualizar la WebUI http://localhost:4040"
  echo ""
  echo "Spark Worker 1:"
  echo "    Spark WorkerUI: http://localhost:8081/"
  echo ""
  echo "Spark Worker 2:"
  echo "    Spark WorkerUI: http://localhost:8082/"
  echo ""
  echo "Mongo Express:"
  echo "    http://localhost:9000/ | http://${IP_LOCAL}:9000"
}


ver_info_contenedores(){
  echo "NOTA: Esta información no se basa en el docker-compose.yml si no en la versión original."
  echo "Si usted modificó el docker-compose.yml es posible que alguno de los datos (o todos) no le sea/n de utilidad." 
  echo ""
  echo "========================================="
  echo " Mu Online" 
  echo "========================================="
  echo "Nombre Contenedor: mu_online_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host: mu_online"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Spark Master"
  echo "========================================="
  echo "Nombre Contenedor: spark_master_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host: spark_master"
  echo "Versión: 3.5.7"
  echo "Puertos: 8080, 7070, 4040"
  echo "webUI: http://localhost:8080 | http://${IP_LOCAL}:8080 | http://${IP_SPARK_MASTER}:8080"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Spark Worker 1"
  echo "========================================="
  echo "Nombre Contenedor: spark_worker_1_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host: spark_worker_1"
  echo "Versión: 3.5.7"
  echo "Puerto: 8881"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Spark Worker 2"
  echo "========================================="
  echo "Nombre Contenedor: spark_worker_2_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host: spark_worker_2"
  echo "Versión: 3.5.7"
  echo "Puerto: 8082"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Kafka 1"
  echo "========================================="
  echo "Nombre Contenedor: kafka_1_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host:kafka-1"
  echo "Versión: 3.7.2"
  echo "Puerto: 29092"
  echo "Topic: game_events"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Kafka 2"
  echo "========================================="
  echo "Nombre Contenedor: kafka_2_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host:kafka-2"
  echo "Versión: 3.7.2"
  echo "Puerto: 39092"
  echo "Topic: game_events"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " Kafka 3"
  echo "========================================="
  echo "Nombre Contenedor: kafka_3_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host:kafka-3"
  echo "Versión:3.7.2"
  echo "Puerto: 49092"
  echo "Topic: game_events"
  echo "Volumen: SI"
  echo ""
  echo "========================================="
  echo " MongoDB"
  echo "========================================="
  echo "Nombre Contenedor: mongodb_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host: mongodb-1"
  echo "Versión: 8.0.9"
  echo "Puerto: 27017"
  echo "Volumen: SI"
  echo "Credenciales ROOT (no hay espacios):"
  echo "  user:root"
  echo "  password:proyecto_matias_alvarez"
  echo "Base De Datos: mu_online"
  echo "Colección: game_events"
  echo "URL: mongodb://root:proyecto_matias_alvarez@mongodb-1:27017/"
  echo ""
  echo "========================================="
  echo " Mongo Express"
  echo "========================================="
  echo "Nombre Contenedor: mongo_express_proyecto_proc_tiempo_real_matias_alvarez"
  echo "Nombre Host:mongo-express"
  echo "Versión: 1.0.2"
  echo "Puerto: 9000"
  echo "Volumen: NO"
  echo "WebUI: http://localhost:9000/ | http://${IP_LOCAL}:9000"
  echo ""
}

verificar_necesidad(){
  # ARGs $TIPO_NECESIDAD $VARIABLE $MSG_ERROR
  # IMPORTANTE: $TIPO_NECESIDAD PUEDE SER: "VERIFICAR_EXISTENCIA_ARCHIVO", "VERIFICAR_VALOR_NO_NULO"
  local TIPO_NECESIDAD="$1"
  local VARIABLE="$2"
  local MSG_ERROR="$3"
  local FALLO=0

  case "$TIPO_NECESIDAD" in
    VERIFICAR_EXISTENCIA_ARCHIVO)
      if [ ! -f "$VARIABLE" ]; then
        FALLO=1
      fi
      ;;
    VERIFICAR_VALOR_NO_NULO)
      if [ -z "$VARIABLE" ]; then  
        FALLO=1
      fi
      ;;
    *)
      echo "ERROR ::: Utilice 'VERIFICAR_EXISTENCIA_ARCHIVO' o 'VERIFICAR_VALOR_NO_NULO'."
      exit 1
      ;;
  esac 
  
  if [ $FALLO -eq 1 ]; then
    echo "$MSG_ERROR"
    exit 1
  fi
}

_verificar_script_ejecutandose_contenedor(){
  # ARGs $CONTENEDOR $NOMBRE 
  # IMPORTANTE: $NOMBRE debe ser el nombre exacto que aparece en top y 
  #              no puede tener simbolo de segundo plano (&) o otros.

  local CONTENEDOR=$1
  local NOMBRE=$2

  if "$DOCKER" exec "$CONTENEDOR" pgrep -f "$NOMBRE" > /dev/null 2>&1; then
    echo "0"  # Está ejecutándose

  else 
    echo "1"  # No está ejecutándose
  fi
}

_realizar_accion_contenedor(){
  # ARGs $CONTENEDOR $EVENTO[iniciar|cerrar] $ACCION_EJECUTAR $SEGUNDO_PLANO["&"|""]
  # NOTA: $SEGUNDO_PLANO solo puede ser el simbolo '&' que irá al final de $ACCION_EJECUTAR
  local CONTENEDOR=$1
  local EVENTO=${2:-"cerrar"}
  local ACCION_EJECUTAR=$3
  local SEGUNDO_PLANO=$4

  local EJECUTAR="${ACCION_EJECUTAR} ${SEGUNDO_PLANO}"

  if [[ $EVENTO == "cerrar" ]]; then
    if [[ $(_verificar_script_ejecutandose_contenedor "$CONTENEDOR" "$ACCION_EJECUTAR") == "0" ]]; then # $CONTENEDOR $NOMBRE 
      ${DOCKER} exec ${CONTENEDOR} pkill -f "$ACCION_EJECUTAR"
    fi
  elif [[ $EVENTO == "iniciar" ]]; then
    if [[ $(_verificar_script_ejecutandose_contenedor "$CONTENEDOR" "$ACCION_EJECUTAR") == "1" ]]; then
      ${DOCKER} exec ${CONTENEDOR} bash -c "$EJECUTAR"
    fi
  fi
}


# =======================================================================
# Bloque Principal
# =======================================================================

# =====================================
# Argumentos 
# =====================================
OPCION=$1
SERVICIO=${2:-""}

# =====================================
# Variables 
# =====================================

# IP
IP_LOCAL=$(hostname -I | awk '{print $1}')
IP_SPARK_MASTER=10.20.30.47

# Ubicación de comandos
SED=$(command -v sed)
verificar_necesidad "VERIFICAR_VALOR_NO_NULO" "$SED" "ERROR ::: El comando sed no está instalado." # ARGs $TIPO_NECESIDAD $VARIABLE $MSG_ERROR

DOCKER=$(command -v docker)
verificar_necesidad "VERIFICAR_VALOR_NO_NULO" "$DOCKER" "ERROR ::: El comando docker no está instalado." 

# Rutas
DIR_PROYECTO=$(dirname "$(realpath "$0")")
FILE_CONF="${DIR_PROYECTO}/conf.dat"
verificar_necesidad "VERIFICAR_EXISTENCIA_ARCHIVO" "${FILE_CONF}" "ERROR ::: No existe el archivo conf.dat. Vuelva a descargar el proyecto!"

# Prefijo de los contenedores
MU_ONLINE="mu_online"
KAFKA_1="kafka_1"
KAFKA_2="kafka_2"
KAFKA_3="kafka_3"
SPARK_MASTER="spark_master"
SPARK_WORKER_1="spark_worker_1"
SPARK_WORKER_2="spark_worker_2"
SPARK_HISTORY="spark_history_server"
MONGODB="mongodb"
MONGO_EXPRESS="mongo_express"

# Nombre del proyecto, utilizado para concatenar con el nombre del servicio
NOMBRE_PROYECTO="proyecto_proc_tiempo_real_matias_alvarez" # por ejemplo, "mu_online_proyecto_proc_tiempo_real_matias_alvarez"

SERVICIOS=("${KAFKA_1}" "${KAFKA_2}" "${KAFKA_3}" 
           "${MONGODB}" "${MU_ONLINE}" "${SPARK_MASTER}" 
           "${SPARK_WORKER_1}" "${SPARK_WORKER_2}" 
           "${SPARK_HISTORY}" "${MONGO_EXPRESS}"
           )

# Procesar opciones
case $OPCION in
  "instalar")
    instalar
    ;;
    
  "instalar_iniciar")
    instalar_iniciar
    ;;
    
  "iniciar_servicio")
    if [[ -z "$SERVICIO" ]]; then
      echo "ERROR ::: Se requiere especificar un servicio para 'iniciar_servicio'"
      echo ""
      funcion_de_ayuda
      exit 1
    fi
    iniciar_servicio "$SERVICIO"
    ;;
  "apagar_servicio")
    if [[ -z "$SERVICIO" ]]; then
      echo "ERROR ::: Se requiere especificar un servicio para 'apagar_servicio'"
      echo ""
      funcion_de_ayuda
      exit 1
    fi
    apagar_servicio "$SERVICIO"
    ;;
  "iniciar_consumer")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$MU_ONLINE")
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "iniciar" "python src/Consumer/consumer.py" "&" # ARGs $CONTENEDOR $EVENTO[iniciar|cerrar] $ACCION_EJECUTAR $SEGUNDO_PLANO["&"|""]
    echo "INFO ::: OK!" 
    ;;
  "finalizar_consumer")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$MU_ONLINE")
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "cerrar" "python src/Consumer/consumer.py"
    echo "INFO ::: OK!" 
    ;;
  "iniciar_generacion_eventos")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$MU_ONLINE")
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "iniciar" "python src/Consumer/consumer.py" "&" 
    echo "INFO ::: Si es la primera vez que inicia el proyecto y no utilizó la base de datos de /db/bd_creadas/con_jugadores_minimos_online/proyecto_matias_alvarez.db"
    echo "         Tenga en cuenta que el proyecto debe iniciar sesión a una cantidad de personajes y cuenta, tardando unos minutos."
    echo "         Si eliminó la base de datos, esta debe crearse desde 0, creando 5000 Cuentas con 0 a 5 Personajes y luego iniciará sesión de algunos."
    echo "         Por ende, este proceso llevará más tiempo de inicio de generación de eventos."
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "iniciar" "python src/Game.py"
    echo "INFO ::: OK! - Tenga en Cuenta que los eventos aparecen con delay. Visite Mongo Express para visualizar los datos almacenandos." 
    ;;
  "finalizar_generacion_eventos")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$MU_ONLINE")
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "cerrar" "python src/Game.py"
    echo "INFO ::: OK!" 
    ;;
  "iniciar_procesamiento_streaming")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$SPARK_MASTER")
    COMANDO_SPARK="/opt/spark/bin/spark-submit --master spark://10.20.30.47:7077 --driver-memory 2g --executor-memory 2g ../jobs/capa_procesamiento/mu_speed_layer.py"
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "iniciar" "$COMANDO_SPARK" "&" # ARGs $CONTENEDOR $EVENTO[iniciar|cerrar] $ACCION_EJECUTAR $SEGUNDO_PLANO["&"|""]
    echo "INFO ::: OK! Streaming iniciado en segundo plano!" 
    echo "INFO ::: Visualice los logs en localhost:8080 o consulte las tablas desde PySpark!"
    ;;
  "finalizar_procesamiento_streaming")
    NOMBRE_CONTENEDOR_COMPLETO=$(_obtener_nombre_del_contenedor "$SPARK_MASTER")
    _realizar_accion_contenedor "$NOMBRE_CONTENEDOR_COMPLETO" "cerrar" "python3 /opt/spark/jobs/capa_procesamiento/mu_speed_layer.py"
    echo "INFO ::: OK!" 
    ;;
  "desinstalar")
    desinstalar
    ;;
  "ver_urls_webui")
    ver_urls_webui
    ;;
  "ver_info_contenedores")
    ver_info_contenedores
    ;;
  *)
    echo "ERROR ::: Opción no válida: $OPCION"
    echo ""
    funcion_de_ayuda
    exit 1
    ;;
esac
