from sys import path, exit
from os.path import abspath, join, dirname
import signal
import time
import atexit

from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from delta import *

path.insert(0, abspath(join(dirname(__file__), '..'))) 
from utils.schemas import schemas 

def graceful_shutdown(signum=None, frame=None):
    '''Apagado seguro.'''

    print(f'\n{"="*50}')
    print('INFO ::: Iniciando shutdown graceful...')
    print(f"INFO ::: Hora: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Se verifica si ya no stream activos para apagar
    if not stream_activos:
        print('INFO ::: No hay streams activos, shutdown completado')
        if spark:
            spark.stop()
        exit(0)
    
    print(f'INFO ::: Streams activos a detener: {len(stream_activos)}')
    print(f'{"="*50}')
    
    # Se detienen todos los streams de manera ordenada
    streams_detenidos = 0
    for stream in stream_activos[:]:  # La copia es para evitar modificaciones durante iteración
        try:
            if stream.isActive:
                print(f'INFO ::: Deteniendo stream: {stream.name}')
                stream.stop()
                streams_detenidos += 1
            
            stream_activos.remove(stream) # Se elimina de la lista
        except Exception as e:
            print(f'ERROR ::: Deteniendo {stream.name}: {e}')
    
    print(f'INFO ::: Streams detenidos exitosamente: {streams_detenidos}')
    
    print('INFO ::: Guardando checkpoints...')
    # Esperamos a que los checkpoints se guarden.
    # Dependiendo de cada sistema puede modificar este valor para asegurarse que el tempo
    # de espera sea suficiente
    time.sleep(5)
    
    try:
        if spark:
            spark.stop()
            print('INFO ::: El Spark session fue detenido correctamente')
    except Exception as e:
        print(f'ERROR ::: Error al detener Spark: {e}')
    
    print('INFO ::: Apagado completado!')
    exit(0)

def registrar_manejador_de_apagado():
    '''
    Se registran múltiples casos, por ejemplo ctrl+c y kill.
    Si lo desea, puede extenderlo con mas casos. 
    Dado que estos son los utilizados en mi proyecto no agrego más.
    '''
    try:
        signal.signal(signal.SIGINT, graceful_shutdown)   # Ctrl+C
        signal.signal(signal.SIGTERM, graceful_shutdown)  # Comando Kill 
        print('INFO ::: Se registraron las señales SIGINT y SIGTERM!')
    except Exception as e:
        print(f'ERROR ::: No se pudieron registrar las señales: {e}')
    
    # Se registran el shutdown para cuando termine el proceso 
    atexit.register(graceful_shutdown)

def monitorear_streams():
    '''Monitorear salud de los streams periódicamente'''
    if not stream_activos:
        return
    
    # No puedo usar el método sum() ya que spark lo confunde con su propia función provista
    # Si bien esto se puede evitar llamando las funciones de spark a través de un alias como "F" 
    # junto al método en cuestión, no pierdo performance para mi proyecto de esta forma
    stream_activos_contados = len([stream for stream in stream_activos if stream.isActive])
    print(f'INFO ::: Estado streams: {stream_activos_contados}/{len(stream_activos)} activos')

    # Si se detecta que algún stream murió se detienen todos
    if stream_activos_contados < len(stream_activos):
        print('ERROR ::: Algunos streams se detuvieron inesperadamente, iniciando shutdown...')
        graceful_shutdown()

def iniciar_stream_con_monitoreo(df, tabla, ruta_checkpoint):
    '''
    Se inicia el stream con monitoreo incorporado.  
    '''
    try:
        stream = df.writeStream \
            .outputMode('update') \
            .foreachBatch(lambda df, epoch_id: escribir_en_delta(df, epoch_id, tabla)) \
            .option('checkpointLocation', ruta_checkpoint) \
            .queryName(f'stream_{tabla}') \
            .start()
        
        stream_activos.append(stream)
        print(f'INFO ::: Stream iniciado: {tabla}')
        return stream
        
    except Exception as e:
        print(f'ERROR ::: No se pudo iniciar el stream {tabla}: {e}')
        raise e

def escribir_en_delta(df, epoch_id, tabla):
    '''Función para escribir en Delta Lake'''
    try:
        if df is not None:
            # Se verifica si el df está vacío
            if df.rdd.isEmpty():
                print(f'INFO ::: Batch {epoch_id} para {tabla} está vacío, omitiendo escritura...')
                return
            
            print(f'INFO ::: Escribiendo batch {epoch_id} para {tabla} con {df.count()} filas')
            df.write \
                .format('delta') \
                .mode('append') \
                .option('mergeSchema', 'true') \
                .save(f'/delta/tables/metrics/{tabla}')
    except Exception as e:
        print(f'Error escribiendo batch {epoch_id} para {tabla}: {str(e)}')
        # No se re-lanza la excepción para evitar que falle todo el stream

def extraer_informacion_de_jugadores(df):
    '''Extrae información de personajes de cualquier campo que exista'''
    return df.select(
        col('evento_timestamp'),
        col('tipo_evento'),
        col('estado'),
        # Dada la estrategia explicada en el README, busco aquellos campos
        # que pueden encontrarse en mis eventos
        coalesce(
            get_json_object(col('value'), '$.personaje.id_personaje'),
            get_json_object(col('value'), '$.personaje_1.id_personaje'),
            get_json_object(col('value'), '$.personaje_2.id_personaje'),
            get_json_object(col('value'), '$.victimario.id_personaje'),
            get_json_object(col('value'), '$.victima.id_personaje'),
            get_json_object(col('value'), '$.personaje_pide_trade.id_personaje'),
            get_json_object(col('value'), '$.personaje_recibe_trade.id_personaje'),
            get_json_object(col('value'), '$.realiza.id_personaje'),
            get_json_object(col('value'), '$.recibe.id_personaje')
        ).alias('id_personaje'),
        
        coalesce(
            get_json_object(col('value'), '$.personaje.raza'),
            get_json_object(col('value'), '$.personaje_1.raza'),
            get_json_object(col('value'), '$.personaje_2.raza'),
            get_json_object(col('value'), '$.victimario.raza'),
            get_json_object(col('value'), '$.victima.raza')
        ).alias('raza'),
        
        coalesce(
            get_json_object(col('value'), '$.personaje.ubicacion'),
            get_json_object(col('value'), '$.personaje_1.ubicacion'),
            get_json_object(col('value'), '$.personaje_2.ubicacion'),
            get_json_object(col('value'), '$.mapa'),
            get_json_object(col('value'), '$.mapa_original'),
            get_json_object(col('value'), '$.mapa_nuevo'),
            get_json_object(col('value'), '$.ubicacion')
        ).alias('mapa')
    ).filter(col('id_personaje').isNotNull())


def main():
    global spark, stream_activos
    
    print('INFO ::: Iniciando...')
    
    spark = SparkSession.builder \
        .appName('MuOnlineRealTimeMetrics') \
        .config('spark.sql.extensions', 'io.delta.sql.DeltaSparkSessionExtension') \
        .config('spark.sql.catalog.spark_catalog', 'org.apache.spark.sql.delta.catalog.DeltaCatalog') \
        .config('spark.sql.adaptive.enabled', 'false') \
        .config('spark.sql.streaming.stateStore.stateSchemaCheck', 'false') \
        .config('spark.sql.warehouse.dir', '/delta/tables') \
        .config('spark.delta.logStore.class', 'org.apache.spark.sql.delta.storage.HDFSLogStore') \
        .getOrCreate()

    # Como buena práctica gestiono las formas de apagado
    # Ya sea que falle el script o decida ser apagado
    # los datos son almacenados y luego se cierra la aplicación
    registrar_manejador_de_apagado()

    print('INFO ::: Conectandose a Kafka...')

    kafka_df = spark \
        .readStream \
        .format('kafka') \
        .option('kafka.bootstrap.servers', 'kafka-1:19092,kafka-2:19092,kafka-3:19092') \
        .option('subscribe', 'game_events') \
        .option('startingOffsets', 'latest') \
        .option('failOnDataLoss', 'false') \
        .load()


    print('INFO ::: Parseando datos de Kafka...')

    df_kafka_parseado = kafka_df.select(
        col('key').cast('string'),
        from_json(col('value').cast('string'), schemas.base_schema).alias('data'),
        col('timestamp').cast('timestamp').alias('kafka_timestamp')
    ).select(
        col('data.*'),
        col('kafka_timestamp')
    )

    df_actividad_jugadores = kafka_df.select(
        col('value').cast('string'),
        from_json(col('value').cast('string'), schemas.base_schema).alias('data'),
        col('timestamp').cast('timestamp').alias('kafka_timestamp')
    ).select(
        col('data.*'),
        col('value'),
        col('kafka_timestamp')
    ).transform(extraer_informacion_de_jugadores)

    # Se convierte el evento_timestamp de double a timestamp
    df_actividad_jugadores = df_actividad_jugadores.withColumn(
        'evento_timestamp', 
        from_unixtime(col('evento_timestamp')).cast('timestamp')
    )

    df_kafka_parseado = df_kafka_parseado.withColumn(
        'evento_timestamp', 
        from_unixtime(col('evento_timestamp')).cast('timestamp')
    )

    print('Configurando métricas en tiempo real...')

    # Jugadres online últimos 5 minutos
    jugadores_online_5min = df_actividad_jugadores \
        .withWatermark('evento_timestamp', '10 minutes') \
        .groupBy(
            window(col('evento_timestamp'), '5 minutes')
        ) \
        .agg(
            approx_count_distinct('id_personaje').alias('jugadores_unicos'),
            count('id_personaje').alias('total_eventos')
        ) \
        .select(
            col('window.start').alias('ventana_inicio'),
            col('window.end').alias('ventana_fin'),
            col('jugadores_unicos'),
            col('total_eventos')
        )

    # Eventos por tipo últimos 10 minutos
    eventos_por_tipo_10min = df_kafka_parseado \
        .withWatermark('evento_timestamp', '15 minutes') \
        .groupBy(
            window(col('evento_timestamp'), '10 minutes'),
            col('tipo_evento')
        ) \
        .agg(
            count('*').alias('cantidad_eventos'),
            sum(when(col('estado') == 'success', 1).otherwise(0)).alias('exitosos'),
            sum(when(col('estado') == 'fail', 1).otherwise(0)).alias('fallidos')
        ) \
        .select(
            col('window.start').alias('ventana_inicio'),
            col('window.end').alias('ventana_fin'),
            col('tipo_evento'),
            col('cantidad_eventos'),
            col('exitosos'),
            col('fallidos')
        )

    # Mapas activos últimos 15 minutos
    mapas_activos_15min = df_actividad_jugadores \
        .withWatermark('evento_timestamp', '20 minutes') \
        .filter(col('mapa').isNotNull()) \
        .groupBy(
            window(col('evento_timestamp'), '15 minutes'),
            col('mapa')
        ) \
        .agg(
            approx_count_distinct('id_personaje').alias('jugadores_unicos'),
            count('*').alias('total_eventos')
        ) \
        .select(
            col('window.start').alias('ventana_inicio'),
            col('window.end').alias('ventana_fin'),
            col('mapa'),
            col('jugadores_unicos'),
            col('total_eventos')
        )

    # Distribución de las razas 
    distribucion_de_razas = df_actividad_jugadores \
        .withWatermark('evento_timestamp', '10 minutes') \
        .filter(col('raza').isNotNull()) \
        .groupBy(
            window(col('evento_timestamp'), '5 minutes', '1 minute'),  # Ventana deslizante cada 1 minuto
            col('raza')
        ) \
        .agg(
            approx_count_distinct('id_personaje').alias('cantidad_jugadores')
        ) \
        .select(
            col('window.start').alias('ventana_inicio'),
            col('window.end').alias('ventana_fin'),
            col('raza'),
            col('cantidad_jugadores')
        )

    # Stream Debug en consola, puede descomentarlo y/o agregar mas stream
    # sirve como ayuda al momento de ejecutar y ver en la terminal como avanza
    # debug_consola = jugadores_online_5min.writeStream \
    #     .outputMode('update') \
    #     .format('console') \
    #     .option('truncate', 'false') \
    #     .queryName('debug_consola') \
    #     .start()

    try:
        
        query1 = iniciar_stream_con_monitoreo(
            jugadores_online_5min, 
            'online_players_5min', 
            '/checkpoints/metrics/online_players_5min'
        )
        
        query2 = iniciar_stream_con_monitoreo(
            eventos_por_tipo_10min, 
            'events_by_type_10min', 
            '/checkpoints/metrics/events_by_type_10min'
        )
        
        query3 = iniciar_stream_con_monitoreo(
            mapas_activos_15min, 
            'active_maps_15min', 
            '/checkpoints/metrics/active_maps_15min'
        )
        
        query4 = iniciar_stream_con_monitoreo(
            distribucion_de_razas, 
            'race_distribution_current', 
            '/checkpoints/metrics/race_distribution_current'
        )

        ## Se agrega el stream de consola a la lista de monitoreo
        ## Descomentelo, en caso que haya descomentado debug_consola
        # stream_activos.append(debug_consola)

        contador = 0
        while any(stream.isActive for stream in stream_activos):
            contador += 1
            if contador % 10 == 0:  # Log cada 5 minutos (30s * 10 = 5min)
                print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Monitoreo #{contador}")
                monitorear_streams()
            time.sleep(30)  # Se veifica cada 30 segundos
            
        print('INFO ::: Todos los streams se detuvieron naturalmente')
            
    except Exception as e:
        print(f'ERROR ::: Error crítico: {e}')
        import traceback
        traceback.print_exc()
        graceful_shutdown()

if __name__ == '__main__':
    stream_activos = []
    spark = None
    main()