# Se descarga la imagen oficial Spark 3.5.7 con python3 
FROM spark:3.5.7-scala2.12-java17-python3-ubuntu

# Se establece las variables de entornos necesarias para 
# ciertos caso de spark-submit
ENV IVY2_HOME=/tmp/.ivy2
ENV SPARK_LOCAL_DIRS=/tmp/spark

# Se copian las dependencias 
COPY ./data/spark/libs/3.5.7/*.jar /opt/spark/jars/

# Se cambia al usuario root para realizar ciertas acciones
USER root 

# Se instala dela-spark, sin descargar pyspark ni otras dependencias
RUN pip install delta-spark==3.3.2 --no-deps

# Se actualizan los privilegios para el usuario de los scripts jars
# Esto es de importancia para aquellos jars copiados al contenedor
RUN chown -R spark:spark /opt/spark/jars

# Se crean las carpetas checkpoints necesarias

# Si bien esta sintaxis funcio para este tipo de imágenes
# Por buena práctica voy a utilizar una versión mas redundante
# RUN mkdir -p \
#     /checkpoints/metrics/active_maps_15min/{commits,offsets,sources,state} \
#     /checkpoints/metrics/events_by_type_10min/{commits,offsets,sources,state} \
#     /checkpoints/metrics/online_players_5min/{commits,offsets,sources,state} \
#     /checkpoints/metrics/race_distribution_current/{commits,offsets,sources,state}

RUN mkdir -p \
    /checkpoints/metrics/active_maps_15min/commits \
    /checkpoints/metrics/active_maps_15min/offsets \
    /checkpoints/metrics/active_maps_15min/sources \
    /checkpoints/metrics/active_maps_15min/state \
    /checkpoints/metrics/events_by_type_10min/commits \
    /checkpoints/metrics/events_by_type_10min/offsets \
    /checkpoints/metrics/events_by_type_10min/sources \
    /checkpoints/metrics/events_by_type_10min/state \
    /checkpoints/metrics/online_players_5min/commits \
    /checkpoints/metrics/online_players_5min/offsets \
    /checkpoints/metrics/online_players_5min/sources \
    /checkpoints/metrics/online_players_5min/state \
    /checkpoints/metrics/race_distribution_current/commits \
    /checkpoints/metrics/race_distribution_current/offsets \
    /checkpoints/metrics/race_distribution_current/sources \
    /checkpoints/metrics/race_distribution_current/state 

# Se da permisos a la carpeta checkpoint
RUN chmod -R 777 /checkpoints

# Se le da privilegios al usuario spark a la carpeta checkpoint
RUN chown -R spark:spark /checkpoints

# Se crea las carpetas para Delta Lake
RUN mkdir -p /delta/tables/metrics/active_maps_15min/_delta_log
RUN mkdir -p /delta/tables/metrics/events_by_type_10min/_delta_log
RUN mkdir -p /delta/tables/metrics/online_players_5min/_delta_log
RUN mkdir -p /delta/tables/metrics/race_distribution_current/_delta_log
      
# Se da permisos al usuario spark y se cambian los privilegios 
RUN chown -R spark:spark /delta
RUN chmod -R 755 /delta

# Se cambia al usuario spark
# De esta forma no usamos el usuario root cada vez que iniciamos el contenedor
USER spark