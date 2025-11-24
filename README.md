# **Enterprise Streaming Platform - Arquitectura Kappa: Procesamiento En Tiempo Real Para Mu Online**

Hola a todos, bienvenido a otro proyecto más de ingeniería de datos esta vez enfocado en la generación, gestión y procesamiento de eventos en streaming a través de una arquitectura Kappa.  

> [!IMPORTANT]   
> Este proyecta esta enfocado para organizaciones que enfrentan desafíos críticos en la transformación de flujos masivos de datos operativos en inteligencia empresarial accionable en tiempo real.      
> Empresas que dependen de plataformas digitales y sistemas transaccionales sufren consecuencias directas por la incapacidad de procesar eventos en tiempo real como: pérdida de oportunidades de monetización por falta de personalización inmediata, experiencias de usuario subóptimas que impactan retención, toma de decisiones reactiva basada en datos históricos en lugar de insights actualizados, e ineficiencias operativas por arquitecturas batch tradicionales que introducen latencias de horas o días.      
> El status quo de procesamiento por lotes limita la capacidad de reaccionar a patrones emergentes y comportamientos críticos, mientras la falta de escalabilidad en sistemas monolíticos impide manejar picos de carga impredecibles, resultando en pérdida de datos valiosos y erosión de la ventaja competitiva.     
> Si bien en este proyecto realizamos las operaciones en streaming para el juego Mu Online, todos los fundamentos de diseño, arquitectónicos, de implementación y estrategias de procesamiento son extrapolable a cualquier otro caso de uso.    

La idea es realizar un proyecto end-to-end desde la creación de un simulador de eventos coherente basado en el juego de rol Mu Online para poder gestionar y procesar sus eventos a través de Apache Spark, utilizando como broker de mensajería Apache Kafka y como bases de datos: SQLite (base de datos operativa del simulador), MongoDB (almacén de eventos) y Delta Lake a través de delta-spark para el almacenamiento de los eventos procesados en streaming.     

Se diseñarán e implementarán los distintos modelos de datos necesarios para cada etapa, empezando por la operativa, de eventos y por último streaming.  
Para este proyecto se opta por la gestión propia de un pseudo-ORM abstrayendo la información en objetos python para la interacción con la base de datos operativa.  
La realización del simulador seguirá un enfoque real y profesional, deberá ser robusto, eficiente, extensible, auditable, escalable y realizado con patrones de diseño adecuados.   
Bajo esta premisa se desarrollará e implementará un nuevo enfoque de caché (utilizado en mis proyectos) a través de python usando una estrategia basado en LRU, también se implementarán test unitarios y de integridad para asegurar el correcto funcionamiento de todo el sistema.   
Desde la auditabilidad se desarrollará un logger de tipo asíncrono que permita la correcta auditabilidad de todo el sistema permitiendo definir el nivel de detalle como el tipo de formato final, a la vez que se almacenan los datos sin afectar al rendimiento.     
Tendremos como objetivo que el sistema sea escalable y redundante en el caso que sea necesario, se implementará varios nodos que serán configurados de forma correcta para funcionar juntos.   
Por el lado de la transmisión de los datos se implementará una solución en Kafka a través de 3 nodos usando su modo aislado, es decir, se utilizará el nuevo protocolo de KRAFT eliminando la dependencia con zookeeper simplificando de esta forma nuestra arquitectura.     
El esquema de los eventos enviados a cada nodo será definido por distintos tipos de Responses.   
Por el lado de spark utilizaremos un nodo maestro y dos nodos workers para llevar a cabo el procesamiento de datos en streaming a través de structured streaming.
Como en todos mis proyectos cada área/script/módulo será documentada y se dejarán explicativos en caso que se quieran extender las soluciones realizadas.    
Por último, todos los servicios serán desplegados a través de docker y podrán ser ejecutados a través de un gestor del proyecto.   

> [!TIP]  
> Si es la primera vez que lees alguno de mis proyectos, me presento (caso contrario, puede ir directamente a la [**Tabla De Contenido**](#tabla-de-contenido)).      
> Soy Matías Alvarez, Ingeniero de Datos con experiencia en diseñar e implementar arquitecturas de datos end-to-end.      
> Mi trayectoria abarca desde arquitecturas ETL, Data Warehousing corporativo (CIF, Kimball, Data Vault) hasta plataformas Big Data distribuidas, siempre buscando transformar datos crudos en activos estratégicos con alto impacto medible. También realizo consultorías a pequeñas empresas que quieren empezar a gestionar su infraestructura de datos o mejorar lo ya realizado.   
> No solo he realizado soluciones con enfoque corporativo, también he realizado modelados de datos para juegos móviles y dado clases particulares para materias de programación, donde he guiado a estudiantes no solo hacia la comprensión de conceptos técnicos, sino hacia el autoconocimiento de sus propios procesos de aprendizaje, capacitándolos para alcanzar sus metas académicas y desarrollar una base sólida para su crecimiento profesional continuo.   
>   
> Considero que para entender un poco mejor mis proyectos es importante entender mi filosofía en este mundo de data engineering.   
> Para mí, la ingeniería de datos va más allá de ETLs y transformaciones.    
> Es un ejercicio de creatividad técnica metódica donde cada componente arquitectónico debe cumplir tres principios fundamentales:
> - Resolución Elegante de Problemas:     
>   No se trata solo de mover datos, sino de diseñar soluciones que escalen, se mantengan y evolucionen.    
>   Desafíos de performance, requisitos de latencia, calidad de los datos, entre otros son una oportunidad para innovar dentro de parámetros técnicos sólidos.
> - Linaje como Narrativa:     
>   El recorrido de los datos desde su origen hasta el insight accionable cuenta una historia.    
>   Documento meticulosamente cada transformación porque entiendo que la transparencia en el procesamiento es lo que convierte datos en información confiable.    
> - La Belleza de los Detalles:    
>    Esas pequeñas decisiones que a primera vista parecen insignificantes como una política de caching, una estrategia de indexación, un algoritmo de deduplicación, son las que en conjunto determinan si una arquitectura es meramente funcional o realmente excepcional.
>   
> Otra cosa que te encontrarás en mis proyectos es la forma de realizarlos, notarás que la documentación es tan importante como el código mismo.       
> He navegado por muchos repositorios que se limitaban a ser "un puñado de código" donde eran funcionales técnicamente, pero mudos narrativamente.     
> No revelaban el razonamiento detrás de las decisiones, no explicaban el "por qué" de cada arquitectura, el cómo se resolvieron los desafíos de rendimiento, o el para qué de cada transformación de datos.     
> Me parece paradójico que en una era con herramientas que facilitan más que nunca que "hablemos el mismo idioma técnico", parece que nos estamos alejando del significado detrás del código.     
> Por eso en cada proyecto me esfuerzo por:      
> - Contextualizar el problema de negocio antes de presentar la solución técnica.     
> - Realizar una implementación teórica fundamental relacionado a los temas de interés del proyecto que puede ser al inicio o en la sección especifica de una tecnología.       
>  Para evitar redundancias simplemente se hace una única vez en el proyecto más representativo, y utilizo etiquetas !TIP para referenciarlos cruzadamente, evitando redundancias y garantizando coherencia.    
> - Implementar una tabla de contenido que le permita observar lo realizado en el proyecto y le permita ir a la sección de su interés.     
> - Exponer mi proceso de pensamiento: por qué esta tecnología, por qué este enfoque.
> - Incluir evidencias visuales del funcionamiento para diferentes audiencias porque sé que no todos podrán o querrán clonar y ejecutar el código.     
> - Trazar el linaje completo desde el dato crudo hasta el insight accionable con transparencia y rigor.
> - Mencionar los aciertos, desaciertos, soluciones funcionales antes que elegantes (como excepción) y los desafíos superados.       
>    
> En cada uno de mis proyectos hay una historia de resolución de problemas donde los datos son el protagonista.    
> Siéntete libre de explorar, y ojalá encuentres tanto valor en leer estos proyectos como yo en crearlos.    

> [!IMPORTANT]   
> GitHub presenta limitaciones en la carga de imágenes en READMEs.       
> Esto hace que no se puedan visualizar todas las fotos del proyecto, que son un complemento importante para explicar y desarrollar el mismo.        
> Mi solución fue cargarlas a un servicio de hosting externo y utilizar las URLs para incrustarlas en el README.     
> Esto hace que las imágenes funcionen en su mayoría pero hay algunos pocos casos donde se visualiza con pequeñas porciones de fondos blancos.       
> Para esos casos, puede abrir la imagen en una nueva pestaña.    
> Se deja un link en la parte inferior o superior de la imagen bajo la leyenda "Link Imagen".    
> En el caso que se borraran las imagenes desde el host puede buscar su versión análoga en la carpeta de imágenes/images.
> Véra que la parte final de la URL tiene definido el mismo nombre en la carpeta en cuestión.
>
> Mi recomendación es descargar el proyecto y visualizar el README usando una función de previsualización, por ejemplo en Visual Studio Code puede utilizar CTRL+SHIFT+V o su correspondiente combinación definida, de esta forma podrá visualizar todo el contenido y probar el proyecto.
>   
> Encontrará que en el README tendrá dos versiones de carga de imágenes:        
> - Una comentada que hace referencia a la versión en ./images.     
> - La utilizada que hace referencia a la URL externa de la imagen.         
>     
> Puede utilizar la versión local en caso que la segunda opción falle o no tenga internet.

## **Tabla De Contenido**
- [**Fundamentos Del Proyecto**](#fundamentos-del-proyecto)
    - [**Objetivos**](#objetivos)
    - [**Tecnologías utilizadas**](#tecnologías-utilizadas)
    - [**Arquitectura Del Proyecto**](#arquitectura-del-proyecto)
    - [**Arquitectura De Carpetas**](#arquitectura-de-carpetas)
- [**Entendiendo El Juego Mu Online**](#entendiendo-el-juego-mu-online)
    - [**Clases/Razas**](#clasesrazas)
    - [**Mecánicas Generales**](#mecánicas-generales)
        - [**Niveles** ](#niveles)
        - [**Estadísticas (Stats)**](#estadísticas-stats)
        - [**Reset**](#reset)
        - [**Mapas**](#mapas)
        - [**Items**](#items)
        - [**Chaos Machine**](#chaos-machine)
    - [**Estados**](#estados)
        - [**De Sesión**](#estados)
        - [**De Personaje**](#estados)
            - [**Normal**](#estados)
            - [**Asesino**](#estados)
            - [**Héroe**](#estados)
    - [**Eventos Del Juego**](#eventos-del-juego)
        - [**Blood Castle**](#eventos-del-juego)
        - [**Devil Square**](#eventos-del-juego)
        - [**Chaos Castle**](#eventos-del-juego)
        - [**Castle Siege**](#eventos-del-juego)
        - [**Golden Invasion**](#eventos-del-juego)
- [**Modelado de Datos**](#modelado-de-datos)
   - [**Base De Datos Operativa: SQLite3**](#base-de-datos-operativa-sqlite3)
        - [**Tablas**](#tablas)
            - [**tbl_cuenta**](#tablas)
            - [**tbl_personaje**](#tablas)
            - [**tbl_guild_info**](#tablas)
            - [**tbl_guild_members**](#tablas)
    - [**Almacén de Eventos: MongoDB**](#base-de-datos-para-eventos-mongodb)
    - [**Base de Datos Para Streaming: Delta Lake**](#base-de-datos-para-streaming-delta-lake)
- [**Desarrollando el simulador de MuOnline**](#desarrollando-el-simulador-de-muonline)
    - [**Modelando Los Objetos Del Juego**](#modelando-los-objetos-del-juego)
        - [**Abstracciones Base**](#enumspy)
            - [**Enumeraciones**](#enumspy)
            - [**Clase Base Para Los Modelos**](#basepy)
        - [**Modelos**](#cuenta-cuentapy)
            - [**Cuenta**](#cuenta-cuentapy)
                - [**Atributos**](#atributos-de-una-cuenta)
                - [**Cómo Asignar Personajes A Una Cuenta**](#cómo-asignar-personajes-a-una-cuenta)
                    - [**Estrategías Válidas**](#cómo-asignar-personajes-a-una-cuenta)
                        - [**Utilizando el método provisto por la clase**](#cómo-asignar-personajes-a-una-cuenta)
                        - [**Por Argumento**](#cómo-asignar-personajes-a-una-cuenta)
                    - [**Estrategías No Válidas**](#cómo-asignar-personajes-a-una-cuenta)
                        - [**Asignando directamente**](#cómo-asignar-personajes-a-una-cuenta)
                    - [**Tipos Aceptados**](#cómo-asignar-personajes-a-una-cuenta)
                        - [**Instancia Personaje**](#cómo-asignar-personajes-a-una-cuenta)
                        - [**ID del Personaje**](#cómo-asignar-personajes-a-una-cuenta)
                - [**Funcionalidades De Una Cuenta**](#funcionalidades-de-una-cuenta)
                - [**Aleatorizar Datos De Una Cuenta**](#aleatorizar-datos-de-una-cuenta)
                - [**Recomendaciones De Uso**](#recomendaciones-de-uso)
            - [**Personaje**](#personaje-personajepy)
                - [**Atributos**](#atributos)
                - [**Argumentos**](#argumentos)
                - [**Funcionalidades De Un Personaje**](#funcionalidades-de-un-personaje)
                - [**Aleatoriedad**](#aleatoriedad)
        - [**Utilidades**](#utilidades)
            - [**Utilidades Varias: utils.py**](#utilidades)
            - [**Constantes: constants.py**](#utilidades)
            - [**Aleatoriedad: Dado.py**](#utilidades)
            - [**Esquemas: Schema.py**](#utilidades)
            - [**Definición de Errores: ErrorTypes.py**](#utilidades)
            - [**Decoradores: decoradores.py**](#utilidades)
            - [**Logger Asincrono Rendimiento+Auditabilidad: logger.py**](#utilidades)
- [**Resolución de problemas a través de logs - Ejemplo práctico**](#resolución-de-problemas-a-través-de-logs---ejemplo-práctico)
- [**Sistema caché: ServerManager**](#sistema-caché-servermanager)
    - [**Estructura y Funcionalidades**](#estructura-y-funcionalidades)
        - [**LRUObject**](#estructura-y-funcionalidades)
        - [**ServerManager**](#estructura-y-funcionalidades)
- [**Capa de acceso a los Datos: Driver.py**](#capa-de-acceso-a-los-datos-driverpy)
    - [**Convenciones de Nomenclatura**](#convenciones-de-nomenclatura)
    - [**Funcionalidades De Driver**](#funcionalidades-de-driver)
        - [**Métodos Generales**](#funcionalidades-de-driver)
        - [**Métodos Base**](#funcionalidades-de-driver)
        - [**Métodos Setters**](#funcionalidades-de-driver)
        - [**Métodos Getters**](#funcionalidades-de-driver)
        - [**Métodos De Verificación**](#funcionalidades-de-driver)
        - [**Métodos privados**](#funcionalidades-de-driver)
- [**Coherencia y Lógica Para El Simulador**](#coherencia-y-lógica-para-el-simulador)
    - [**Crear una Cuenta**](#coherencia-y-lógica-para-el-simulador)
    - [**Crear un Personaje**](#coherencia-y-lógica-para-el-simulador)
    - [**Establecer una Cuenta en la base de datos**](#coherencia-y-lógica-para-el-simulador)
    - [**Establecer un Personaje en una Cuenta**](#coherencia-y-lógica-para-el-simulador)
    - [**Crear una guild**](#coherencia-y-lógica-para-el-simulador)
    - [**Unirse a una guild**](#coherencia-y-lógica-para-el-simulador)
    - [**Eliminar una guild**](#coherencia-y-lógica-para-el-simulador)
    - [**Establecer estado de Sesión**](#coherencia-y-lógica-para-el-simulador)
        - [**Cuenta**](#coherencia-y-lógica-para-el-simulador)
            - [**Offline**](#coherencia-y-lógica-para-el-simulador)
            - [**Online**](#coherencia-y-lógica-para-el-simulador)
            - [**Ban**](#coherencia-y-lógica-para-el-simulador)
        - [**Personaje**](#coherencia-y-lógica-para-el-simulador)
            - [**Offline**](#coherencia-y-lógica-para-el-simulador)
            - [**Online**](#coherencia-y-lógica-para-el-simulador)
            - [**Ban**](#coherencia-y-lógica-para-el-simulador)
    - [**Eliminar un Personaje**](#coherencia-y-lógica-para-el-simulador)
    - [**Eliminar una Cuenta**](#coherencia-y-lógica-para-el-simulador)
- [**Estructura De Respuestas: ResponseTypes**](#responsetypes)
    - [**Response**](#responsetypes)
    - [**ResponseCuenta**](#responsetypes)
    - [**ResponsePersonaje**](#responsetypes)
    - [**ResponseGuild**](#responsetypes)
- [**Generación de Eventos: GameEvents.py**](#generación-de-eventos-gameeventspy)
    - [**Eventos y Sus Necesidades**](#eventos-y-sus-necesidades)
        - [**Evento 1: Subir Nivel**](#evento-1-subir-nivel)
        - [**Evento 2: Hacer Reset**](#evento-2-hacer-reset)
        - [**Evento 3: Pedir Trade**](#evento-3-pedir-trade)
        - [**Evento 4: Pedir Party**](#evento-4-pedir-party)
        - [**Evento 5: Cambiar Mapa**](#evento-5-cambiar-mapa)
        - [**Evento 6: Escribir Chat**](#evento-6-escribir-chat)
        - [**Evento 7: Escribir Post**](#evento-7-escribir-post)
        - [**Evento 8: Escribir por Privado**](#evento-8-escribir-por-privado)
        - [**Evento 9: Asesinar a Jugador**](#evento-9-asesinar-a-jugador)
        - [**Evento 10: Ingresar Evento Del Servidor**](#evento-10-ingresar-evento-del-servidor)
        - [**Evento 11: Iniciar Quest Evolución**](#evento-11-iniciar-quest-evolución)
        - [**Evento 12: Crear Arma Chaos**](#evento-12-crear-arma-chaos)
        - [**Evento 13: Perder Arma Chaos**](#evento-13-perder-arma-chaos)
        - [**Evento 14: Utilizar Baúl**](#evento-14-utilizar-baúl)
        - [**Evento 15: Obtener Zen**](#evento-15-obtener-zen)
        - [**Evento 16: Atacar Otro PJ**](#evento-16-atacar-otro-pj)
        - [**Evento 17: Desconexión Involuntaria**](#evento-17-desconexión-involuntaria)
        - [**Evento 18: Cambiar Jugador**](#evento-18-cambiar-jugador)
        - [**Evento 19: Borrar Personaje**](#evento-19-borrar-personaje)
        - [**Evento 20: Crear Cuenta**](#evento-20-crear-cuenta)
        - [**Evento 21: Enviar Duelo**](#evento-21-enviar-duelo)
        - [**Eventos 22-23: Anunciar [Inicio/Fin] Dorados**](#eventos-22-23-anunciar-iniciofin--invasión-de-dorados)
        - [**Evento 24: Denunciar Jugador**](#evento-24-denunciar-jugador)
        - [**Evento 25: Subir Nivel Objeto**](#evento-25-subir-nivel-objeto)
        - [**Evento 26: Sin Éxito Subir Nivel Objeto**](#evento-26-sin-éxito-subir-nivel-objeto)
        - [**Evento 27: Comprar NPC**](#evento-27-comprar-npc)
        - [**Evento 28: Iniciar Evento Admin**](#evento-28-iniciar-evento-admin)
        - [**Evento 29: Crear Guild**](#evento-29-crear-guild)
        - [**Evento 30: Unirse Guild**](#evento-30-unirse-guild)
        - [**Evento 31: Inicio Sesión Cuenta**](#evento-31-inicio-sesión-cuenta)
        - [**Evento 32: Inicio Sesión Personaje**](#evento-32-inicio-sesión-personaje)
        - [**Evento 33: Crear Personaje**](#evento-33-crear-personaje)
    - [**Crear nuevos eventos**](#crear-nuevos-eventos)
- [**Ejecución Del Simulador: Game.py**](#ejecución-del-simulador-gamepy)
- [**Tests Unitarios y De Integración**](#tests-unitarios-y-de-integración)
- [**Variables De Entorno Para El Contenedor**]()
- [**Apache Kafka**](#apache-kafka)
    - [**Breve Resumen Teórico**](#apache-kafka)
    - [**Implementación del Cluster con KRAFT**](#implementación-del-cluster-con-kraft)
- [**Visualización De Datos**](#visualización-para-sqlite3-y-mongodb)
    - [**Scripts**](#visualización-para-sqlite3-y-mongodb)
    - [**Mongo Express**](#visualización-para-sqlite3-y-mongodb) 
- [**Apache Spark**](#apache-spark)
    - [**Breve Resumen Teórico**](#apache-spark)
    - [**Implementación Del Cluster**](#implementación-del-cluster)
    - [**Problemas y Soluciones**](#problemas-y-soluciones)
        - [**Detección De Host Maestro Inválido**](#detección-de-host-maestro-inválido)
        - [**Dependencias Y Problemas Versiones Nuevas**](#dependencias-y-problemas-versiones-nuevas)
    - [**Diseñando El Procesamiento Con Structured Streaming**](#diseñando-el-procesamiento-con-structured-streaming)
- [**Gestor Del Proyecto**](#gestor-del-proyecto)
- [**Ejecución Del Proyecto**](#ejecución-del-proyecto)
    - [**¿Qué hacer si todo sale mal?**](#qué-hacer-si-todo-sale-mal)
- [**Conclusiones**](#conclusiones)
- [**Otros Proyectos**](#otros-proyectos)

## **Fundamentos del Proyecto**

### **Objetivos**

Los objetivos principales del proyecto son:

- **Modelado de Objetos del Juego**:  
    Abstraer y modelar los objetos y actores del juego (Mapas, cuentas, personajes, razas/clases, guilds, etc).
- **Modelar Las Bases De Datos**:   
    Modelar con los modelos correspondiente para nuestro caso de uso cada modelo de bases de datos.  
- **Implementación ORM Propia**:   
    Implementar un mapeo de objetos relacionales basados en la información de la base de datos operativa.
- **Coherencia Fuerte**:  
    Los objetos deben ser coherentes en todo momento con la base de datos operativa y viceversa.   
    Es decir, la consistencia es de tipo fuerte.     
- **Sistema caché Para los Objetos**:  
    La arquitectura debe contener un gestor de caché que permita la rápida recuperación, eliminación y agregación de los objetos del juego.    
    Los objetos deben poder ser recuperados por un sistema caché y gestionando la eliminación de los mismos a través de una política de eliminación basada en el tiempo de inactividad.    
    Esto permite que el proyecto sea eficiente y aumente su rendimiento.
- **Sistema Auditable**:  
    Cada componente del sistema debe ser auditable a través de un sistema de Logs de tipo asíncrono (para evitar ralentizar el sistema) y que pueda ser traceable por un identificador.   
    El mismo permite definir el tipo de prioridad de información que se debe almacenar.      
    Además debe permitir definir el formato de escritura de los mismos (texto plano o json) y en caso de falla críticas debe ser capaz de almacenar todos los logs.
- **Sistema Robusto**:  
    El sistema debe ser capaz de soportar errores en cualquier parte de su diseño y ser capaz de gestionarlos.   
    Se deben generar tipos de errores para el proyecto que sean descriptivos para cada caso.    
    Todo error es informado a través del sistema de logs en su correspondiente archivo de log.
- **Correcta interacción entre la base de datos y la lógica del juego**:  
    Debe proveerse de una capa de datos capaz de generar el CRUD con la base de datos a su vez que devuelve los objetos en su formato correspondiente basado en la información de la base le da.    
    La misma debe proveer todos los métodos necesarios para la gestión del proyecto.   
    En este apartado es fundamental el sistema caché para la obtención en tiempo constante y de manejar de forma coherente la información de cada objeto (como única fuente de verdad).  
- **Tipo de datos para las Respuestas**:  
    Debe crearse distintas clases Response que expliquen cada tipo de evento basado en cada objeto.   
    De esta forma se modela el esquema final esperado.
- **Generación de Eventos**:   
    Simular una variedad de eventos de juego realistas, desde acciones básicas del jugador hasta eventos complejos del sistema, los mismos son devueltos en un formato Response correspondiente.
- **Sistema de consulta para las base de datos**:  
    ta para cada base de datos que permita indagar sobre los datos y hacer debug.
- **Uso De Patrones De Diseño Adecuados**:  
    Aplicar patrones de diseño para mejorar la calidad del código para que el sistema sea más robusto, mantenible, reutilizable y escalable.    
    Algunos patrones utilizados son: Singleton, DAO (Data Access Object), Factory, etc.   
- **Flujo de Datos en Tiempo Real**:  
    Utilizar Apache Kafka para el transporte de eventos, permitiendo el procesamiento y análisis en tiempo real.    
    Deberá contener por lo menos 3 nodos y deberá ser configurado para poder funcionar correctamente como un cluster.   
    Se utilizará el nuevo protocolo KRAFT.  
- **Procesamiento de datos en tiempo "real"**:   
    Se configurará y desplegará un cluster de Apache Spark con un maestro y dos workers para el procesamiento de los datos.   
    Se deberá crear un script para procesar los datos en tiempo real (micro-lotes, dada la naturaleza de spark) y deberán ser almacenados en Delta Lake.  
- **Escalabilidad y Mantenibilidad**:  
    Se diseñará la arquitectura para que pueda escalar permitiendo manejar un gran volumen de eventos.  
    También debe ser fácil de mantener y extender.  
- **Tests**:  
    Todas las clases, métodos y scripts deben ser verificados a través de test unitarios y de integración (si lo requiere) para corroborar su correcto funcionamiento en casos esperados y no esperados.   
- **Documentación**:   
    Todas las partes del proyecto deben ser documentadas de forma clara y eficiente.   
    Cuando sea necesario debe proveerse distintas formas de interactuar con el sistema mencionando sus ventajas y desventajas.
- **Despliegue**:   
    Se utilizará Docker para desplegar todos los servicios a través de un docker-compose.yml y DockerFiles.

### **Tecnologías utilizadas**

- **Python** (3.12): Lenguaje de programación principal para el desarrollo del proyecto.
- **Apache Kafka** (3.7): Plataforma de streaming de eventos distribuida para el transporte de eventos en tiempo real.
- **Apache Spark** (3.5.7): Motor de procesamiento de datos distribuido para grandes volúmenes de datos.
- **Bash** (5.2.21); Intérprete de comandos y lenguajes de scripting de Unix/Linux que permite automatizar tareas y ejecutar programas.
- **SQLite3**: Base de datos relacional ligera para el almacenamiento de datos estructurados.
- **MongoDB** (8.0.9): Base de datos NoSQL para el almacenamiento de los eventos.
- **Delta Lake** (3.3.2): Almacenamiento que otorga transacciones ACID, control de versiones y gestión de calidad de datos. Usado para los datos procesados en streaming.
- **Mongo Express** (1.0.2): WebUI para consultar la base de datos MongoDB.
- **Docker** (28.2.2): Plataforma para la contenerización de la aplicación, facilitando el despliegue y la gestión de dependencias.

## **Arquitectura Del Proyecto**

Para desarrollar el proyecto se diseña y aplica una arquitectura kappa de microservicios para procesamiento de eventos donde tenemos distintos componentes.  
Inicialmente contamos con el productor de eventos que funciona a través del contenedor "mu_online", el mismo genera los distintos eventos gestionados de forma coherente con los objetos mapeados a través de un pseudo-ORM propio con la base de datos operativa y el sistema caché.   
Luego, estos eventos son enviados a un topic de kafka, donde son retenidos hasta 7 días, el cual esta gestionado por un cluster de tres nodos brindando redundancia, tolerancia de fallos y alta disponibilidad.     
Estos eventos son consumidos por la capa speed/streaming a través del cluster de Apache Spark usando Structured Streaming para ser almacenados en Delta Lake aplicando una estrategia de checkpoints para garantizar la tolerancia a fallos y el procesamiento exactly-once, de manera paralela, se consumen los eventos que son almacenados sin transformaciones en el almacén de eventos en MongoDB.  
Por último, se posee distintos componentes para visualizar y monitorear los datos, en el caso de MongoDB se despliega Mongo Express, como también de forma natural la Interfaces Spark UI.  
Se provee un script en python para interactuar con la base de datos operativa de una manera sencilla.   
Todos los servicios son desplegados en docker y en el caso de Apache Spark y Kafka se puede agregar o quitar nodos si fuera necesario, simplemente hay que aplicar las configuraciones nuevas.   

El flujo final sigue la siguiente lógica:

> [!IMPORTANT]   
> Para simplificar el tamaño de la imagen no se agregó como un contenedor aparte la interacción de GameEvents, Game, modelado de los objetos, Drivers y ServerManager.   
> Pero estos van a dentro del contenedor mu_online.

<!-- <p align="center"> <img src="./images/interaccion_sistema_y_flujos.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/HLjxqQh1/interaccion-sistema-y-flujos.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/HLjxqQh1/interaccion-sistema-y-flujos.png)

- **Gestor de la Aplicación (Game.py)**: Coordina el flujo de eventos, interactúa con Kafka y controla el ciclo de vida de la aplicación.
- **Generador de Eventos (GameEvents.py)**: Responsable de simular y generar eventos de juego.
- **Driver (Driver.py)**: Actúa como la capa de acceso a datos, gestionando la interacción con la base de datos SQLite.
- **Consumidor de Eventos (consumer.py)**: Consume los eventos de Kafka y los almacena en MongoDB.
- **Apache Kafka**: Distribuye los datos otorgando disponibilidad, tolerancia a fallo y redundancia.
- **Apache Spark**: Procesa los eventos.
- **Bases de Datos**:
    - **SQLite3**: Almacena datos relacionales estructurados (cuentas, personajes, guild y miembros de guild).
    - **MongoDB**: Almacena los eventos generados en formato RAW.
    - **Delta Lake**: Almacena los eventos procesados por Apache Spark.
- **Mongo Express**: WebUI que permite administrar y visualizar MongoDB.

## **Arquitectura De Carpetas**
``` 
.
├── data
│   ├── python
│   │   ├── conf
│   │   │   ├── requirements.txt
│   │   │   └── entrypoint.sh
│   │   ├── creador_cuentas.py
│   │   ├── db
│   │   │   ├── bd_creadas
│   │   │   │   └── con_jugadores_minimos_online
│   │   │   │       └── proyecto_matias_alvarez.db # 700 Personajes Online y +5000 Cuentas creadas
│   │   │   ├── interactuar_db.py
│   │   │   └── proyecto_matias_alvarez.db # +5000 Cuentas creadas
│   │   ├── logs
│   │   │   ├── consumer.log
│   │   │   ├── logs_game.log
│   │   │   └── logs.log
│   │   ├── project_root.py
│   │   └── src
│   │       ├── Game.py
│   │       ├── GameEvents.py
│   │       ├── Consumer
│   │       │   └── consumer.py
│   │       ├── DBinterface
│   │       │   ├── __init__.py
│   │       │   ├── AbstractDB.py
│   │       │   └── MongoDB.py
│   │       ├── GameObjects
│   │       │   ├── Base.py
│   │       │   ├── Cuenta.py
│   │       │   ├── Driver.py
│   │       │   ├── Enums.py
│   │       │   ├── __init__.py
│   │       │   ├── Personaje.py
│   │       │   └── test
│   │       │       ├── db_test
│   │       │       │   └── test_integracion_db_y_objetos_matias_alvarez.db
│   │       │       ├── test_Cuenta.py
│   │       │       ├── test_Driver.py
│   │       │       └── test_Personaje.py
│   │       ├── kafka
│   │       │   └── pymodels
│   │       │       ├── consumer
│   │       │       │   └── EventStreamConsumer.py
│   │       │       └── producer
│   │       │           └── KafkaProd.py
│   │       ├── response
│   │       │   └── ResponseTypes.py
│   │       ├── ServerManager
│   │       │   ├── LRUObject.py
│   │       │   ├── ServerManager.py
│   │       │   └── test
│   │       │       └── test_ServerManager.py
│   │       └── utils
│   │           ├── __init__.py
│   │           ├── constants.py
│   │           ├── Dado.py
│   │           ├── decoradores.py
│   │           ├── ErrorTypes.py
│   │           ├── logger.py
│   │           ├── Schema.py
│   │           └── utils.py
│   └── spark
│       ├── conf
│       │   └── spark-defaults.conf
│       ├── jobs
│       │   ├── capa_procesamiento
│       │   │   └── mu_speed_layer.py
│       │   └── utils
│       │       ├── __init__.py
│       │       └── schemas
│       │           ├── __init__.py
│       │           └── schemas.py
│       ├── libs
│       │   ├── 3.5.7
│       │   │   ├── bson-5.3.1.jar
│       │   │   ├── commons-pool2-2.11.1.jar
│       │   │   ├── delta-spark_2.12-3.3.2.jar
│       │   │   ├── delta-storage-3.3.2.jar
│       │   │   ├── kafka-clients-3.7.2.jar
│       │   │   ├── mongodb-driver-core-5.3.1.jar
│       │   │   ├── mongodb-driver-sync-5.3.1.jar
│       │   │   ├── mongo-spark-connector_2.12-10.5.0.jar
│       │   │   ├── spark-sql-kafka-0-10_2.12-3.5.7.jar
│       │   │   ├── spark-streaming-kafka-0-10_2.12-3.5.7.jar
│       │   │   └── spark-token-provider-kafka-0-10_2.12-3.5.7.jar
│       └── logs
├── docker-compose.yml
├── dockerfiles
│   ├── mu_online
│   │   └── Dockerfile
│   └── spark
│       └── Dockerfile
├── gestor_proyecto.sh
├── conf.dat
└── README.md

``` 

- **data** : Contiene las carpetas de los servicios definidos en docker-compose. La misma contiene las carpetas:        
    - **python** :   
        Modela el juego Mu Online.
        En el mismo se encuentra:   
        - **project_root.py** :  
            Configura el entorno de ejecución agregando la raíz del proyecto a sys.path permitiendo importaciones consistentes desde cualquier script.  
            Se evita errores de dependencias circulares.   
        - **creador_cuentas.py** :   
            Creador de Cuentas y Personajes de forma aleatoria.    
            Puede definirse la cantidad a través del argumento: --create N, caso contrario se crean 500 Cuentas con 0 a 5 Personajes.   
        - **conf**: Carpeta con archivos de configuración como requirements.txt y script bash para iniciar el contendor.
        - **src**: Carpeta que contiene los script principales del juego. La misma contiene:
            - **utils**: Contiene las utilidades del proyecto. 
                - **Schema.py** : Maneja los esquemas de la base de datos.
                - **utils.py** : Métodos de utilidad.
                - **logger.py**: Logger async con trace-id, nivel de prioridad, formato de escritura y posibilidad de verbose.
                - **ErrorTypes.py** : Clases de errores para el proyecto.
                - **decoradores.py** : Métodos decoradores para el proyecto.
                - **Dado.py** : Clase utilizada para genera aleatoriedad.
                - **constants.py** : Constantes para el proyecto.
            - **Response**: Carpeta que contiene script para respuesta de la generación de eventos.
                - **ResponseTypes.py** : Clases Responses para Cuenta, Personaje, Guild, etc.
            - **GameObjects**: Carpeta que contiene los modelos del juegos.
                - **Base.py** : Clase Abstracta general para Cuenta y Personaje. 
                - **Enums.py** : Clases Enums necesarias para representar distintos estados de sesion, clases de personajes (razas), tablas, etc.
                - **Cuenta.py** : Clase que modela una cuenta de MuOnline, extiende a la clase Base.
                - **Personaje.py** : Clase que modela un Personaje de MuOnline, extiende a la clase Base.
                - **Driver.py** :   
                    Gestiona la base de datos y los objetos del juego a través de un pseudo-ORM.  
                    Genera CRUD, convierte en objetos y mantiene la coherencia de la DB y los objetos. Utiliza un sistema caché basado en LRU.
            - **Consumer**: Carpeta que contiene el script encargado de consumir el topic donde se tiene en formato JSON los Response generados en GameEvents.py
                - **consumer.py** : Contiene la clase Kafka consumidora que consume los eventos y los envia a una instancia MongoDB
            y los scripts:
            - **kafka** : Carpetas con utilidades basadas en kafka
                - **pymodels** : Modelos para Python
                    - **Consumer** : Utilidades de consumición de un topic.
                    - **Producer** : Utilidades de producción hacia un topic.
            - **DBinterface**: Carpeta que contiene interfaces para interactuar con bases de datos.
                - **AbstractDB.py**: Interfaz abstracta para interactuar con una base de datos.
                - **MongoDB.py**: Interacción con MongoDB con los métodos provistos por la interfaz AbstractDB.  
            - **ServerMangaer**: Carpeta del sistema caché.
                - **LRUObject**: Clase Wrapper para los modelos dle juego.
                - **ServerManager.py**: Gestiona los objetos del juego de forma coherente con recuperacion por caché y estrategia LRU para gestionar la cantidad de objetos en memoria.  
                - **test**: Carpeta de test para ServerManager
            - **GameEvents.py**: Gestiona los eventos del juego retornando un ResponseType.
            - **Game.py**: Gestiona todos los script necesarios para simular el juego.
        - **logs**: Carpeta donde se almacena los distintos logs.
        - **db**:   
            Carpeta que almacena la base de datos, script de consulta y una base de datos con Personajes y Cuentas Online para evitar crearlas e iniciar sesión. 
    - **spark**: Necesidades para el servicio Apache Spark
        - **conf**: Configuraciones para Spark.
        - **jobs**: Script de procesamiento.
        - **logs**: Logs de Spark
        - **libs**: Dependencias para Spark.


## **Entendiendo El Juego Mu Online**
MuOnline es un MMORPG (juego de rol masivo en línea) en 3D de estilo medieval-fantástico con enfoque en el PvE (combate contra monstruos) y PvP (combate entre jugadores).   
El mismo esta inspirado en el libro de 1926 "The Lost Continent Of Mu" de James Churchward.   
Fue desarrollado por WebZen y lanzado en noviembre del 2001.   
El objetivo es alcanzar el mayor nivel posible con un personaje creado y equiparlo con los mejores items del juego para ser el "más poderoso del continente MU" (del servidor).   
Cada personaje puede elegir su tipo de clase (conocido en el juego como "raza") que determina el formato de juego, items a equiparse, poderes a utilizar, etc.  
A medida que este se hace mas fuerte puede viajar a distintos mapas, equiparse mejores items y aprender más habilidades/poderes.   
El juego sigue actualizándose cada año en formato de Seasons donde agregan más contenido y mecánicas (actualmente pareciera que oficialmente la última Season es la 19 aunque en la red aparecen versiones superiores).   

> [!NOTE]    
> En el año 2005 los archivos del juego (conocidos como files) fueron vendidos y luego filtrados, dando origen a los servidores privados.   
> Estos servidores privados se dieron la libertad de modificar el juego y crear nuevas mecánicas como solucionar problemas/bug existentes en el juego.   

El proyecto se basa en las primeras versiones Season (Season 1 - Season 2) las cuales son las versiones de mi infancia donde jugaba servidores como "ArgenMU", "Mu Argentina", "Mu Ezeiza", entre otros tantos.   


### **Clases/Razas**
Una vez creada una cuenta y haber iniciado sesión en el juego lo primero que se encontrará el usuario es una pantalla de los personajes de la Cuenta.    
En la versión que simula el proyecto se pueden crear las siguientes:   
- **Dark Knight (DK)**: Guerrero físico poderoso con habilidades de espada/lanza y alta resistencia.
- **Dark Wizard (DW)**:  Mago destructivo con hechizos de área y control de masas.
- **Fairy Elf (FE)**: Arquera o soporte con buffos, curación y ataques a distancia.
- **Magic Gladiator (MG)**: Híbrido único que combina magia y fuerza cuerpo a cuerpo.
- **Dark Lord (DL)**: Líder de guilds que invoca buffos y torres para apoyo en batalla.

> [!TIP]   
> Las tres primeras clases se pueden crear en cualquier momento y las últimas dos cuando la Cuenta posee un Personaje con un nivel determinado, en general 255.

Con el paso del tiempo se agregaron más Personajes enfocados en distintas habilidades, por ejemplo:
- **Summoner**: Invocador de criaturas y magia oscura con control de pets (mascotas).
- **Rage Fighter (RF)**: Guerrero versátil que usa puños y combina ataques físicos/mágicos.
- **Grow Lancer (GL)**: Lancero ágil con habilidades de combate rápido y evasión.
- **Rune Wizard (RW)**: Mago especializado en runas con hechizos elementales potenciados.
- **Slayer (SL)**: Asesino sigiloso con críticos letales y ataques sorpresa.
- **Gun Crashe (GC)**: Pistolero que usa armas de fuego y ataques a distancia explosivos.
- **White Wizard: Kundum Memphis (WW)**: Soporte sagrado con habilidades de curación y protección grupal.
- **Wizard: Lemuria (WL)**: Mago elemental avanzado con dominio del fuego, hielo y rayo.
- **Illusion Knight (IK)**: Guerrero ilusorio que engaña enemigos con clones y ataques espejismo.

Otra característica del juego es que se pueden evolucionar las clases, en las versiones actuales cada clase tiene varias evoluciones.   
En la versión que se simula en el proyecto los únicos personajes que pueden evolucionar son los siguientes:
- **Dark Knight (DK) -> Blade Knight (BK)** 
- **Dark Wizard (DW) -> Soul Master (SM)**
- **Fairy Elf (FE) -> Muse Elf (ME)**

Las evoluciones se logran realizando la correspondiente quest de evolución el cual consiste hablar con un NPC especifico (que se encuentra en ciertos mapas) y seguir las misiones junto con algunos requerimientos específicos por la clase del personaje.     

> [!TIP]   
> NPC viene de "Non-Player Character" que son personajes que no dependen de una persona de verdad si no que lo provee el juego con su propia lógica de interacción.   

> [!IMPORTANT]  
> Las cuentas pueden tener un máximo de 5 Personajes asociados y un mínimo de 0.

### **Mecánicas Generales**
Todas las clases comparten mecánicas generales como:
- **Nivel**: Todos las clases pueden subir de nivel.
- **Experiencia**: Se sube de nivel al alcanzar la experiencia requerida al matar Mobs ("Monstruos" del juego que dan experiencia y objetos al morir)
- **Estadísticas**: Se ganan al subir de nivel y se pueden gastar en aumentar la vida, la agilidad ,la fuerza, la energía o el comando (en caso del Dark Lord).
- **Vida (HP) y Mana (MP)**: Que se pueden aumentar con puntos al subir de nivel.
- **Inventario**: Cada inventario contiene de 30 a 40 slots donde se pueden poner items del juego, estos items pueden tener un un tamaño de 1 a varios slot.
- **Baúl**: Todos los personajes de la cuenta comparten el mismo baúl el cual tiene un tamaño de varios inventarios y en algunos servidores incluso se puede tener más de un baúl por cuenta.
- **Skills**: Habilidades que puede tener un personajes, las mismas se desbloquean al obtener un orbe de habilidad y puede ser activado si se tiene las estadísticas, la clase y nivel mínimo requerido.
- **Trades**: Todos los personajes del juego pueden negociar entre si los items del juegos como el zen (la moneda del juego). En general se requiere un nivel mínimo de 6
- **Party**: Dos o más personajes se pueden unir para ganar experiencia juntos. En general crear una party para "levelear" (subir de nivel) da mas experiencia que subiendo de nivel juntos.
- **Chats**: El juego provee varios tipos de chats:
    - **Público**: Chat que solo puede leerse por cualquiera que este cerca del personaje que escribe. No se requiere nivel mínimo.
    - **Privado**: Chat privado entre dos personajes. En general se requiere un nivel mínimo de 6.
    - **General**:   
    Chat que permite escribir para todos los personajes del servidor, es provisto por el comando "/post [msg]".    
    Por ejemplo: "/post esto es un ejemplo". En general se requiere un nivel mínimo que es 50.
- **Guild (clan)**:    
    Todos las clases pueden unirse o crear su propio clan.   
    El mismo permite unir varios personajes bajo una misma bandera.    
    Solo se puede estar en una única guild.   
    Distintas guilds pueden pelear entre sí a través de lo que se llama "guild war" (guerra de clanes) para ver quien es la más fuerte.   
    Por último, se puede participar en el evento "Castle Siege" que permite pelear por el derecho de adueñarse del castillo.    
    Este evento permite a los jugadores luchar en equipo, utilizando estrategias, habilidades y coordinación para atacar, defender y conquistar.   
    La alianza que logre capturar y mantener el castillo obtendrá privilegios exclusivos y recompensas especiales para todos sus miembros.

### **Niveles** 
Como se mencionó el juego consiste en aumentar el nivel de cada personaje.    
El nivel mínimo es 1 y el nivel máximo es 400 aunque esto depende del servidor y de la versión del juego.    
Este máximo puede aumentar de 400 a 1000 e incluso a 1600.

> [!IMPORTANT]   
> Cada vez que se sube un nivel se obtienen de 5 a 6 puntos que permiten aumentar las estadísticas del personaje.   
> La cantidad de puntos depende de la clase del personaje. En general son 5.

### **Estadísticas (Stats)**
Las estadísticas (o stats) determinan las habilidades de un personaje y su eficacia en combate.   
Cada clase las usa de forma distinta para optimizar su desempeño. 
- **Fuerza**: Aumenta el ataque físico y la capacidad de equipar armas/armaduras pesadas. 
- **Agilidad**: Mejora la defensa, velocidad de ataque y rate de evasión. También permite equipar arcos/armaduras ligeras.
- **Vitalidad**: Aumenta los puntos de vida (HP) y la resistencia al daño físico. 
- **Energía**: Incrementa el daño mágico, mana (MP) y la defensa contra hechizos.
- **Comando**: Mejora el poder de los buffos y las torres de defensa del Dark Lord. No se puede aumentar en otra clase.

Cuando un Personaje aumenta todos los stats al máximo (el cual puede ser 32767 o 65535 según la versión o servidor) se dice que el personaje es "full" (tiene Full Stats)

> [!NOTE]  
> Cuando se crea un personaje el mismo tiene un conjunto de puntos iniciales para repartir en las estadísticas.

### **Reset**
Cuando un Personaje llega al nivel máximo puede aplicar al reset que involucra eliminar el nivel de un personaje y volverlo a 1 dando a cambio de un conjunto de puntos para repartir en las estadísticas.   
En algunos servidores este valor puede ser 400, 800, 1000, etc.   
Incluso hay servidores que no eliminan los puntos puestos en las estadísticas.

Por ende a mayor "Reset" de un Personaje el mismo es mas fuerte ya que contiene mayor cantidad de puntos repartidos en sus estadísticas.

> [!NOTE]   
> En la versión original de Mu Online no existía el enfoque de "Reset" y solo importaba llegar al nivel máximo.   
> Eventualmente se aplicó e incluso se extendió a otra versión del mismo llamada "Grand Resets" que sigue la misma idea pero enfocado ahora a los reset dando ciertas bonificaciones al realizarlo.

### **Mapas**
El juego contiene varias ubicaciones a las que se puede viajar.
En la versión utilizada se tiene los siguientes mapas:
- **Arena**
- **Lorencia**
- **Noria**
- **Devias_1**
- **Devias_2**
- **Devias_3**
- **Dungeon_1**
- **Dungeon_2**
- **Dungeon_3**
- **Atlans_1**
- **Atlans_2**
- **Atlans_3**
- **Lost_Tower_1**
- **Lost_Tower_2**
- **Lost_Tower_3**
- **Lost_Tower_4**
- **Lost_Tower_5**
- **Lost_Tower_6**
- **Lost_Tower_7**
- **Crywolf**
- **Tarkan_1**
- **Tarkan_2**
- **Icarus**
- **Valley_of_Loren**

Cada uno tiene un nivel mínimo requerido para poder viajar a su vez que también debe pagarse una cantidad de ZEN establecida.

> [!IMPORTANT]  
> Las clases "Fairy Elf" y su evolución ("Muse Elf") empezarán en Noria. El resto en Lorencia.

### **Items**
El juego provee de varios ítems que pueden tener distintos estados, nivel y  opciones.

Algunos de los ítems utilizados como armas son:
- **Espadas**
- **Hachas**
- **Lanzas**
- **Mazas**
- **Arcos**
- **Dagas**
- **Bastones**

Los ítems utilizados para "vestir" a un personaje que aumentan la defensa del mismo y son:  
- **Casco**
- **Armadura**
- **Guantes**
- **Pantalones**
- **Botas**

También existen anillos y pendientes que dan bonificaciones especiales a los personajes.   
A diferencia de las armas o armaduras, estos ítems (en general) no tienen requisitos de nivel o estadísticas para equiparse, pero ofrecen ventajas únicas. 
- **Anillos** (Rings)
    - **Ring of Ice** (Anillo de Hielo): Congela a los enemigos al golpearlos (efecto de slow o parálisis).
    - **Ring of Poison** (Anillo de Veneno): Aplica veneno con tus ataques, causando daño adicional por tiempo.
    - **Ring of Fire** (Anillo de Fuego): Añade daño de fuego a tus ataques.
    - **Ring of Lightning** (Anillo de Rayo): Añade daño eléctrico y puede aturdir enemigos.
    - **Ring of Magic** (Anillo de Magia): Aumenta el daño mágico o reduce el consumo de MP.

- **Pendientes** (Pendants)
    - **Pendant of Ice**(Pendiente de Hielo): Reduce el daño recibido de ataques de hielo y mejora resistencia.
    - **Pendant of Lightning** (Pendiente de Rayo) Mitiga daño eléctrico y aumenta evasión.
    - **Pendant of Fire** (Pendiente de Fuego): Protege contra quemaduras y daño de fuego.
    - **Pendant of Magic** (Pendiente de Magia): Aumenta defensa mágica o regeneración de MP.

> [!NOTE]    
> Se pueden equipar 1 pendiente y dos anillos.   
> La idea es combinar los distintos efectos según el personaje y estilo de juego del jugador.

Todos estos items pueden ser subidos de nivel: Desde +0 hasta +13 (las versiones actuales permiten hasta el +15)

Existen items que tienen distintas utilidades como:
- **Joyas**: Gemas con funciones específicas:
    - **Jewel of Chaos**: Usado para crear items en la Máquina del Chaos o entrar a eventos.
    - **Jewel of Life**: Añade opciones aleatorias a ítems (por ejemplo "+AGI" -agilidad- , "+STR" -fuerza-). Tiene un límite.
    - **Jewel of Bless**: Aumenta el nivel del ítem hasta +6 y reduce pérdida de EXP al morir.
    - **Jewel of Soul**Mejora el nivel de los ítems de +7 a +9.
- **Alas**: Items icónicos que otorgan stats y de apariencia única para cada una de las clases. 

> [!TIP]    
> Al usar las joyas life, bless o soul puede que falle el aumento de la bonificación de cada una.    
> Por ejemplo, si aplicamos un bless a un ítem para aumentar su nivel de +3 a +4 esta puede fallar quedando en +3.    
> También puede que vuelva a su nivel base (+0).    
> Para el caso de los Life puede incluso quitar las opciones logradas en la aplicación sucesiva del mismo.    

Luego estos ítems pueden tener distintos "estados" como:
- **Normal**: Items básicos sin atributos extra (por ejemplo una Espada de Hierro sin bonificaciones).
- **Excellent**: Items con bonificaciones especiales (por ejemplo +Daño a demonios, +EXP, +HP). Su nombre aparecerá en verde.
- **Ancests**: Versiones mejoradas de los items Excellent, con stats superiores y efectos únicos.

### **Chaos Machine**
Es una herramienta que se utiliza para crear y mejorar items, especialmente armaduras y armas, hasta niveles más altos (de +10 a +13).   
Este proceso involucra el uso de joyas y otros objetos específicos y las tasas de éxito pueden ser influenciadas por el nivel de suerte del objeto.   
En caso de falla, todos los items involucrados se pierden.

### **Estados** 
- **De Sesión** (Personaje y Cuenta):
    - **Online**: El usuario esta jugando.
    - **Offline**: El usuario no esta jugando.
    - **Ban (bloqueado)**: La cuenta o el personaje está bloqueado y no podrá jugar hasta que cumpla la fecha de fin de penalización.
- **De Personaje**
    - **Normal**: Estado inicial de un personaje. Indica que no es un asesino o un heroe.
    - **Asesino**: Cuando eliminas a un personaje que no es asesino aumentas tu nivel "PK" a 1. Cuantos más personajes elimines tu nombre va cambiando de un color blanco a rojo. Cuando estás en este estado y eres eliminado puedes perder items. Otra característica es que no podrás moverte por algunos mapas y tampoco comercializar con NPC.
    - **Héroe**: Cuando eliminas personajes con estado "Asesino" puedes convertirte en héroe. El nombre del personaje ira cambiado de normal a azul a medida que aumenta su nivel de héroe.

### **Eventos Del Juego**
Los eventos son actividades especiales que ofrecen recompensas únicas (items, experiencia, Zen). Algunos clásicos incluyen:

- **Blood Castle**: Evento donde se ingresa al castillo blood donde se debe matar monstruos para proteger un altar que permite obtener items valiosos.
- **Devil Square**: Evento de supervivencia en oleadas de enemigos (sirve para obtener experiencia y drops).
- **Chaos Castle**: Evento Battle Royale PvPvE donde el último en pie gana.
- **Castle Siege**: Guerra de guilds por el control del castillo (recompensas exclusivas).
- **Golden Invasion**: Aparecen monstruos dorados que dropean Jewels of Bless/Soul.


## **Modelado de Datos**

### **Base De Datos Operativa: SQLite3** 
La base de datos SQLite3 se utiliza para almacenar los datos relacionales del juego, principalmente las cuentas de usuario y los personajes.  
La decisión de usar esta base de datos es un poco "rara" si nos volcamos a los objetivos iniciales que incluían la escalabilidad pero dado que tengo un montón de proyectos usando PostgreSQL (que sería la opción que utilizará en este caso) o MySQL me pareció una buena idea utilizar SQLite.    
SQLite es simple ya que no requiere un proceso de servidor separado para funcionar, además de que la base de datos esta en un único archivo haciéndolo portable, también consume poco y dado que mi objetivo era generar eventos reales y coherente en el menor tiempo el ahorro de recursos en un SGDB me pareció una buena idea. 

> [!NOTE]  
> Inicialmente el proyecto iba a permitir un formato en memoria, es decir, que la información se mantuviera en la memoria RAM y no tener que estar persistiendo los datos en cada comando (inserción, modificación o eliminación) pero no me pareció del todo práctico y fue descartado por la versión actual que persiste los datos en la base de datos.

### **Tablas**

- **tbl_cuenta**: Tabla que modela las Cuentas del juego.
    - **id_cuenta** (TEXT, PRIMARY KEY): Identificador UUID4 de la cuenta utiliza formato UUID4.
    - **usuario** (TEXT, UNIQUE): Nombre de usuario de la cuenta.
    - **contraseña** (TEXT): Contraseña de la cuenta. Para fines prácticos esta sin hashear.
    - **ban** (INTEGER): Indica si la cuenta está bloqueada (0: no bloqueada, 1: bloqueada).
    - **estado** (TEXT DEFAULT 'Offline'): Estado actual de la Cuenta (Online, Offline, Ban, DELETE).
    - **personaje_1** (TEXT UNIQUE): Identificado UUID4 del personaje 1. Puede ser Nulo. 
    - **personaje_2** (TEXT UNIQUE): Identificado UUID4 del personaje 2. Puede ser Nulo. 
    - **personaje_3** (TEXT UNIQUE): Identificado UUID4 del personaje 3. Puede ser Nulo. 
    - **personaje_4** (TEXT UNIQUE): Identificado UUID4 del personaje 4. Puede ser Nulo. 
    - **personaje_5** (TEXT UNIQUE): Identificado UUID4 del personaje 5. Puede ser Nulo.
    - **cant_personajes** (INTEGER DEFAULT 0): Cantidad de Personajes asociadas a la cuenta. El mínimo es 0 y el máximo
    - **usando_personaje** (INTEGER): Indica si la cuenta está usando un personaje (0: no, 1: sí).
    - **fecha_creacion** (TIMESTAMP DEFAULT CURRENT_TIMESTAMP): Fecha de creación de la cuenta.
    - **fecha_inicio_sesion** (TIMESTAMP): Fecha del último inicio de sesión.
    - **fecha_ultima_desconexion** (TIMESTAMP): Fecha de la última desconexión.
    - **fecha_fin_penalizacion** (TIMESTAMP): Fecha de fin de penalización si la cuenta esta bloqueada.

- **tbl_personaje**: Tabla que modela los Personajes del juego.
    - **id_personaje** (TEXT, PRIMARY KEY): Identificador UUID4 del personaje.
    - **id_cuenta** (TEXT): Identificador de la cuenta a la que pertenece el personaje.
    - **estado** (TEXT): Estado del personaje (ONLINE, OFFLINE).
    - **nombre** (TEXT UNIQUE): Nombre del personaje.
    - **raza** (TEXT): Clase del personaje.
    - **nivel** (INTEGER): Nivel del personaje.
    - **reset** (INTEGER): Cantidad de reseteos del personaje.
    - **ubicacion** (TEXT): Ubicación actual del personaje.
    - **ban** (INTEGER): Indica si el personaje está baneado (0: no baneado, 1: baneado).
    - **fecha_creacion** (TIMESTAMP): Fecha de creación del personaje.
    - **fecha_inicio_sesion** (TIMESTAMP): Fecha del último inicio de sesión.
    - **fecha_ultima_desconexion** (TIMESTAMP): Fecha de la última desconexión.
    - **fecha_fin_penalizacion** (TIMESTAMP): Fecha de fin de la penalización (si está baneado).

> [!IMPORTANT]   
> Para simplificar el proyecto no se modelaron las estadísticas.   
> Esto se debe a que debe diseñarse una lógica coherente al momento de aleatorizar los datos, desde calcular una cantidad de puntos total basados en los reset del personaje sumado a la cantidad de puntos que generó con la subidas de niveles y con la distribución lógica según la clase de cada personaje.     
> Si bien el usuario es libre de equipar los puntos en los stats que desee, a medida que se vuelve un jugador avanzado (o si ya tiene experiencia) va a elegir equiparse los puntos según el tipo de clase elegida y su forma de juego.      
> Por esta razón, sumado a la explicación próxima sobre una tabla que gestione los estados de sesión, me pareció más sencillo evitar diseñar las estadísticas.   

- **tbl_guild_info**: Tabla que almacena la información de las guilds (clanes) del juego.
    - **id_guild** (TEXT PRIMARY KEY): Identificador UUID4 de la guild.
    - **nombre_guild** (TEXT UNIQUE): Nombre la Guild.
    - **id_master** (TEXT UNIQUE): Identificador del master (creador de la guild).

- **tbl_guild_members**: Tabla que almacena los miembors de la guilds
    - **id_guild** (TEXT): Identificador UUID4 de la guild.
    - **id_miembro** (TEXT): Identificador UUID4 del Personaje.

> [!IMPORTANT]  
> Un detalle que me gustaría mencionar es que el modelo de la base de datos no es del todo correcto.   
> Desde un punto de vista funcional, el formato utilizado es más fácil de gestionar pero sería más correcto un modelo normalizado (por lo menos en tercera forma), es decir, eliminar en tbl_cuenta los campos "personaje_N" y que se gestionen desde tbl_personaje con el id_cuenta (tener 5 campos de esta forma es redundante).   
> Siguiendo este enfoque/formato debería agregarse un campo denominado "slot" en tbl_personaje que especifique su valor entre 1 a 5 y NULL (si fue eliminado pero podría mantenerse su valor del slot si fuera necesario en caso que se decidiera mencionar en caso de análisis, por ejemplo).    
>
> También habría que eliminar todos los atributos derivados.   
> Se deberían eliminar los campos ban (se puede obtener de la fecha del bloqueo), cant_personaje (se puede calcular fácilmente si nos basamos en la lógica descrita recién) y usando_personaje (se puede obtener del estado de sesión).  
> Este modelado se mantuvo ya que el proyecto inicialmente se empezó y luego fue dejado en stand by, cuando volví a tomar el proyecto el mismo estaba bastante avanzado y modificar el modelo me implicaba cambiar la capa de acceso de datos (Driver.py), modelos en python (Cuenta.py y Personaje.py) y realmente la ganancia generada no iba a valer la pena a nivel performance sumado que el enfoque del proyecto es hacia la pipeline en tiempo real con Apache Kafka y Spark.    
> 
> Otro detalle de modelado a mejorar sería el manejo de inicio de sesión y desconexión que permitan una mayor trazabilidad de los mismos.  
> Se debería crear una tabla que almacene cuando un usuario/personaje inicia sesión y se desconecta.   
> La decisión de no realizarlo fue que no quería complejizar la coherencia de los datos, es decir, para que un personaje alcance el "full stats" (todos las estadisticas al máximo) deberia gastar una cantidad de horas mínimas para alcanzarla y debería ser distribuida desde la fecha de creación del personaje hasta la fecha actual (como máximo).   
> Para evitar posibles incoherencias simplemente decidí ignorarlo.
> También tendría sentido modelar la gestión del sistema de bloqueo (permitiendo por ejemplo verificar si un usuario es problemático, analizar tipos de bloqueos, etc).   
>
> Por último y como detalle no menor, se debería agregar restricciones de tipo llave foránea en todas las tablas para los campos identificadores de otras tablas (como id_cuenta, id_personaje y id_guild según cada tabla).   

### **Base de Datos para Eventos: MongoDB**

MongoDB se utiliza para almacenar los eventos del juego.  
Dada la naturaleza dinámica y variada de los eventos, un modelo de datos NoSQL ofrece mayor flexibilidad.   
Los eventos se almacenan como documentos JSON en una colección llamada game_events en la base de datos "mu_online".

Cada documento de evento contiene los siguientes campos:

- **evento_timestamp** (Number):  Timestamp de la generación del evento.
- **tipo_evento** (String):  Tipo de evento ("up_level", "reset", "pedir_trade", etc).
- **estado** (String):  Estado del evento ("success", "fail", "fatal").
- **motivo** (String):  Motivo del estado del evento (si es "fail").
- **stdout** (String):  Mensaje de salida del evento en el juego.
- **Campos adicionales específicos del evento** (por ejemplo: (Number) : nivel_anterior, nivel_actual,etc; (Object) personaje, cuenta, guild; (Array) : miembros_guilds, etc).

Este modelo flexible permite almacenar diferentes tipos de eventos con estructuras de datos variables, lo cual permite capturar la diversidad de acciones en el juego.

<!-- <p align="center"> <img src="./images/ejemplo_documento_game_events_evento_reset.png"  width="auto" height="auto"> -->
<img src="https://i.ibb.co/rR4hVQvS/ejemplo-documento-game-events-evento-reset.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/rR4hVQvS/ejemplo-documento-game-events-evento-reset.png)

Ejemplo de evento "reset" donde falla por falta de nivel.   
Podemos interpretar que es un Personaje recién creado y que es su primera conexión ya que no tiene fecha de última desconexión.    
Como es nivel 1 y su raza/clase es Dark Knight el mismo debe estar en el mapa Lorencia (como efectivamente se muestra en la imagen).

### **Base de Datos Para Streaming: Delta Lake**
Para almacenar los datos procesados por Apacha Spark se utilizará Delta Lake.   
Esta elección se desprende de que Delta Lake nos proporciona confiabilidad, rendimiento y flexibilidad junto a beneficios como transacciones ACID, aplicación de esquemas, capacidades de viaje en el tiempo (time travel) y optimizaciones para mejorar el rendimiento.   

> [!TIP]   
> Además de que Apache Spark y Delta Lake van casi de la mano.   

El esquema es decidido al momento de procesar los datos en Apache Spark.   

Se provee una definición de esquemas iniciales en "./data/spark/jobs/utils/schemas/schemas.py" que permite modelar los distintos eventos según la necesidades de procesamiento a utilizar.  
Al momento de procesar estos datos se define un esquema final que será utilizado en Delta Lake.

Se hablará de las distintas estrategias de procesamiento en "[**Diseñando El Procesamiento Con Structured Streaming**](#diseñando-el-procesamiento-con-structured-streaming)"

## **Desarrollando el simulador de MuOnline**
### **Modelando Los Objetos Del Juego**

Los objetos del juego (Cuenta y Personaje) se modelan utilizando clases de Python en el directorio "src/GameObjects".   
Para modelar todos los objetos son necesario abstraer e implementar varias partes.

### **Enums.py**
Se utilizan enumeraciones para definir valores constantes y mejorar la legibilidad del código.    
Todas las clases definidas heredan de la clase EnumBase que otorga un método de clase llamado "obtener_enum_por_valor" que permite obtener el miembro del enum de la clase que aplica el método a través de un valor.   
En caso de no existir esta valor lanza una excepción.

Enums definidos para el proyecto:   
- **SessionState**:  Estado de la sesión de una cuenta o personaje. Los estados definidos son: ONLINE, OFFLINE, BAN y DELETE.
- **Maps**:  Se definen los mapas mencionados del juego. 
- **Character**:  Definición de clases/razas mencionadas de personajes.
- **TABLES**:  Nombres de las tablas de la base de datos.

### **Base.py**
Clase abstracta que se utiliza de base para los objetos Cuenta y Personaje del juego, proporcionando atributos y métodos comunes.
La misma define:   
- **Instancia Faker**: Se inicializa una instancia Faker en un atributo de instancia denominado "fake". El mismo permite aleatorizar valores
- **Estado de sesión**: Se define un atributo llamado "estado" que almacenaría un SessionState.
- **Ban**: Booleano que define si el objeto modelado esta bloqueado.
- **Fechas**: Se define los atributos "fecha_creacion", "fecha_inicio_sesion", "fecha_ultima_desconexion" y "fecha_fin_penalizacion".

La funcionalidad que otorga la clase es:   
- **Get & triviales**: Métodos get que permiten obtener todos los atributos de instancia. También hay métodos triviales para saber si el objeto esta online, etc.
- **Manejo de estado de sesión**: Método que permite cambiar el estado de sesión si es posible (si la cuenta o personaje no esta bloqueado y si no está en el estado a cambiar).
- **Métodos abstractos**: Métodos que deben definirse en la clase que extiende a Base. Estos métodos son: clonar(self), copiar_estado_interno_a(obj) y copiar_estado_interno_de(obj).

### **Cuenta (Cuenta.py)**
Clase que representa una cuenta de usuario.    
Modela los atributos de la base de datos como nombre, contraseña, estado de la sesión, etc.
Permite aleatorizar todos los datos de forma coherente utilizando el argumento fake_data=True.  

#### **Atributos De Una Cuenta**
Los atributos del modelo son los siguientes (recuerde que también contiene los atributos generados por Base.py)
- **id_cuenta** (str): Identificador único de la cuenta con formato UUID4. 
- **usuario** (str): Nombre de usuario de la cuenta.
- **contraseña** (str): Contraseña de la cuenta.
- **estado** (SessionState): Estado de la Cuenta. Por defecto es SessionState.OFFLINE. 
- **ban** (int): Establece si la Cuenta esta bloqueada si su valor es 1, por defecto es 0. Si ban es 1 entonces el estado debe ser SessionState.BAN
- **personajes** (dict):   
    Diccionario con los personajes asociados a la cuenta.
    Las claves siguen el orden: "personaje_{N}" donde N tiene un valor de 1 a 5.
    El valor a almacenar puede ser un ID (formato UUID4), una instancia Personaje o None (no hay personaje almacenado).
    Por defecto el diccionario tiene las 5 claves con un valor None.
    Puede pasar un slot específico pasando el argumento personaje_N (N con un valor de 1 a 5) y de tipo str (su id) o Personaje.
- **_cant_personajes** (int): Cantidad de personajes asociados a la cuenta. Por defecto es 0. Se calcula en base al atributo personajes.
- **usando_personaje** (bool): Indica si la cuenta está actualmente usando un personaje. Por defecto es False.
- **slot_ultimo_pj_creado** (int):   
    Slot del último personaje creado (1-5).    
    Se calcula en base a la instancia Personaje (a través de su fecha de creación) o si solo esta asociado el ID se devuelve el mayor slot como el último registrado.
- **fecha_creacion** (datetime): Fecha de creación de la cuenta.
- **fecha_inicio_sesion** (datetime): Fecha del último inicio de sesión.
- **fecha_ultima_desconexion** (datetime): Fecha de la última desconexión.
- **fecha_fin_penalización** (datetime): Fecha que establece el fin del bloqueo de la Cuenta.

#### **Cómo Asignar Personajes A Una Cuenta**
Los personajes pueden ser asignado de las siguiente formas:  

- (Recomendado) **Utilizando el método provisto por la clase**: Se utiliza el método add_pj(personaje).
``` python
    import src.GameObjects.Cuenta as c
    import src.GameObjects.Personaje as p
    from src.GameObjects.Enums import SessionState as st

    # Se crea una cuenta con datos aleatorios que se encuentra Online
    cuenta = c.Cuenta(fake_data=True, estado=st.ONLINE)
    # Se crea un Personaje con datos aleatorios que se encuentra Online 
    pj_1 = p.Personaje(fake_data=True, estado=st.ONLINE, cuenta=cuenta) 
    # Se asigna a la Cuenta
    cuenta.add_pj(pj_1)
``` 
> [!TIP]     
> El atributo cuenta en Personaje permite aleatorizar basado en los datos de Cuenta a asociar.     
> De esta forma el Personaje será creado después de la fecha de creación y antes de la última desconexión de la cuenta.  
> Caso contrario, deberá pasar a Personaje los atributos "fecha_creacion", "fecha_inicio_sesion" y "fecha_ultima_desconexion" de forma coherente a la fechas de la instancia Cuenta.

- **Por Argumento**:    
    Al crear una Cuenta puede pasarse el o los argumentos: "personaje_N" (N = valor de 1 a 5).   
    Sólo debe utilizarse al momento de instanciar una Cuenta, caso contrario utilice el método add_pj()
    ``` python
    import src.GameObjects.Cuenta as c
    import src.GameObjects.Personaje as p
    from src.GameObjects.Enums import SessionState as st
    
    # Se crea una cuenta con datos aleatorios que se encuentra Offline y se le agrega un Personaje
    cuenta = c.Cuenta(fake_data=True, 
                    estado=st.OFFLINE,
                    personaje_1=p.Personaje(fake_data=True,
                                            estado=st.OFFLINE))
    ``` 
- (NO RECOMENDADO) **Asignando directamente**: Se asigna los personajes directamente al atributo personajes. 
    ``` python
    import src.GameObjects.Cuenta as c
    import src.GameObjects.Personaje as p
    from src.GameObjects.Enums import SessionState as st
    
    # Se crea una cuenta con datos aleatorios que se encuentra BAN
    cuenta = c.Cuenta(fake_data=True, 
                    estado=st.BAN)
    # Se le agrega un Personaje
    cuenta['personaje_1'] = p.Personaje(fake_data=True, estado=st.OFFLINE)
    ``` 
Los valores aceptados para ser asignado a un Personaje son:  
- **Instancia Personaje** (RECOMENDADO): Instancia Personaje con ID válido. 
- **ID del Personaje**: Debe ser un ID válido (uuid4). Es menos seguro pero permite ahorrar memoria. Recomendable para realizar test.
    ``` python
    import src.GameObjects.Cuenta as c
    import src.GameObjects.Personaje as p
    from src.GameObjects.Enums import SessionState as st
    from uuid import uuid4

    cuenta = c.Cuenta(fake_data=True, 
                    estado=st.OFFLINE,
                    personaje_1=str(uuid4()))
    ``` 
> [!TIP]   
> Si usted almacena el ID de un Personaje en vez de su instancia, eventualmente se deberá cargar en memoria el objeto a través de la clase Driver.py.   
> Recuerde que se aplica una solución de caché para cargar los objetos si estos fueron utilizados de forma reciente, ahorrando tiempo.

#### **Funcionalidades De Una Cuenta**
- **Agregar Personaje**:  
    Agrega un Personaje si es posible.   
    En caso de éxito retorna True, caso contrario False.   
    Las causas de falla pueden ser: 
    - El id del personaje es inválido, No hay slot disponibles.
    - La Cuenta esta bloqueada.
    - El objeto a agregar no es un Personaje o una cadena que represente su ID.

> [!TIP]   
> En caso que el Personaje contenga fechas incoherentes con la Cuenta las mismas son reformuladas para cumplir la coherencia.      
> Por ejemplo, no puede existir un Personaje que se creó antes que la Cuenta.  

- **Eliminar Personaje**:   
    Elimina un personaje.    
    En caso de éxito retorna true caso contrario False.    
    Se utiliza el ID del Personaje para la eliminación.   
    Una vez eliminado se elimina la instancia/id del slot asociado y si hay una instancia Personaje asociada al slot se cambia el estado de este a SessionState.DELETE.
- **Esta usando un personaje**: Define si la Cuenta solo esta Online o si esta jugando con un Personaje. 
- **Obtener Personaje/s**
    - **Por Slot**: Se pasa el número de slot.
    - **Por estado Online**: Se obtiene el Personaje con el que esta jugando.
    - **Obtener lista de Personajes**: Se obtiene una lista de todos los Personajes, se puede solicitar la instancia o solo su ID. Se ignora los valores nulos.  

- **Resolución de métodos abstracto**: Se definen los métodos abstractos solicitados por "Base.py".

#### **Aleatorizar Datos De Una Cuenta**  
Debe pasarse el argumento "fake_data=True" al constructor para generar datos aleatorios.   
Si no provee ningún argumento todos los datos serán aleatorizados con coherencia a excepción del atributo "personajes" que por defecto siempre estará vacio (las claves estan definidas como "personaje_1",...,"personaje_5" pero con valores nulos).   
Si pasa ciertos atributos estos son tomados en cuenta y no se aleatorizan. 

Se sigue el siguiente patrón:    
- **Id Cuenta**: Se crea uno en formato UUID4 y se castea a cadena.
- **Usuario**: Es generado como un nombre de usuario aleatorio provisto por Faker y 5 caracteres aleatorios. Siempre estará en minúscula.
- **contraseña**: Se genera una contraseña con el método password() provisto por Faker.
- Las fechas se generan como sigue:
    - **fecha_creacion** entre el 2 de enero de 2024 y la fecha actual.
    - **fecha_inicio_sesion** entre la fecha de creación y la fecha actual.
    - **fecha_ultima_desconexion** entre la fecha de creación y fecha_inicio_sesion si no, es None; de lo contrario, se usa la fecha actual.

> [!IMPORTANT]   
> Dada la naturaleza del proyecto no se aplica un hash a las contraseña almacenadas pero tenga en cuenta que en un entorno real esto debe hacerse.

#### **Recomendaciones De Uso**   
1. **Usar fake_data = True.**  
De esta forma el sistema se encarga de forma exitosa toda la coherencia necesaria.
Caso contrario, debe ser muy coherente con todos los datos, incluído el pasaje de fechas.     
Tener en cuenta que al crear un Personaje este utiliza las fechas de Cuenta para crear las propias y seguir un patrón lógico.     
También debe ser coherente en el caso de usando_personaje.      
La coherencia es fundamental para el proyecto ya que dará valores erróneos o casos bordes improbables impidiendo que algunos métodos no se puedan llevar a cabo de forma exitosa.   
Si bien se asignaron ciertas soluciones para solucionar casos incoherentes puede dar situaciones no esperadas.

2. **Almacenar objeto Personaje en vez de su ID**  
Esto genera mayor coherencia (por ejemplo en el uso de \__get_ultimo_personaje_creado__() que devuelve el último slot usado si es string en vez de utilizar las fechas)
Este detalle es útil cuando se interactúa con la base de datos, si solo trabaja con el objeto de forma de test no hace falta.

3. **Estado de sesión**  
Inicie siempre la cuenta como Offline (o BAN), aun así el proyecto esta realizado para soportar carga de Cuentas y Personajes con cualquier estado (Online, Offline, Ban y DELETE)

### **Personaje (Personaje.py)**
Aca se modela la clase Personaje que representa un personaje del juego, incluyendo atributos como nombre, clase, nivel, ubicación, etc.    
Contiene métodos para obtener y modificar comportamientos del personaje.    
Al igual que el modelo de cuenta se extiende a la clase Base y permite aleatorizar todos los datos de forma coherente utilizando el argumento fake_data=True. 

#### **Atributos**
- **id_personaje** (str): Identificador único del personaje.
- **id_cuenta** (str): ID de la cuenta asociada al personaje.
- **estado** (SessionState): Estado actual de sesión (Online/Offline).
- **ban** (bool): Estado de ban del personaje.
- **reset** (int): Cantidad de resets realizados por el personaje.
- **nivel** (int): Nivel actual del personaje (1-400).
- **raza** (Character): Raza del personaje (Dark Knight, Elf, etc.).
- **nombre** (str): Nombre del personaje.
- **ubicacion** (Maps): Mapa actual donde se encuentra el personaje.
- **fecha_creacion** (datetime): Fecha de creación del personaje.
- **fecha_inicio_sesion** (datetime): Fecha del último inicio de sesión.
- **fecha_ultima_desconexion** (datetime): Fecha de la última desconexión.
- **fecha_fin_penalizacion** (datetime): Fecha de fin de penalización si está baneado.
- **_data_aleatoria** (bool): Indica si se generaron datos aleatorios para el personaje.
- **_se_paso_cuenta_al_crear_pj** (bool): Indica si se pasó una cuenta al crear el personaje.

#### **Argumentos**
- **fake_data** (bool): Si es True, genera datos aleatorios para el personaje.
- **cuenta** (Cuenta): Cuenta asociada al personaje (para coherencia de fechas). 
- **agregar_objeto** (str): Si es 'obj' agrega el personaje a la cuenta como objeto, si es otro valor agrega solo el ID. En caso de error se lanza la excepción AddCharacterError.

> [!NOTE]  
> La decisión del parámetro agregar_objeto fue para simplificar el proceso de agregado del personaje a una Cuenta, la idea era evitar escribir la línea Cuenta.add_pj(personaje).  
> Es un método heredado del inicio del proyecto que se mantuvo pero es una solución que debe eliminarse ya que rompe con la lógica de responsabilidades:    
> Un personaje no tiene la responsabilidad de unirse a la Cuenta si no que la responsabilidad recae en la Cuenta.

#### **Funcionalidades De Un Personaje**
Algunas de las funcionalidades provista por un Personaje es:
- **Aumentar de nivel**: Si el Personaje no tiene nivel máximo puede aumentar de nivel.
- **Resetear un Personaje**: Si el Personaje cumple con el nivel puede realizar un reset.
- **Cambiar de mapa**: Si el Personaje contiene el nivel necesario puede cambiar de mapa.
- **Get & Trivialidades**
- **Resolución de métodos abstracto**: Se definen los métodos abstractos de Base.py

#### **Aleatoriedad** 
Al igual que el modelo Cuenta se debe utilizar el argumento "fake_data=True" para genera los datos aleatorios.    
Aquellos valores definidos al momento de instanciar un Personaje son mantenidos y no son generados de forma aleatoria.    
La lógica de aleatorización es la siguiente:
- **Id Personaje**: Se crea uno en formato UUID4 y se castea a cadena.
- **Reset**: Se obtiene un reset en en rango [0, 655]
- **Nivel**: Se obtiene un nivel en el rango [1, 400]
- **Ban**: El Personaje tiene un pequeño porcentaje (10%) de estar bloqueado.
- **Raza**:   
    La clase se elige según la cantidad de reset del Personaje.   
    Si tiene menos de 10 reset solo puede contener las clases iniciales ("Dark Knight", "Dark Wizard" y "Fairy Elf").    
    Si tiene menos de 50 reset puede contener cualquiera de las clases iniciales y además se agregan las clases "Magic Gladiator" y "Dark Lord".    
    Por último si tiene 50 reset o más puede contener cualquier clase o evolución.
- **Nombre**:    
    El nombre se genera con el método user_name() provisto por Faker pero para seguir un poco la cultura del juego se puede tener una combinación de (nombre + sinónimo de la clase en minúscula) o (nombre + sinónimo de la clase en mayúscula).     
    Por ejemplo, si el nombre del personaje es "matias" y la clase del mismo es "Blade Knight" (evolución del "Dark Knight") se desprenden las opciones: "matias", "matiasbk" y "matiasBK".
- **Ubicación**:   
    La ubicación del Personaje depende del nivel del mismo, según el nivel genera de forma aleatoria una ubicación.   
    Si es un Personaje recién creado o que realizó un reset y volvió al nivel inicial entonces depende del tipo de clase, las clases Fairy Elf y Muse Elf siempre inician en Noria el resto en Lorencia.


### **Utilidades**
El directorio src/utils contiene módulos con funciones y clases de utilidad:

- **utils.py** Módulo con funciones de utilidad general. Contiene las funcionalidades:
    - generar_caracteres_aleatorios(longitud): Genera caracteres alfanuméricos aleatorios establecidas por la longitud pasada por parámetro.
    - verificar_uuid(): Verifica que un identificador es de tipo UUID4.
    - verificar_campos(): Verifica que los campos de una consulta sean válidos.
    - obtener_nivel_de_mapas_disponibles(): Retorna el nivel de acceso a mapas del juego que puede acceder un Personaje. El mismo contiene 4 niveles:
        ``` python
        0 : Establece que el nivel 1 a 49 solo accede a mapas iniciales ('Lorencia' y 'Noria').

        1 : Establece que el nivel 50 hasta 59 solo accede a:  
            'Devias_1', 'Devias_2', 'Dungeon_1', 'Lorencia', 'Noria'

        2 : Establece que el nivel 60 hasta 99 solo accede a:  
            'Atlans_1', 'Atlans_2', 'Devias_3', 'Dungeon_2', 'Dungeon_3', 'Lost_Tower_1', 'Lost_Tower_2'

        3 : Establece que el nivel 100 hasta 199 solo accede a:  
            'Atlans_3', 'Crywolf', 'Icarus', 'Lost_Tower_3', 'Lost_Tower_4', 'Lost_Tower_5', 'Lost_Tower_6',
            'Tarkan_1', 'Tarkan_2', 'Valley_of_Loren'

        4 : Establece que el nivel 200 hasta 400 puede acceder a todos los mapas.
        ```
> [!NOTE]  
> Es una decisión de diseño que los niveles 2 y 3 no sean acumulativos con los niveles anteriores.    
> La idea detrás de esto es que haya Personajes en todos los mapas posibles.

- **constants.py**: Define constantes utilizadas en el proyecto. Las mismas están relacionadas a diccionarios de clases y sus sinónimos, niveles de acceso a mapas, items, etc.

- **Dado.py**: Clase para simular un Dado y las tiradas del mismo, es utilizado para generar eventos aleatorios.

- **Schema.py**:   
    Define el esquema de la base de datos operativa.   
    También provee de métodos que retornan la cantidad de columnas que tiene cada tabla siendo de utilidad para métodos como:  
    Driver.\_\_instancia_personaje_completo__() o Driver.\_\_instancia_personaje_completo__().

- **ErrorTypes.py**:    
    Define clases de excepción personalizadas para manejar errores específicos del proyecto.    
    Las clases de excepción están definidas por "grupos", es decir, para gestionar fallos en objetos Cuenta y Personaje, base de datos, ServerManager, ResponseTypes, etc.
    Algunas de las clases de errores son:   
    1. Objeto Cuenta y Personaje
        - **CreateAccountError**: Error al crear una Cuenta.
        - **CreateCharacterError**: Error al crear un Personaje.
        - **AddCharacterError**: Error al intentar agregar un Personaje a una Cuenta.
        - **ObjectNotFoundError**: Error de Cuenta o Personaje no encontrado.
        - **UpdateObjectError**: Error al actualizar un objeto.
        - **NotEnoughDataError**: Error de falta de información para un caso de uso.
        - **InvalidObjectError**: Error de objeto inválido (versión copia de TypeError).
        - **InvalidIdError**:  Error que determina que un ID de un Objeto es invalido.
    
    2. Errores para la base de datos
        - **DataBaseError**: Error general para un fallo con la base de datos.
        - **PreviouslyCreatedObjectError**: Error de intento de almacenar un objeto ya persistido.
        - **QueryResponseEmptyError**: Error que determina que una Query está vacía.
        - **ObjectNotCreatedError**: Error que determina que un objeto no esta persistido en la base de datos.
        - **TableNotCreatedError**: Error que determina que una tabla no fue creada.
        - **ObjectInconsistentWithDataBaseInformationError**: Error que determina que la información de un objeto y su versión en la base de datos son distintas.

    3. Para ResponseTypes  
        - **ResponseError**: Error en un objeto Response.

    4. ServerManager
        - **AddCacheServerManagerError**: Error al intentar agregar un objeto a la caché.
        - **GetCacheServerManagerError**: Error al intentar obtener un objeto de la caché.
        - **DeleteCacheServerManagerError**: Error al intentar eliminar un objeto de la caché.

- **decoradores.py**:    
    Contiene decoradores necesarios para distintas partes del sistema.   
    Actualmente se posee decoradores para facilitar los test y la escritura de logs.     
    Inicialmente se utilizaban decoradores para inyectar cuentas y personajes pero esto generaba distintos errores por lo que fueron eliminados.   

- **logger.py**:  
    Módulo para la gestión de logs, permitiendo registrar eventos y errores del sistema.   
    Es de tipo asíncrono (implementado con QueueListener y QueueHandler) para evitar cuello de botellas en el rendimiento.    
    Contiene trazabilidad automática y permite persistir en distintos formatos de escritura (texto y json).   
    Se utiliza un mecanismo de seguridad con el módulo atexit que garantiza escritura de logs incluso en cierres abruptos evitando la pérdida de información crítica.   
    Por último permite un modo verbose donde además de almacenar los logs en su correspondiente archivo (data/python/log/{file.log}) muestra la salida por consola.

    Utiliza niveles de prioridad.   
    El sistema de prioridad permite definir que tan auditable debe ser el sistema.   
    La granularidad de los datos van de mayor detalle a menor en nivel ascendente.
    - Nivel **1**: Almacena todos los eventos generados. Puede crecer rápidamente el peso de los archivos.
    - Nivel **2**: Almacena un poco menos que el nivel 1, permitiendo evitar auditar cada evento pero permite auditar los eventos que se consideran importantes.
    - Nivel **3**: Almacena solo el stdout de los métodos.
    - Nivel **4**: No almacena ningún detalle.

    Por defecto el proyecto se configura en prioridad de **nivel 3**.    
    Si desea cambiarlo debe modificar:  
    - El docker-compose.yml en la variable de entorno "MU_ONLINE_LOGS_LEVEL" del contenedor mu_online. 
    - Ingresar al contenedor y modificar la línea donde se define la instancia Logger en cada uno de los script que lo utilicen (consumer.py, GameEvents.py y Game.py).  
    Tenga en cuenta que la primera opción es global, esto significa que si aplica el nivel 1 este será el nivel de prioridad para todos los scripts que utilicen el logger.

    - **Formato/Esquema**:  
    Los logs pueden almacenarse en texto plano o en formato JSON.  
    Recomiendo utilizar el formato JSON ya que es más ligero y permite una mejor integración a cualquier servicio de analisis o visualización.  
    Esquemas: 
        - JSON: {"asctime": "\<hora-del-evento>", "levelname": "\<NIVEL-LOG>", "name": "\<Nombre-Modulo>", "message": "\<mensaje>", "trace-id": "\<uuid4>"}
            ``` json
                {
                "asctime": "2025-04-21 23:45:35,442", 
                "levelname": "INFO", 
                "name": "src.GameObjects.Driver", 
                "message": "[set_crear_tablas_iniciales] Iniciando proceso de la creación de las tablas iniciales...",
                "trace-id": "7b816630-0c44-4b86-80c6-3fa51540ab83"
                }
            ```
        - Texto Plano: \<hora-del-evento> \<NIVEL-LOG> \<Nombre-Modulo> \<mensaje> \<uuid4>
            ```
                2025-04-21 23:45:35,442 INFO src.GameObjects.Driver [set_crear_tablas_iniciales] Iniciando proceso de la creación de las tablas iniciales... [trace_id=7b816630-0c44-4b86-80c6-3fa51540ab83]
            ```
    
    Se puede trazar toda la ejecución del sistema ya que se almacena siempre el método que se está ejecutando (por ejemplo "[set_crear_tablas_iniciales]")  
    El decorador log_separador() permite generar el bloque de ejecución de un método separándolo con inicio-fin.  
    Por ejemplo dado el siguiente fragmento de log almacenado con una prioridad de nivel 1:

    ``` json
    {"asctime": "2025-05-03 01:33:54,699", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "==============inicio [get_personaje_aleatorio]==============", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,700", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "Paramertos: {'id_cuenta': None, 'online': True, 'limit': 1, 'uno_por_cuenta': True}", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,700", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "Query: SELECT DISTINCT * FROM tbl_personaje WHERE estado = 'Online'  GROUP BY id_cuenta ORDER BY RANDOM(); | es consulta: True", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,702", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "Se ejecut\u00f3 correctamente la query.", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,707", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "[__instancia_personaje_completo__]: VALIDO: True | cant_PJS: 1 | TODAS_LAS_COL: 13", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,708", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "ServerManager:True | Tiene todas las columnas: True | Cantidad de PJS: 1", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,708", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "El Personaje esta cargado en caché.", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    {"asctime": "2025-05-03 01:33:54,709", "levelname": "INFO", "name": "src.GameObjects.Driver", "message": "===============fin [get_personaje_aleatorio]================", "trace_id": "3126f662-9c9b-4665-8a9b-8858d2854ec4"}
    ...
    ``` 

    Del bloque provisto podemos ver el proceso de obtención de un Personaje Aleatorio con el método:  
    ``` python 
    Driver.get_personaje_aleatorio(id_cuenta,online,limit,uno_por_cuenta)
    ``` 
    Los argumentos:  
    - **id_cuenta** (Cuenta|str|None): Si se especifica trae un Personaje aleatorio de la Cuenta especificada. Por defecto es None.  
    - **online** (bool): Establece que el/los personaje/s a traer debe tener un estado Online. Por defecto es Online.  
    - **limit** (int): Establece cuantos personajes se deben recuperar. Por defecto es 1.  
    - **uno_por_cuenta** (bool):    
        Se utiliza para recuperar personaje aleatorios pero solo uno por cuenta evitando así casos de error como traer 5 personajes para iniciar sesión y que 3 de ellos esten en la misma cuenta generando una situación incoherente. Por defecto es True.  

    Del mismo podemos entender que:  
    - **Parámetros** : Se pasaron los parámetros 'id_cuenta' = None, 'online' = True, 'limit' = 1 y 'uno_por_cuenta' = True.
    - **Query generada**: La query generada para el método es: "SELECT DISTINCT * FROM tbl_personaje WHERE estado = 'Online' GROUP BY id_cuenta ORDER BY RANDOM()"
    - **Ejecución exitosa de la query**: "Se ejecut\u00f3 correctamente la query." 
    - **Se obtiene el objeto Personaje basado en los datos**: Se llama al método \_\_instancia_personaje_completo__() que retorna el objeto Personaje correspondiente a los datos de la base de datos. Del mismo se verifica si hay una instancia ServerManager, si estan todos los campos y cuantos Personajes se deben devolver.
    - **Obtención por caché**: En el ejemplo el objeto ya estaba cargado en la caché de la instancia ServerManager logrando evitar el cálculo para generar la instancia y retornarla. En caso que no estuviera por caché simplemente menciona que no existe en caché y que se crea la instancia, paso siguiente se crea otro log que indica que se cargó el (o las) instancia al caché.


### **Resolución de problemas a través de logs - Ejemplo práctico**
Si bien el proyecto ya fue testeado y corroborado su correcto funcionamiento me gustaría mostrar como gestionar el log (junto a bash) para detectar y solucionar un fallo.    
Dado que se generan muchos eventos por segundos es difícil seguir completamente toda la ejecución del código por lo que debe hacerse en partes.  

> [!IMPORTANT]  
> Tener en cuenta que algunos datos observados en los logs pueden haber sido cambiado en la versión final, como nombre de métodos, nombre o cantidad de parámetro, redundancia (como validaciones), mayór detalle, etc.     
> Lo importante de esta explicación es entender cómo utilizar los logs para depurar algún error en caso que intente extender funcionalidad al proyecto y estas fallen.   

Por ejemplo, en una de las pruebas de la clase Game.py se obtuvo un fallo crítico que generó el cierre del script.   
El contexto es el siguiente:  
1. Se inicia Game.py por varias horas para ver si todo funciona correctamente
2. Se imprime que el evento actual a ejecutarse es el 30.
3. Este evento en GameEvents.py hace referencia al evento "unión a una guild" en la cual un Personaje "P" propone la unión a una guild "G" y el master (líder del clan) decide si lo acepta.
4. Game.py imprime una pantalla de ERROR y retorna un exit 1.
        <img src="https://i.ibb.co/HfDgkLtW/1-mensaje-de-error-gamepy.png"  width="auto" height="auto"> 
    <!-- <img src="./images/solucion_error_con_logger/1_mensaje_de_error_gamepy.png"  width="auto" height="auto">  -->
    
    [Link Imagen](https://i.ibb.co/HfDgkLtW/1-mensaje-de-error-gamepy.png) 
5. Se inicia el proceso de análisis del error:
    - Se busca el log correspondiente a Game.py que se llama "logs_game.log"

        ``` bash
        $ tail data/python/logs/logs_game.log
        ``` 
    - El mismo se observa:
        <img src="https://i.ibb.co/6c0z844X/2-log-generado-en-gamelog.png"  width="auto" height="auto"> 
        <!-- <img src="./images/solucion_error_con_logger/2_log_generado_en_gamelog.png"  width="auto" height="auto">  -->
        
        [Link Imagen](https://i.ibb.co/6c0z844X/2-log-generado-en-gamelog.png)    

        Indica que al intentar generar el evento 30 se lanzó una excepción de tipo AtrributeError al intentar acceder a un atributo en un objeto de tipo NoneType.   
        Esto nos indica que al intentar generar el evento puede que haya fallado alguno de los métodos del evento, devolviendo un None.      
        Podría deberse a una mala comunicación entre la base de datos y el pseudo-ORM, recuperación por caché o algún cambio implementado que no fue verificado a través de los test.  
        El flujo de GameEvents para el evento 30 es el siguiente:
        ``` 
        1.  Se verifica si hay guild creadas para iniciar el evento.   
            Si no existe se retorna un Response, caso contrario se continua con el flujo ->   
        2.  Se consigue un pj online y sin guild 
            -> Si no consigue PJ entonces se devuelve un Response de fallo, caso contrario se continua el flujo ->
        3.  Se obtiene una guild aleatoria ->   
        4.  Se obtiene el id del master  -> 
        5.  Se obtiene el objeto Personaje del master  ->
        6.  Se utiliza información del máster para calcular la "probabilidad" de aceptación del solicitante ->  
        7.  Se calcula la probabilidad de aceptación ->  
        8.  Si se acepta la solicitud 
            -> Se obtiene una lista de los miembros del clan para almacenar en el Response ->  
            Si no se acepta sigue el flujo -> 
        9.  Se genera el Response ->  
        10. Se Retorna el Response
        ``` 
        A priori podemos pensar que falló alguno de los métodos tras algún cambio sin haberse corrido nuevamente el test correspondiente.  
        Por ahora lo que sabemos es que este método fallido no está devolviendo el correspondiente objeto.

    - Se procede con buscar los últimos logs generados en el log general:
        ```
        $ tail data/python/logs/logs.log
        ``` 
        <!-- <img src="./images/solucion_error_con_logger/3_lectura_de_log_en_logslog.png"  width="auto" height="auto">  -->
        [Link Imagen](https://i.ibb.co/20YC0kZh/3-lectura-de-log-en-logslog.png)      
        <img src="https://i.ibb.co/20YC0kZh/3-lectura-de-log-en-logslog.png"  width="auto" height="auto">        

        Las representaciones son (en orden superior a inferior)    
        - Verde: Parámetros pasados al método get_personaje_por_id() -> Sin errores.   
        - Amarillo: Donde posiblemente empieza la falla. Query a la base de datos. Posible Retorno: None. 
        - Rojo: Falla del método con la obtención de una excepción de tipo TypeError.
        
        De esta rápida visualización podemos entender el siguiente flujo:   

        1. Se inicia la búsqueda por ID del máster (punto 5) para obtener el objeto del mismo.
        2. Se supera los procesos de validación de ID.
        3. Se realiza la query en búsqueda del Personaje máster de la Guild en la base de datos.
        4. Se realiza con éxito la query. Se retorna una lista que debe contener tuplas con los valores de campo del Personaje.
        5. Se inicia el proceso de obtención de la instancia Personaje basado en la del punto anterior.
        6. Se lanza la excepción TypeError. Al intentar verificar la cantidad de columnas de la consulta realizada en el punto (actual) 4.

        Por ende se puede interpretar que el error esta que en el punto 4: no se recibe una respuesta válida y devuelve None.  
        La query del punto 4 es:   
        ``` sql
        SELECT * FROM tbl_personaje WHERE id_personaje = '{id_personaje}' AND estado != 'DELETE';
        ``` 
        Los candidatos a posibles errores son: 
        1. **El id_personaje no existe en la base de datos**   
            Si este es el caso debería estar fallando el método Driver.set_personaje(...) que es muy poco probable ya que se testea si el Personaje fue agregado o que se haya agregado el Personaje de forma manual (y no recomendada) a la Cuenta generando inconsistencia en la base de datos (cosa que no sucede dada la implementación).
        2. **El Personaje fue eliminado en algún momento y no se eliminó la guild y los miembros de la misma**  
            El método Driver.set_borrar_personaje(...) además de eliminar un personaje (cambiar el estado a DELETE en la base de datos y en el objeto) gestiona la eliminación de la información en la Cuenta (eliminar slot y decrementa la cantidad de personajes asociados) y si el mismo esta en una guild la eliminación de su membresía o, en caso que sea el líder, la eliminación de la guild junto a todos sus miembros.   
            Este caso puede ser un poco más probable inicialmente.
        3. **Algún cambio realizado y no ejecutado los correspondiente test**:   
            Dado que a medida que se diseñan los eventos se realizan cambios puede que se haya realizado uno y no se ejecutará los test para detectar algún error. También es candidato.   

        Para encontrar la causa exacta por intuición probe primero el segundo:
        1. Observo el estado del Personaje con el ID: "b24fd2ea-8feb-4f8c-b4ae-d44b5f099768".  
            Para eso utilizo el script "./data/python/db/interactuar_db.py" que permite de forma sencilla y desde la terminal interactuar con la base de datos SQLite3.
            ``` bash
            $ python data/python/db/interactuar_db.py "SELECT * FROM tbl_personaje WHERE id_personaje = 'b24fd2ea-8feb-4f8c-b4ae-d44b5f099768';"
            ``` 
            Obteniendo como resultado:  
            
            <img src="https://i.ibb.co/MY6PGHc/4-query-hacia-db-para-conocer-informacion-pj.png"  width="auto" height="auto"> 
            <!-- <img src="./images/solucion_error_con_logger/4_query_hacia_db_para_conocer_informacion_pj.png"  width="auto" height="auto">  -->
            
            [Link Imagen](https://i.ibb.co/MY6PGHc/4-query-hacia-db-para-conocer-informacion-pj.png)      
            Se confirma que el Personaje fue eliminado en algún momento (y por ende existe).

        2. Se obtiene la fecha de eliminación del Personaje para conocer el flujo de ejecución del método Driver.set_borrar_personaje(...).   
        Dado que el mensaje de log para un evento de eliminación es:   
        "El Personaje \<id_personaje> fue eliminado de la Cuenta y de la base de datos" se utiliza para buscar el momento exacto del evento.  
        
            <!-- <img src="./images/solucion_error_con_logger/5_busqueda_evento_eliminacion.png"  width="auto" height="auto">    -->
            <img src="https://i.ibb.co/JWD8SD4c/5-busqueda-evento-eliminacion.png"  width="auto" height="auto">   
            
            [Link Imagen](https://i.ibb.co/JWD8SD4c/5-busqueda-evento-eliminacion.png)     
        Del mismo se obtiene:  
            <!-- <img src="./images/solucion_error_con_logger/6_resultado_busqueda_evento_eliminacion.png"  width="auto" height="auto"> -->
            <img src="https://i.ibb.co/fYC55vgt/6-resultado-busqueda-evento-eliminacion.png"  width="auto" height="auto">
            
            [Link Imagen](https://i.ibb.co/fYC55vgt/6-resultado-busqueda-evento-eliminacion.png)    
        Es decir, ya tengo el momento exacto en que se genera, lo siguiente es buscar en un rango muy finito los eventos sucedidos y seguir el flujo de eventos para ver si puedo detectar el error.

        3. Se busca por rango de fechas:  

            <!-- <img src="./images/solucion_error_con_logger/7_busqueda_de_evento_por_rango_de_fecha.png"  width="auto" height="auto">    -->
            <img src="https://i.ibb.co/qMjzq35q/7-busqueda-de-evento-por-rango-de-fecha.png"  width="auto" height="auto">   
            
            [Link Imagen](https://i.ibb.co/qMjzq35q/7-busqueda-de-evento-por-rango-de-fecha.png)       

        4. El resultado obtenido del comando awk es el siguiente:  

            <!-- <img src="./images/solucion_error_con_logger/8_deteccion_del_error_critico.png"  width="auto" height="auto">    -->
            <img src="https://i.ibb.co/Wv6NKws4/8-deteccion-del-error-critico.png"  width="auto" height="auto">   
            
            [Link Imagen](https://i.ibb.co/Wv6NKws4/8-deteccion-del-error-critico.png)       
            Lo anterior al primer rectángulo verde (es decir, previa al método set_eliminar_personaje_de_guild(...)) es el proceso del método Driver.set_borrar_personaje(...).  
            
            1. Podemos observar que el Personaje cambia su estado y fecha_ultima_desconexion en la base de datos y en el objeto, luego empieza el proceso de revisión de pertenencia a una guild.  
            2. Se detecta que el personaje pertenece a una guild con id "77b078eb-91a5-4bf4-a394-f961799dcad0".
            3. Se obtiene máster de la guild encontrada.
            4. Si bien no es especificado en ese momento, el id master y el id del personaje eliminado son el mismo.
            5. Empieza el metodo set_eliminar_personaje_de_guild()
            6. Se lanza una excepción al encontrar un error: "El objeto Logger no tiene el atributo info".    
            Los métodos de la clase Driver cuando fallan tienden a retornar un valor que especifica un error, en este caso None.

        5. Una vez detectado el error buscamos el método set_eliminar_personaje_de_guild() y buscamos la linea que genera el error.
        6. Se detecta que se había dejado una línea descomentada con la forma: Logger.info, producto de la versión inicial del uso de logger que fue descomentada por accidente.
        7. Se elimina y se verifica el método. 
        8. Se soluciona el problema.

## **Sistema Caché: ServerManager**

El ServerManager es un sistema caché diseñado específicamente para el contenedor mu_online.     
Su función principal es gestionar los objetos del juego (Cuentas y Personajes) de manera centralizada, devolviendo los objetos en memoria en tiempo constante.  
Fue diseñado con un patrón singleton para asegurar una única instancia de la clase logrando tener un único punto de acceso global para la gestión de los objetos.
Esta implementado en "./data/python/src/ServerManager/".

El mismo permite:
- **Consistencia de Datos**: Asegurar que solo exista una única versión de cada objeto en memoria, evitando inconsistencias y errores.
    - **Trabajar solo con ID**: Permitir que los métodos utilizados en clase Driver puedan funcionar solo con el ID principal del objeto, de esta forma si ya fue cargado el objeto en caché puede modificarse el objeto principal sin tener que pasar el argumento como objeto.
- **Eficiencia**: Reducir la necesidad de acceder a la base de datos repetidamente.
- **Coherencia**: Coordinar las operaciones entre diferentes partes de la aplicación, garantizando que los cambios en los objetos se reflejen correctamente en la base de datos.
- **Liberación automática de memoria**: Liberar objetos no utilizados cuando se llega a un limite especificado.

Una clase ServerManager implementa un LRUObject que es una clase contenedora que implementa la lógica básica para el algoritmo LRU (Least Recently Used).  
El objetivo del mismo es envolver cualquier objeto y añadirle metadatos de uso que permite registra exactamente cuándo fue accedido por última vez llevando un histórico de cuántas veces se utilizó.
De esta forma el ServerManager utiliza LRUObject para implementar el sistema de caché.

<!-- <p align="center"> <img src="./images/diagrama_de_clase_ServerManager_&_LRUObject.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/xqchn0kc/diagrama-de-clase-Server-Manager-LRUObject.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/xqchn0kc/diagrama-de-clase-Server-Manager-LRUObject.png)

> [!NOTE]   
> ¿Por qué utilizar esta estrategia caché y no utilizar algo como Redis, memcached o cualquier otro sistema para gestionar el caché?  
> Bueno, dado que ya había utilizado antes Redis, hay un proyecto publicado en mi perfil, me pareció interesante intentar usar un enfoque nuevo, al fin y a cabo estos proyectos nacen de mi curiosidad y ganas de aplicar nuevos conceptos y estrategias.   
> Iniciar un contenedor de Redis es fácil, como también cambiar los métodos de la clase Driver para interactuar con el sistema caché, así que en el caso que saliera mal o no fueran tan eficiente no era un trabajo complejo realizar el cambio.   
> Realizar este enfoque de caché en Python fue divertido, sumado a que aprendí distintas estrategias de aplicación para caché, también aprendí un poco más cómo funcionan internamente los distintos sistemas de caché del mercado.   
> Del lado que se mire, fue una buena idea resolverlo de esta forma, y a nivel de perfomance cumple bien con la naturaleza del proyecto.   
> Por cierto, si deseas leer el proyecto que menciono es: "Proyecto de disponibilización de datos [ETL-Postgres-FastAPI-Redis] - Matías Alvarez"

### **Estructura y Funcionalidades**
- **LRUObject**: 
    - **Estructura Interna**:
        - **obj**: Almacena el objeto envuelto.
        - **ultimo_acceso**: Se almacena el timestamp de cada acceso, la primera vez se almaecna el momento de creación.
        - **contador_de_acceso**: Cuenta cuantas veces se accedió al mismo. Inicia en cero.

    - **Funcionalidades**:
        - **touch()**: Actualiza el contador de acceso y actualiza el tiempo de último acceso.
        - **get_obj()**: Retorna el objeto almacenado.

> [!TIP]    
> La estrategia LRU generalmente se implementa un atributo booleano con objetivo de determinar un bloqueo del mismo.    
> El objetivo es evitar eliminar el objeto hasta que el mismo se deje de utilizar.    
> Dado el diseño del proyecto con una base de datos SQLite y sin uso multihilo me pareció innecesario implementarlo.    

- **ServerManager**:
    - **Estructura**:
        - **_cuentas**: Diccionario que almacena \<id_principal : objeto>.
        - **_personajes**: Diccionario que almacena \<id_principal : objeto>.
        - **_cant_max_objetos**: Entero que representa la cantidad de objetos que se puede tener hasta empezar a vaciar por estrategia LRU.
        - **_nombre_DB**: Nombre de la base de datos.
        - **ruta**: Ruta hacia la base de datos.

    - **Funcionalidades**:
        - **agregar_objeto_a_cache(obj)**: Añade objeto al caché correspondiente si no existe.
        - **eliminar_objeto_en_cache(obj)**: Elimina objeto del caché si existe.
        - **get_objeto_en_cache(id)**: Recupera objeto actualizando sus metadatos de acceso.
        - **limpiar_objetos_inactivos(segundos)**:  Elimina objetos no accedidos en un período especificado.
        - **objeto_cargado_previamente()**: Verifica existencia de objeto en caché específico.
        - **cant_cuentas_cargadas()**: Retorna cantidad de cuentas en caché.
        - **cant_personajes_cargados()**:     Retorna cantidad de personajes en caché.
        - **set_cantidad_objeto_en_cache()**: Configura el límite máximo de objetos almacenables. 


> [!NOTE]  
> Otra particularidad del ServerManager es que establece la ruta del "servidor".    
> La clase Driver puede definir una ruta de forma dinámica a través de un argumento pero siempre prioriza la de ServerManager a menos que se especifique lo contrario.     
> Por defecto apunta a "./data/python/db/proyecto_matias_alvarez.db".

El flujo de uso del ServerManager es el siguiente:   

<!-- <p align="center"> <img src="./images/flujo_servermanager.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/wF7Y4yQn/flujo-servermanager.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/wF7Y4yQn/flujo-servermanager.png)

> [!IMPORTANT]   
> En la acción "Almacenar objeto en caché" previamente se consigue el objeto a través de la interacción con la base de datos y este se almacena.   
> Cuando se solicita el ID todavía no se interactuó con la base de datos.  

## **Capa de acceso a los Datos: Driver.py**
La clase Driver es la capa de acceso a datos, proporcionando una interfaz para interactuar con la base de datos operativa.    
Es esencial para la coherencia del proyecto, asegura que todas las partes de la aplicación trabajen con los mismos datos.       
Se integra con ServerManager garantizando de esta forma que los objetos en memoria estén sincronizados con la base de datos y también que se pueda recuperar de forma rápida.

> [!NOTE]    
> Puede cambiar el inicio de Driver para que no utilice ServerManager.   
> No es recomendable, dado que perderá perfomance, pero si desea ver la diferencia entre el tiempo que tarda la interacción con la base de datos puede hacerlo.  

Driver tiene distintas funcionalidades, inicialmente establece y gestiona la conexión a la base de datos, realiza el CRUD a través de distintos métodos, garantiza las transacciones y en caso de falla vuelve su estado original a la base de datos y a los objetos.  
Los objetos son gestionados a través de un pseudo-ORM.   
Si no desactivó el uso del ServerManager el mismo gestionará los objetos a nivel de memoria, permitiendo recuperarlos en tiempo constante.

Todos los métodos contienen su respectiva documentación y si desea puede extender sus propios métodos.

### **Convenciones de Nomenclatura**:

Los métodos del Driver siguen una convención de nomenclatura clara:

- Los métodos que retornan objetos comienzan con "get_{nombre_objeto}".
- Los métodos que retornan listas de objetos/ids comienzan con "get_list_". 
    - Estos aceptan un parámetro opcional limit.    
      Si se proporciona limit=1, el método retorna un único objeto en lugar de una lista.       
      Si limit=None, se retornan todos los objetos que coinciden con los criterios de la consulta.
    - Si no hay elementos se retorna una lista vacía.
- Los métodos que retornar un id comienzan con "get_id_{objeto}_"
- Los métodos que retornan cantidades comienzan con "get_cant_{objeto}_{accion}"

> [!TIP]  
> Avanzado el proyecto me di cuenta que puede ser un error conceptual el uso de get_list...() con limit=1 devolviendo un objeto en vez de lista.  
> Lo correcto sería hacer una separación con otro método con nombre get_\<objeto>_...() para el caso que se quiera un objeto en vez de una lista al usar limit = 1.   
> Esta corrección se fue realizando pero hay métodos que todavía no fueron "separados".


### **Funcionalidades De Driver**
La clase Driver contiene muchos métodos pero se pueden agrupar en distintos tipos como:  

- **Generales** (de una base de datos):  
    - **commit()**: Genera un Commit en la base de datos.  
    - **conectar()**: Genera la conexión con la base de datos.  
    - **desconectar()**: Desconecta la conexión con la base de datos.  

- **Base**: Los métodos Base necesarios para el funcionamiento de los métodos. La mayoria de los mismos utilizan varios de estos.  
    - **upt_tabla()**:   
        Método en cargado de crear y ejecutar la query para actualizar la base de datos.    
        Como buena práctica intenta limpiar consultas incorrectas o de tipo de inyección SQL, pero es innecesario para nuestro caso de uso basado en SQLite. 

    - **Creación de Instancia** : Métodos encargado en la transformación de los datos de la DB en su objeto correspondiente.  
        - __instancia_personaje_completo__(consulta:list): Retona una lista que contiene uno o más Personajes basado en una consulta.
        - __instancia_cuenta_completa__(consulta:list): Retona una lista que contiene uno o más Cuentas basado en una consulta.

    - **execute(query, es_consulta, fetch_one:bool, \**kwargs)**:   
        Método encargado de toda la ejecución de query.   
        Permite definir si es un comando (update, insert, etc) utilizando es_consulta=False de esta forma se realiza el commit() o consulta (es_consulta=True).   
        Se encarga de retornar una tupla con los campos especificados (fetch_one=True) o una lista (fetch_one=False).   
        En caso que este utilizando un comando puede pasar el argumento parametros=(campo1, campo2,..,campoN) para parametrizar.  

    - **restaurar_objetos()**: Restaura objetos a su estado original, usado en casos de rollback antes fallos.

    - **rollback(nombre_metodo, msg_error, obj_restaurar:list)**:  
        Genera rollback en la base de datos y en los objetos (si es necesario).  
        Garantiza que en caso de falla todo vuelva al estado inicial. Se generan logs.

    - **no_se_proceso_solicitud(nombre_metodo, mensaje, retornar)**: Método que genera logs en caso de falla en una solicitud y retornar el valor esperado en caso de falla.
    - **get_list_personajes_por_consulta_especifica**:

    - **get_list_cuenta_con_personajes_por_consulta_especifica**:    
        Retorna una lista con cuentas que tienen instancias Personajes.  
        En general es utilizado siempre que haya una consulta con distintas necesidades.  

    - **Validadaciones y Obtención de objetos**: Métodos encargados de validar objetos y IDs.    
        - Validar:  
            - **validar(obj, tipo_esperado, throw_exc:bool=True)**: Valida un objeto según lo especificado en el argumento "tipo_esperado" (cuenta, personaje y id).
            - **forzar_objeto(obj, tipo:str, throw_exc:bool=True, \**kwargs)**:    
                En caso que el objeto sea un ID se obtiene su versión en objeto.    
                Se intenta inicialmente obtener de la caché, caso contrario, se utiliza la base de datos y el método correspondiente para crear el objeto.

- **Set**: Método para establecer valores en la base de datos. Algunos de estos métodos son:     
    - **set_crear_tablas_iniciales()**: Se encarga de crear las tablas del proyecto.  
    - **set_cuenta()**: Establece una Cuenta.
    - **set_personaje()**: Establece un Personaje.
    - **set_guild()**: Establece una guild.
    - **set_personaje_a_guild()**: Establece un Personaje a una guild.
    - **set_eliminar_personaje_de_guild()**: Elimina un Personaje de la guild.
    - **set_borrar_personaje()**: Elimina un personaje.
    - **set_nivel()**: Establece un nivel a un Personaje.
    - **set_ban()**: Establece un bloqueo de un objeto.
    - **set_unban()**: Establece el desbloqueo de un objeto
    - **set_reset()**: Establece un Reset a un Personaje.
    - **set_ubicacion()**: Establece la ubicación de un Personaje.
    - **set_iniciar_sesion()**: Establece el inicio de sesión de un objeto.
    - **set_cerrar_sesion()**: Establece el cierre de sesión de un objeto.


- **Get**: Métodos de obtención de datos en un correspondiente tipo.
    - **get_id_cuenta_aleatoria()**: Obtención de un ID de una Cuenta aleatoria.
    - **get_id_personaje_aleatorio()**: Obtención de un ID de un Personaje Aleatorio
    - **get_guild_de_personaje()**: Obtención de la guild de un Personaje.
    - **get_cantidad_de(tabla)()**: Obtención de cantidad de registros en una tabla especificada.
    - **get_list_cuenta_con_slot_disponibles()**: Obtención de una lista de cuenta que tienen espacio para un Personaje.
    - **get_cantidad_de_conectados()**: Obtención de la cantidad de usuarios conectados (cuentas).
    - **get_list_personaje_segun_raza()**: Obtención de una lista de Personaje de una o varias razas/clases especifacadas.
    - **get_list_personajes_mismo_mapa()**: Obtención de una lista de Personajes en un mismo Mapa.
    - **get_personaje_aleatorio()**: Obtención de un Personaje aleatorio.

- **Verificación**  
    - **_hay_conexion()**:  Verifica si hay conexión con la base de datos.  
    - **se_habilito_servidor()**: Retorna si se paso una instancia ServerManager.  
    - **verificar_existencia_tabla(tabla)**: Verifica si existe una tabla
    - **verificar_existencia_todas_las_tablas()**: Verifica si existen todas las tablas definidas en Schema.py
    - **verificar_existencia_guild_por_id()**: Verificar si existe una guild basado en un ID.
    - **se_paso_una_cuenta()**: Verifica si se paso una instancia Personaje.
    - **se_paso_un_personaje()**: Verifica si se paso una instancia Cuenta.

- **Métodos privados**: Necesarios para la resolución de otros métodos de la clase.
    - **__set_estado_sesion__()**: Establece la lógica para cambio de sesión de un objeto.
    - **__set_personaje_a_cuenta__()**: Establece la lógica de establecimiento de un Personaje a una Cuenta.
    - **__get_tabla__()**: Retorna la tabla específica para un tipo de objeto.
    - **__upt_objeto__()**: Comando que actualiza los valores de un objeto.
 
Cada "grupo" tiene una extensa cantidad de métodos además de los mencionados junto a sus parámetros correspondientes.   
Cada método está documentado, por lo que se puede leer en la clase Driver para entender su funcionamiento.   

> [!NOTE]  
> Para evitar estar validando/forzando constantemente un objeto ó un ID una vez que es verificado no hace falta volverse a validar.  
> Para habilitar este mecanismo debe pasarse el argumento verificar_objetos=False en los métodos que son llamados.   
	
### **Coherencia y Lógica Para El Simulador**
Durante todo el proyecto una de las palabras que mas leerá es "Coherencia".    
Todo el sistema se realizó para que sea coherente simulando un servidor de Mu.     
Desde las interacciones y cambios generados desde un inicio de sesión, eliminación, incluso hasta cuando se generan datos aleatorios.    
Lograr el objetivo de tener una alta coherencia es un reto.    
Si el sistema no es coherente genera problemas en algún momento y debe solucionarse cuanto antes.   
Por ejemplo, se puede estar interactuando con un objeto que ya no existe, o incluso como el ejemplo de error solucionado usando el sistema de log y la terminal que generaba un error fatal que hacía que terminará la ejecución de Game.py.

Algunos ejemplos de manejo de coherencia en el proyecto se encuentran al:
- **Crear una Cuenta**: Debe tenerse en cuenta:
    1. **Fechas**:
        - **Fecha de creación**: Fecha base para calcular el resto de las fechas.
        - **Fecha de inicio de sesión**: Siempre es superior a la fecha de creación pero debe tener en cuenta el estado de la Cuenta para determinar la última desconexión.
            - **Offline**: 
                1. **Nunca inicio sesión**: Fecha de desconexión es nulo.
                2. **Inicio sesión alguna vez**: Fecha de desconexión es superior a fecha de inicio de sesión.
            - **Online**:  
                1. **Primera vez que inicia sesión**: Fecha de última desconexión es nula.
                2. **Re ingreso**: Fecha de última desconexión es menor a fecha de inicio de sesión.
        - **Fecha de última desconexión**: Explicado en el contexto cuando esta online pero hay que tener en cuenta cuando se genera un DELETE del Personaje:
            - **Delete**: Fecha de última desconexión es mayor a fecha de creación e inicio de sesión.
        - **Fecha de desbloqueo si la cuenta esta bloqueada**: Fecha de penalización es mayór a última desconexión e inicio de sesión.

    2. **Estado**:
        - No puede tener Personajes en uso si la Cuenta esta Offline o BAN.
        - No puede tener más de un personaje en uso.

- **Crear un Personaje**:
    1. **Fechas**: La estrategia de fechas es la misma que en la creación aleatoria de una Cuenta pero ahora se utilizan las fechas de Cuenta como referencia.
        - No se puede crear un Personaje antes que una Cuenta.
        - No se puede desconectar una Cuenta antes que un Personaje.

    2. **Estado**: 
        - No puede estar Online un Personaje si la Cuenta está Offline, BAN o DELETE.
        - No puede estar Online un Personaje si la Cuenta está Online pero no tiene un Personaje en uso.

- **Establecer una Cuenta en la base de datos**:
    - La Cuenta debe ser válida (instancia y ID de Cuenta).
    - Si tiene Personajes asociados los mismos deben estar persistido en la base de datos.
    - Debe tenerse en cuenta el estado hablado en los incisos anteriores.
    
- **Establecer un Personaje en una Cuenta**:
    - La Cuenta debe ser válida (instancia y ID de Cuenta).
    - El Personaje debe ser válido (instancia y ID de Personaje).
    - La Cuenta debe tener un slot para almacenar el Personaje.
    - La Cuenta debe aumentar la cantidad de Personajes asociados en uno (objeto y base de datos).
    - Si el Personaje esta jugando:
        - La Cuenta esta Online: 
            - Esta usando otro Personaje: El Personaje establecido cambia su estado a Offline.
            - No esta usando ningún Personaje: La Cuenta (objeto y base de datos) debe cambiar su estado usando_personaje a True.
    - Si se persiste en la base de datos:
        - Se debe persistir la Cuenta y los Personajes. En caso de falla debe eliminarse todo.
        - El slot asociado al Personaje en la Cuenta (objeto) y en la base de datos debe ser el mismo.
    - Las Fechas del Personaje deben ser coherentes con la Cuenta y los demas Personajes (si existen).

- **Crear una guild**:
    - El Personaje debe ser válido (instancia y ID de Personaje).
    - El Personaje debe estar Online, No tener otra Guild y cumplir con el minimo de reset requeridos.

- **Unirse a una guild**:
    - El Personaje debe ser válido (instancia y ID de Personaje).
    - La guild debe existir.

- **Eliminar una guild**:
    - El Personaje debe ser válido (instancia y ID de Personaje).
    - La Guild debe existir.
    - La guild debe ser eliminada de tbl_guild_info y tbl_guild_members.

- **Establecer estado de Sesión**:
    - El Personaje o Cuenta debe ser válido (instancia y ID principal del objeto).
    - Cuenta:
        - Estado a cambiar: **Offline**
            - Si esta jugando (con un Personaje): Debe desconectarse el Personaje, actualizar la información de última desconexión y cambiar usando_personaje a False.
            - Se debe actualizar el estado a Offline y la fecha de última desconexión.
        - Estado a cambiar: **Online**
            - Se debe cambiar el estado a Online.
            - Se debe actualizar la fecha de inicio de sesión.
    - Personaje:
        - Estado a cambiar: **Offline**
            - Cambiar estado a Offline y actualizar fecha de última desconexión.
            - Se debe cambiar el estado de usando_personaje a False.
        - Estado a cambiar: **Online**
            - Se debe cambiar el estado a Online.
            - Se debe actualizar la fecha de inicio de sesión.
            - Se debe cambiar el estado ed usando_personaje a True.
        - Estado a cambiar: **Ban**:
            - Debe cambiar el estado de sesión a BAN.
            - Debe actualizarse el campo y atributo a ban = 1.
            - Si estaba Online al momento del bloqueo debe actualizar la información de última desconexión y si estaba usando un personaje cambiar su atributo flag a False.
            - Debe establecerse la fecha de fin de penalización a un valor mayor a la fecha del momento de generar el bloqueo.

- **Eliminar un Personaje**:
    - El Personaje debe ser válido (instancia y ID de Personaje).
    - En su Cuenta asociada:
        - Debe desconectarse el Personaje (llevando a cabo todos los detalles mencionados anteriormente).
        - Debe eliminarse del slot asociado al Personaje en la cuenta cambiando su valor a None.
        - Debe decrementarse la cantidad de personajes asociados en uno o establecerse en 0 si es el único Personaje que tenía.
    - En el Personaje:
        - Debe cambiarse el estado de sesión del objeto y base de datos a DELETE.
    - Si esta unido a una guild
        - Es miembro: Debe eliminarse su información de la base de datos decrementando en uno la cantidad de miembros de la guild.
        - Es master: Debe eliminarse toda la información de la guild junto a sus miembros.

- **Eliminar una Cuenta**:
    - Se sigue un enfoque similar a un Personaje, pero eliminando primero los personajes asociados y luego la cuenta.

Todos estos detalles fueron tenidos en cuenta a la hora de diseñar e implementar las distintas abstracciones y la gestión con la capa de acceso a los datos.  

## **ResponseTypes** 
Las clases definen la estructura de los objetos de respuesta utilizados para comunicar los resultados de los eventos del juego.      
Están definidas en "/data/python/src/response/ResponseTypes.py".   
La clase Response es la clase base, y las clases ResponseCuenta, ResponsePersonaje y ResponseGuild extienden esta clase para proporcionar información específica sobre cuentas, personajes y clanes, respectivamente.     
Estas clases de respuesta proporcionan una estructura consistente y estandarizada para la comunicación entre los componentes del sistema, especialmente entre el generador de eventos (GameEvents.py) y el consumidor de eventos (consumer.py).

- **Response**:
    - **evento_timestamp** : timestamp de generación del evento.
    - **tipo_evento** : nombre del evento.
    - **estado** : Estado del evento. Puede ser: 'error', 'fail' y 'success'.
    - **motivo** : Explica el motivo del estado de response.
    - **stdout** : Muestra la salida que se mostraría en pantalla (edl juego) al procesarse el evento.

La clase ofrece las distintas funcionalidades:    
- **Métodos set**:   
    Métodos que permiten establecer los valores en cada propiedad retornando el objeto.   
    De esta forma se puede encadenar los valores a medida de lo necesario.
- **agregar_atributos()**: Permite agregar cualquier atributo al Reponse.
- **to_dict()**: Convierte el Response en un diccionario.

- **ResponseGuild**:
    - **nombre_guild** : Nombre del clan. Es un string.
    - **master_guild** : Personaje master. Objeto Personaje o un dict.
    - **miembros** : Lista de miembros del clan. Posiblemente se repita el objeto (o dict) del master.

Los atributos de los siguiente Response son los mismos que los del objeto representado:    
    - **ResponseCuenta**   
    - **ResponsePersonaje**


## **Generación de Eventos: GameEvents.py**
La clase GameEvents es responsable de generar los eventos del juego.  
Simula diferentes acciones y ocurrencias dentro del juego, como subir de nivel, realizar tradeos, cambiar de mapa, etc.
Se utiliza un patrón singleton para tener un único punto de acceso global.

Los eventos junto a su requerimiento más mínimos son los siguientes :
``` 
    Evento :  1 -> subir_nivel => [Se necesita un Personaje]
    Evento :  2 -> hacer_reset => [Se necesita un Personaje] 
    Evento :  3 -> pedir_trade => [Se necesitan dos Personajes en mismo mapa]
    Evento :  4 -> pedir_party => [Se necesitan dos Personajes en mismo mapa]
    Evento :  5 -> cambiar_mapa => [Se neceita un Personaje]
    Evento :  6 -> escribir_chat => [Se necesita un Personaje]
    Evento :  7 -> escribir_post => [Se necesita un Personaje]
    Evento :  8 -> escribir_por_privado => [Se necesitan dos Personajes]
    Evento :  9 -> asesinar_a_jugador => [Se necesitan dos Personajes en mismo mapa]
    Evento : 10 -> ingresar_evento_servidor => [Se necesita un Personaje]
    Evento : 11 -> iniciar_quest_evolucion => [Se necesita un Personaje]
    Evento : 12 -> crear_arma_chaos => [Se necesita un Personaje]
    Evento : 13 -> perder_arma_chaos => [Se necesita un Personaje]
    Evento : 14 -> utilizar_baul => [Se necesita un Personaje]
    Evento : 15 -> obtener_zen => [Se necesita un Personaje]
    Evento : 16 -> atacar_otro_pj => [Se necesitan dos Personajes en mismo mapa]
    Evento : 17 -> desconexion_involuntaria => [Se necesita un Personaje]
    Evento : 18 -> cambiar_jugador => [Se necesita un Personaje]
    Evento : 19 -> borrar_personaje => [Se necesita un Personaje]
    Evento : 20 -> crear_cuenta => [No se necesitan Personajes]
    Evento : 21 -> enviar_duelo => [Se necesitan dos Personajes en mismo mapa]
    Evento : 22 -> anunciar_dorados => [No se necesitan Personajes]
    Evento : 23 -> anunciar_fin_dorados => [No se necesitan Personajes]
    Evento : 24 -> denunciar_jugador => [Se necesitan dos Personajes] 
    Evento : 25 -> subir_nivel_objeto => [Se necesita un Personaje]
    Evento : 26 -> sin_exito_subir_nivel_objeto => [Se necesita un Personaje]
    Evento : 27 -> comprar_npc => [Se necesita un Personaje]
    Evento : 28 -> iniciar_evento_admin => [No se necesitan Personajes]
    Evento : 29 -> crear_guild => [Se necesita un Personaje]
    Evento : 30 -> unirse_guild => [Se necesita un Personaje]
    Evento : 31 -> inicio_sesion_cuenta => [No se necesitan Personajes]
    Evento : 32 -> inicio_sesion_personaje => [No se necesitan Personajes]
    Evento : 33 -> crear_personaje => [No se necesitan Personajes]
``` 

Los posibles estado de los eventos son: **success**, **fail** y **error** los mismos indican: éxito, falló el evento (en sentido a las necesidades del evento, no a un fallo general, por ejemplo, el usuario intentó realizar un reset pero no tenía el nivel necesario), error del sistema.     

> [!TIP]   
> El uso de GameEvents también permite detectar fallos además de los test.

El flujo es el siguiente:
``` 
    ┌───────────────────────┐
    │   Generación Evento   │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │  Random(1-33) → Tipo  │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐                
    │     Inicia Evento     │
    └───────────┬───────────┘                
                │                             
                ▼                                                 
    ┌──────────────────────────┐                
    │ Definir objs requeridos  │                                 
    │Cuenta | Personaje | guild│ 
    └───┬───────┬───────┬──────┘               
        │       │       │                    
        ▼       ▼       ▼              
    ┌────────────────────────┐              
    │   Driver: Obtiene      │             ┌────────────────────────┐  
    │  el/los objeto/s según │  ──────────➤│ No hay Objs disponibles│   
    │  requisitos del evento │             │ o falló la recuperación│  
    └───────────┬────────────┘             └───────────┬────────────┘  
                │                                      │
                ▼                                      │
    ┌───────────────────────┐       Falla              │
    │   Lógica del Evento   │ ─────────────────────────│
    └───────────┬───────────┘                          │
                │                                      │
                ▼                                      │
    ┌─────────────────────────┐                        │
    │ ¿Requiere Interacción   │                        │
    │   entre los objetos?    │                        │
    └───────────┬─────────────┘                        │
       ┌────────┴────────┐                             │
       ▼                 ▼                             │
    ┌───────┐      ┌──────────────┐                    │
    │  Sin  │      │  Lógica de   │       Falla        │ 
    │Interac│      │ Interacción  │────────────────────│
    └───┬───┘      └──────┬───────┘                    │   
        │                 │                            │
        └──────┬──────────┘                            │
               │                                       │
               ▼                                       │
    ┌───────────────────────┐                          │
    │ Generación Response:  │                          │
    │  - status             │◄─────────────────────────┘
    │  - motivo             │
    │  - stdout             │
    │  - ResponseType_1     │
    │  - ResponseType_N     │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │   Envío de Response   │
    └───────────────────────┘
``` 

<!-- <p align="center"> <img src="./images/flujo_gamevents.png"  width="auto" height="auto"> -->
<!-- <p align="center"> <img src="https://i.ibb.co/FkGDnD2F/flujo-gamevents.png"  width="auto" height="auto"> -->
<!-- [Link Imagen](https://i.ibb.co/FkGDnD2F/flujo-gamevents.png) -->

Por lógica cuando se pide dos Personajes los dos deben estar en el mismo mapa a excepción de aquellos que no es necesario (por ejemplo, mandar un mensaje privado).   

### **Eventos y Sus Necesidades**

#### **Evento 1: Subir Nivel**
**Necesidades**:
- Personaje Online.
- Nivel menor al máximo (400).

**Posibilidades**:
- Éxito: Personaje sube un nivel.
- Falla: Personaje ya tiene nivel máximo.

#### **Evento 2: Hacer Reset**
**Necesidades**:
- Personaje Online.
- Nivel máximo (400).

**Posibilidades**:
- Éxito: Personaje incrementa su reset.
- Falla: Personaje no tiene nivel suficiente.

#### **Evento 3: Pedir Trade**
**Necesidades**:
- 2 personajes Online en el mismo mapa.

**Posibilidades**:
- Rechazo: Tiempo agotado o jugador no acepta
- Aceptación con diferentes resultados:
  - Sin intercambios.
  - Intercambio de ZEN.
  - Intercambio de ITEMS.
  - Regalos unidireccionales.

#### **Evento 4: Pedir Party**
**Necesidades**:
- 2 personajes Online en el mismo mapa.

**Posibilidades**:
- Rechazo: Tiempo agotado o jugador no acepta.
- Aceptación: Party formada exitosamente.

#### **Evento 5: Cambiar Mapa**
**Necesidades**:
- Personaje Online.
- Nivel suficiente para el mapa destino.

**Posibilidades**:
- Éxito: Personaje se mueve al nuevo mapa.
- Falla: Nivel insuficiente o error del sistema.

#### **Evento 6: Escribir Chat**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Éxito: Mensaje enviado al chat del mapa.

#### **Evento 7: Escribir Post**
**Necesidades**:
- Personaje Online.
- Nivel mayór o igual a 50.

**Posibilidades**:
- Éxito: Mensaje enviado al chat global.
- Falla: Nivel insuficiente.

#### **Evento 8: Escribir por Privado**
**Necesidades**:
- 2 personajes Online.
- Nivel mayór o igual a 6 para el remitente.

**Posibilidades**:
- Éxito: Mensaje privado enviado.
- Falla: Nivel insuficiente.

#### **Evento 9: Asesinar a Jugador**
**Necesidades**:
- 2 personajes Online en el mismo mapa.
- Diferencia significativa de reset entre ellos.

**Posibilidades**:
- Éxito: Asesinato exitoso con aumento de PK.

#### **Evento 10: Ingresar Evento Del Servidor**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Ingreso a eventos como Blood Castle, Chaos Castle, Devil Square, etc.

#### **Evento 11: Iniciar Quest Evolución**
**Necesidades**:
- Personaje de raza DK, DW o FE.
- Reset mayór a 50.

**Posibilidades**:
- Éxito: Inicio de quest de evolución.
- Falla: Reset insuficiente.

#### **Evento 12: Crear Arma Chaos**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Éxito: Creación exitosa de arma chaos.

#### **Evento 13: Perder Arma Chaos**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Falla: Creación de arma chaos fallida.

#### **Evento 14: Utilizar Baúl**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Almacenar/recuperar ITEMS o ZEN.
- Baúl vacío.

#### **Evento 15: Obtener Zen**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Obtención de ZEN por trade, NPC, suelo o asesinato.

#### **Evento 16: Atacar Otro PJ**
**Necesidades**:
- 2 personajes Online en el mismo mapa.

**Posibilidades**:
- Ataque exitoso con daño calculado.
- Posible asesinato si diferencia de reset mayór o igual a 140.

#### **Evento 17: Desconexión Involuntaria**
**Necesidades**:
- Personaje o cuenta Online.

**Posibilidades**:
- Desconexión por timeout, lag, cierre de juego o seguridad.

#### **Evento 18: Cambiar Jugador**
**Necesidades**:
- Cuenta Online con múltiples personajes.
- Por lo menos debe tener dos personajes.
	- Uno en estado Online.
	- Uno sin estado BAN.

**Posibilidades**:
- Éxito: Cambio entre personajes de la misma cuenta.
- Falla: Cuenta con solo 1 personaje o personajes baneados.

#### **Evento 19: Borrar Personaje**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Éxito: Personaje eliminado.
- Falla: Error del sistema.

#### **Evento 20: Crear Cuenta**
**Necesidades**:
- Ninguna específica

**Posibilidades**:
- Éxito: Cuenta creada.
- Falla: Error del sistema.

#### **Evento 21: Enviar Duelo**
**Necesidades**:
- 2 personajes Online en el mismo mapa.

**Posibilidades**:
- Aceptación: Duelo iniciado.
- Rechazo: Tiempo agotado o jugador no acepta.

#### **Eventos 22-23: Anunciar [Inicio/Fin]  invasión de Dorados**
**Necesidades**:
- Ninguna específica.

**Posibilidades**:
- Anuncio de inicio/fin de invasión de monstruos dorados

#### **Evento 24: Denunciar Jugador**
**Necesidades**:
- 2 personajes Online en el mismo mapa.

**Posibilidades**:
- Éxito: Denuncia enviada por discriminación, bugs, trampas, acoso, etc.

#### **Evento 25: Subir Nivel Objeto**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Éxito: Item sube de nivel (máximo +13).

#### **Evento 26: Sin Éxito Subir Nivel Objeto**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Falla: Fallo en subida de nivel de ítem.

#### **Evento 27: Comprar NPC**
**Necesidades**:
- Personaje Online.

**Posibilidades**:
- Éxito: Compra de pociones, items, eventos, etc.
- Falla: Compra cancelada.

#### **Evento 28: Iniciar Evento Admin**
**Necesidades**:
- Ninguna específica.

**Posibilidades**:
- Inicio de eventos especiales como Kundums, duelos, preguntas y respuestas, etc.

#### **Evento 29: Crear Guild**
**Necesidades**:
- Personaje Online sin guild.
- Reset mayór a 50.

**Posibilidades**:
- Éxito: Guild creada.
- Falla: Reset insuficiente.

#### **Evento 30: Unirse Guild**
**Necesidades**:
- Personaje Online sin guild.
- Existencia de al menos una guild.

**Posibilidades**:
- Aceptación: Se une a guild existente.
- Rechazo: Por falta de resets o criterio del master.

#### **Evento 31: Inicio Sesión Cuenta**
**Necesidades**:
- Cuenta offline no bloqueada.

**Posibilidades**:
- Éxito: Cuenta inicia sesión.
- Falla: Cuenta baneada o error del sistema.

#### **Evento 32: Inicio Sesión Personaje**
**Necesidades**:
- Cuenta Online sin jugar.
- Personajes sin ban disponibles.

**Posibilidades**:
- Éxito: Personaje inicia sesión.
- Falla: Sin personajes disponibles.

#### **Evento 33: Crear Personaje**
**Necesidades**:
- Cuenta Online con slot disponible.

**Posibilidades**:
- Éxito: Personaje creado (DK, DW, FE, y si la cuenta tiene algún personaje nivel mayór o igual a 255 puede también crear: DL y MG).
- Falla: Sin slots disponibles o error del sistema

### **Crear nuevos eventos**
Si desea agregar más eventos el flujo es el siguiente:  
1. Definir el Evento. 
    - ¿Se debe obtener una Cuenta?
    - ¿Es necesaria la interacción de uno o más Personajes, cuentas o guild? 
2. Definir el Método para el evento.
``` python
   def nombre_nuevo_evento():
``` 
3. Crear un Response con el nombre del evento (definiendo tipo_evento).
``` python
    response = Response(tipo_evento='nombre_nuevo_evento')
``` 
4. Métodos encargados de obtener los modelos necesarios para genera el evento:     
    - **Cuenta**
        - **Driver.get_cuenta_online_aleatoria(con_personaje, usando_personaje)**:  
            - Obtiene una Cuenta Online  
            - Los argumentos: con_personaje trae los objetos directamente en sus slot y usando_personaje define que esta jugando con uno.
        - **Driver.get_list_cuentas_online(limit, con_personaje)**: 
            - Obtiene una lista de cuentas según la cantidad establecida.
        - **Driver.get_cuenta_con_slot_disponibles(online, aleatorio, con_personaje)**:
            - Obtiene una Cuenta con slot disponibles para agregar Personajes. Si pasa el parámetro aleatorio=True entonces es una Cuanta aleatoria.
        - **Driver.get_cuenta_por_id(self, id_cuenta, con_personaje)**:
            - Obtiene una Cuenta basada en un ID de cuenta.

    - **Personaje**
        - Un Personaje aleatorio: **Driver.get_personaje_online_aleatorio(id_cuenta)**: si pasa un id_cuenta obtiene un personaje aleatorio de la Cuenta.
        - Dos o más Personajes aleatorio:
            - En un mismo mapa: **Driver.get_list_personajes_mismo_mapa(mapa, limit)**: Obtiene una lista de Personajes en un mismo mapa. Puede definir el mapa o que sea aleatorio.
        - De una clase especifica: 
            - **Driver.get_personaje_aleatorio_segun_raza(raza, online)**: Obtiene un Personaje de una clase especifica.
            - **Driver.get_list_personaje_segun_raza(raza, aleatorio, online, limit)**: Obtiene una lista de Personaje basado en una clase.
    - **Guild**
        - **Driver.get_guild_de_personaje(personaje, recibir)**: El parámetro recibir puede ser 'id' o 'nombre'. Por defecto es 'id'.
        - **Driver.get_id_guild_aleatoria()**: Obtiene una ID de guild aleatoria.
        - **Driver.verificar_existencia_guild_por_id(id_guild)**: Verifica la existencia de una guild basada en una ID.
        - **Driver.get_personaje_sin_guild(online, aleatorio)**: Obtiene un Personaje sin guild.
        - **Driver.get_list_personajes_miembros_guild(id_guild)**: Obtiene una lista con Personajes asociados a una guild.
        - **Driver.get_id_master_guild(id_guild)**: Obtiene el ID del master de una guild.


> [!NOTE]  
> Recuerde que puede/debe pasar el parametro verificar_objetos=False en la llamada de cada método si se garantizó que el objeto o id ya fue validado.  
> Esto evitará gasto computacional innecesario y redundancia en los Logs.

5. Generar Response resultante para cada caso:
    - **Exitos**: Debe establecer el estado "success", un stoudt (que simula lo que saldria en la pantalla del juego) y agregar los atributos involucrados.
    ``` python
            response = response.set_estado('success').set_stdout(f'Ingresaste con {pj_a_cambiar.get_nombre()}')\
                              .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict(),
                                                 personaje_anterior=ResponsePersonaje().basado_en(pj_usando_ahora).to_dict(),
                                                 personaje_a_cambiar=ResponsePersonaje().basado_en(pj_a_cambiar).to_dict())
    ``` 
    - **Sin éxito**: Debe establecer el estado "fail" y un motivo. Puede agregar los atributos necesarios que den contexto.
    ``` python
            response = response.set_estado('fail')\
                            .set_motivo('No hay Cuentas Online')
    ``` 
    - **Error Critico**: Debe establecer el estado "error" y un motivo. Puede agregar los atributos necesarios que den contexto.
    ``` python
            response = response.set_estado('error')\
                            .set_motivo('Error Critico generado por X') \
                            .agregar_atributos(cuenta=ResponseCuenta().basado_en(cuenta).to_dict())
    ``` 

6. Retornar el Response
    ``` python
        return response.to_dict() # De esta forma el productor de Kafka puede gestionarlo
    ``` 
7. Actualizar el valor máximo del atributo de instancia VAL_MAX a uno.
    ``` python
    def __init__(self, conexion):
        ... # Otros atributos
        self.VAL_MAX = 34 # Valor original: 33
    ``` 


## **Ejecución Del Simulador: Game.py**

La clase Game actúa como el orquestador principal de la aplicación.   
Coordina la interacción entre los diferentes componentes como ServerManager, Driver, Kafka (Productor) y GameEvents.   
Una vez generado un evento es enviado a Apache Kafka.     
Si observa los logs del contenedor o si ingresa al contenedor y ejecuta Game.py observara lo siguiente:

Si realizó la ejecución desde el contenedor y desea salir toque las teclas: CTRL+C y aparecerá el mensaje:   
"INFO ::: Gracias por probar el proyecto! Autor: Matías Alvarez. Github: matiasalvarezg".

<!-- <p align="center"> <img src="./images/ejemplo_game_keyboardinterrupt.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/YTjB8vVZ/ejemplo-game-keyboardinterrupt.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/YTjB8vVZ/ejemplo-game-keyboardinterrupt.png)

Al finalizar se cerrará la conexión con la base de datos y se dará un tiempo para permitir que la cola de Logger termine de almacenar los últimos logs.

También permite crear Cuentas y Personajes si la base de datos tiene una cantidad que no es suficiente para que el proyecto se ejecute de manera exitosa.   
En el caso que la base de datos fuera borrada la misma se crea y luego se crean las entidades necesarias.    
El script utilizado es "creador_cuentas.py" que permite crear una cantidad especifica de Cuentas con 0 a 5 Personajes todos de forma aleatoria.    
El mismo es ejecutado gracias al módulo subprocess

<!-- <p align="center"> <img src="./images/ejemplo_game_falta_de_base_de_datos_y_cuentas.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/BVSs84nm/ejemplo-game-falta-de-base-de-datos-y-cuentas.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/BVSs84nm/ejemplo-game-falta-de-base-de-datos-y-cuentas.png)

> [!IMPORTANT]  
> El "creador_cuentas.py" puede ser ejecutado usando el argumento --create N (donde N es un valor mayor a 0).  
> Por ejemplo, desde el contenedor puede ejecutar:  
> python /mu_online/creador_cuenta.py --create 1000   
> Si no pasa ningún argumento entonces por defecto creará 500 Cuentas con 0 a 5 Personajes donde los estados de todos los objetos pueden ser "Offline" o "Ban".  
> Por ejemplo:    
> <!-- > <p align="center"> <img src="./images/ejemplo_creador_cuentas_create_3.png"  width="auto" height="auto">      -->
> <p align="center"> <img src="https://i.ibb.co/cht3Bxxj/ejemplo-creador-cuentas-create-3.png"  width="auto" height="auto">     
>
> [Link Imagen](https://i.ibb.co/cht3Bxxj/ejemplo-creador-cuentas-create-3.png)     
> 
> Podemos verificar ahora si se almacenaron correctamente los scripts a través del gestor de la capa operativa realizada en Python.    
> Si tiene una herramienta gráfica para trabajar con SQLite puede utilizarla, como por ejemplo: SQLiteStudio.   
> Por ejemplo, veamos la información de la primera cuenta:
> <!-- > <p align="center"> <img src="./images/ejemplo_creador_cuentas_create_3_verificando_cuenta_1.png"  width="auto" height="auto">      -->
> <p align="center"> <img src="https://i.ibb.co/VcrQDsJM/ejemplo-creador-cuentas-create-3-verificando-cuenta-1.png"  width="auto" height="auto">     
>
> [Link Imagen](https://i.ibb.co/VcrQDsJM/ejemplo-creador-cuentas-create-3-verificando-cuenta-1.png)     
> Y ahora veamos la información de la tercera cuenta creada:    
> <!-- > <p align="center"> <img src="./images/ejemplo_creador_cuentas_create_3_verificando_cuenta_3.png"  width="auto" height="auto">      -->
> <p align="center"> <img src="https://i.ibb.co/vCPBNDyR/ejemplo-creador-cuentas-create-3-verificando-cuenta-3.png"  width="auto" height="auto">     
>
> [Link Imagen](https://i.ibb.co/vCPBNDyR/ejemplo-creador-cuentas-create-3-verificando-cuenta-3.png)     
> También podemos ver la información de un Personaje:   
> <!-- > <p align="center"> <img src="./images/ejemplo_creador_cuentas_create_3_verificando_cuenta_3_personaje_asociado.png"  width="auto" height="auto">      -->
> <p align="center"> <img src="https://i.ibb.co/WNWMN8d1/ejemplo-creador-cuentas-create-3-verificando-cuenta-3-personaje-asociado.png"  width="auto" height="auto">     
>
> [Link Imagen](https://i.ibb.co/WNWMN8d1/ejemplo-creador-cuentas-create-3-verificando-cuenta-3-personaje-asociado.png)     
> O de todos los Personajes asociados a la tercera Cuenta:   
> <!-- > <p align="center"> <img src="./images/ejemplo_creador_cuentas_create_3_verificando_cuenta_3_todos_los_personajes_asociados.png"  width="auto"  -->
> <p align="center"> <img src="https://i.ibb.co/B2NXfQq3/ejemplo-creador-cuentas-create-3-verificando-cuenta-3-todos-los-personajes-asociados.png"  width="auto" height="auto">       
>
> [Link Imagen](https://i.ibb.co/B2NXfQq3/ejemplo-creador-cuentas-create-3-verificando-cuenta-3-todos-los-personajes-asociados.png)    

Inicialmente el diseño fue pensado para iniciar una cierta cantidad de Cuentas y Personajes de forma definida y cuando se cerrara el mismo todos fueran desconectados (solo las Cuentas, ya que recordemos que si una Cuenta se desconecta se desconecta el Personaje que este en uso).  
Para evitar que al momento de probar el proyecto el mismo este iniciandose y cerrando una cantidad de objetos decidí que lo mejor sería mantener los estados de sesión ahorrando así tiempo de espera al usuario.   
Si desea cambiar este comportamiento descomente las línea que especifican esta acción, la encontrará comentada con lo mencionado aquí.

Por último el script captura, gestiona y registra los errores que ocurran durante la ejecución estos pueden ser:
- **KeyboardInterrupt**: Manejo de Ctrl+C. Termina la ejecución y espera a que terminen los logs.
- **TableNotCreatedError**: No se crearon las tablas (posiblemente porque el usuario elimino la base de datos). Se inicia el proceso de creación.
- **CalledProcessError**: Error en subprocess al intentar utilizar creador_cuentas.py. No se crean cuentas y sigue el proceso con las cuentas existentes.
- **ConnectionError**: Fallo la conexión a la base de datos. Error poco probable dado que se utiliza SQLite. Se cierra el script y se almacena la información en los logs.

Además para evitar quedarse sin Personajes Onlines a medida que suceden los eventos al llegar a una cantidad baja se inicia una cantidad establecida de Personajes.

<!-- <p align="center"> <img src="./images/ejemplo_game_iniciando_personajes_por_cantidad_minima.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/LzngZ6hB/ejemplo-game-iniciando-personajes-por-cantidad-minima.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/LzngZ6hB/ejemplo-game-iniciando-personajes-por-cantidad-minima.png)

El flujo de Game es el siguiente:   

``` 
    ┌───────────────────────┐
    │      Inicio Main      │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │  Configurar Logger y  │
    │  conexiones (Server,  │
    │  Kafka, Driver)       │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Verifica conexión a   │
    │ base de datos         │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Crear cuentas/perso-  │
    │ najes si es necesario │
    │ (subprocess Python)   │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Iniciar sesión para   │
    │ 200-500 personajes    │
    │ (y 200-500 cuentas)   │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │  Bucle principal de   │
    │  generación de eventos│
    └───────────┬───────────┘
                │
    ┌───────────┴───────────┐
    │ 1. Tirar dado (1-33)  │
    │ 2. Generar evento     │
    │ 3. Procesar respuesta │
    │ 4. Enviar a Kafka     │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Manejo de excepciones │
    │ 1. KeyboardInterrupt  │
    │ 2. Errores generales  │
    └───────────┬───────────┘
                │
                ▼
    ┌───────────────────────┐
    │  Cierre de conexiones │
    │  y finalización       │
    └───────────────────────┘
``` 

### **Tests Unitarios y De Integración**
Todos los módulos, modelos y clases son corroboradas con test unitarios y de integración usando unittest.   
Puede ver los mismos en todas las carpetas llamadas "test".   
De forma comentada se tien el decorador "@unittest.SkipTest", si desea evitar algún test en especifico puede descomentarlo.  

Cada test viene con su correspondiente docstring que explica las acciones, eventos y excepciones esperadas.
Los docstring de los test permite extender la explicación de los docstring de los métodos de las clases testeadas, así que si tiene duda de algún funcionamiento puede leer el docstring de su correspondiente test como también seguir el flujo de ejecución del mismo (que también estará comentado).   
De esta forma tendrá una visión completa del funcionamiento de todo el sistema.

> [!NOTE]  
> Los test de la clase Driver tienen dos peculiaridades:  
> 1) Los test están ordenados con un decorador que determina su orden de ejecución.   
>   De esta forma se puede asegurar que las tablas estén creadas y a medida que se ejecutan los test haya mas cantidad de Cuentas y Personajes para testear los métodos.  
> 2) De forma predeterminada (y recomendada) se utiliza una instancia ServerManager asociada a la clase Driver.   
>   Si desea puede testear sin ella, el test está creado para gestionar los casos con o sin la instancia ServerManager.

Ejemplo de ejecución de los test: 
- test_Cuenta.py
<!-- <p align="center"> <img src="./images/ejemplo_test_cuenta.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/Rk8X4r46/ejemplo-test-cuenta.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/Rk8X4r46/ejemplo-test-cuenta.png)


- test_Personaje.py
<!-- <p align="center"> <img src="./images/ejemplo_test_personaje.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/Cf9q7Kf/ejemplo-test-personaje.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/Cf9q7Kf/ejemplo-test-personaje.png)


- test_Driver.py: Dado que son 30 test y hay separadores se provee la parte inicial y final del test.
<!-- <p align="center"> <img src="./images/ejemplo_test_driver_1.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/WvKzLbsK/ejemplo-test-driver-1.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/WvKzLbsK/ejemplo-test-driver-1.png)
<!-- <p align="center"> <img src="./images/ejemplo_test_driver_2.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/FLtdd5P6/ejemplo-test-driver-2.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/FLtdd5P6/ejemplo-test-driver-2.png)

## **Variables De Entorno Para El Contenedor**
Al momento de construirse los servicios, si observa el docker-compose.yml encontrará hay variables de entornos establecidas con ciertos valores.   
Estas variables definen el comportamiento del contenedor al momento de ejecutarse.

``` docker
mu_online_proyecto_proc_tiempo_real_matias_alvarez:
# ...
environment:
    MU_ONLINE_LOGS_LEVEL: 3 # Determina el nivel de detalle de los logs. 
    #                         Los valores son: 1 (todo), 
    #                                          2 (intermedio, métodos importantes de un bloque), 
    #                                          3 (solo stdout final de los métodos),
    #                                          4 (nada).
    #                         El valor aplicado es general para todos los logs (consumidores, eventos y del sistema).
    SERVER_MANAGER_CACHE_MAX_OBJECTS: 100000 # Determina cuantos objetos se almacean en caché
    KAFKA_BOOTSTRAP_SERVER: kafka-1:19092,kafka-2:19092,kafka-3:19092 # Broker de Kafka a conectarse.
    KAFKA_TOPIC: game_events # Nombre del topic a utilizar.
    KAFKA_GROUP_ID: mu_online_game_events_group # Grupo de Kafka para la distribución de particiones.
    KAFKA_AUTO_OFFSET_RESET: latest # Donde empezar a leer, se recomienda dejarlo en latest.
volumes:
  # ...
``` 
Se recomienda que no modifique los valores propuestos para MU_ONLINE_LOGS_LEVEL y SERVER_MANAGER_CACHE_MAX_OBJECTS.  
En el caso de las configuraciones de KAFKA solo si realiza cambios, por ejemplo, si agrega o quita nodos debe modificar "KAFKA_BOOTSTRAP_SERVER" para agregar el nuevo nodo.   

En el caso de MU_ONLINE_LOGS_LEVEL si lo establece en 1 y deja el proyecto correr durante horas los archivos .logs consumiran una gran cantidad de espacio.

## **Apache Kafka**
Apache Kafka es una plataforma de streaming de datos distribuida y de código abierto, diseñada para manejar grandes volúmenes de datos en tiempo real de manera escalable, tolerante a fallos y de alto rendimiento.   
Fue desarrollado originalmente por LinkedIn y luego donado a la Apache Software Foundation.   
Utiliza una arquitectura distribuida de clúster de servidores (brokers) que permiten escalabilidad horizontal.   
De esta forma logra los objetivos de alta escalabilidad, tolerancia a fallos, persistencia y alto rendimiento.

Los componentes claves de la plataforma son:
- **Topic** (Tema): Categoría o flujo de datos, en el proyecto se utiliza "Game_Events".
- **Producer** (Productor): Aplicación que envía mensajes a un topic. En el proyecto es realizado en Game.py
- **Consumer** (Consumidor): Aplicación que lee mensajes de un topic. En el proyecto es realizado por consumer.py y por script de Spark.
- **Broker**: Servidor de Kafka que almacena y gestiona los datos. En el proyecto se utiliza un broker de 3 nodos.
- **Partition** (Partición): División de un topic para paralelizar el procesamiento.

Contiene varios modos de operación:
- **Consumer Groups**:    
    Múltiples consumidores se organizan en un grupo para leer mensajes de un topic de manera distribuida.    
    Cada partición del topic es asignada a un único consumidor dentro del grupo (por ende no permite broadcast, el mensaje es consumido por uno solo del grupo).    
    Es útil cuando se necesita procesamiento paralelo y escalable.
- **Pub/Sub**:    
    En este modo, los mensajes se envían a múltiples grupos de consumidores independientes.    
    Cada grupo recibe todos los mensajes del topic (broadcast).     
    Su caso de uso es cuando varios sistemas deben reaccionar a los mismos eventos (por ejemplo, analisis y almacenamiento).    
    Es el modo utilizado en el proyecto.
- **Exactly-Once** :    
    No es un "modo de operación" en sí, pero Kafka permite configurar semánticas de entrega para garantizar cómo se procesan los mensajes:
    Su caso de uso es cuando la precisión es crítica.
    1. **At-Least-Once**:    
        El mensaje se entrega al menos una vez (puede haber duplicados).    
        Es Simple y genera alta disponibilidad pero hay riesgo de procesamiento duplicado.
    2. **At-Most-Once**:    
        El mensaje se entrega como máximo una vez (puede perderse).    
        Genera bajo overhead de recursos pero existe la posibilidad de pérdida de datos.
    3. **Exactly-Once**:    
        El mensaje se procesa exactamente una vez (sin duplicados ni pérdidas).    
        Es ideal para transacciones críticas pero genera mayor complejidad y latencia.  

Hasta hace poco contaba con dos arquitecturas diferentes para la gestión de metadatos y el control del clúster. 
- **Legacy** (Utiliza Apache Zookeeper):  
    Apache Zookeeper se encarga de coordinar y gestionar los brokers. En el año 2017 se propone su eliminación y en 2023 queda despreciado.  
    El mismo se encarga de:
    - Elección del controller (nodo líder).
    - Metadatos de brokers, topics y particiones.
    - Coordinación de consumidores (offsets, grupos).
``` 
    ┌───────────────────────┐     ┌───────────────────────┐
    │                       │     │                       │
    │   Zookeeper Cluster   │────►│      Kafka Brokers    │
    │      (Metadata)       │◄───►│    (Almacenamiento)   │
    │                       │     │                       │
    └───────────────────────┘     └───────────┬───────────┘
                                              │
                                              │
                                              ▼
                                    ┌───────────────────────┐
                                    │                       │
                                    │       Clients         │
                                    │ (Producers/Consumers) │
                                    │                       │
                                    └───────────────────────┘
``` 

- **Aislado** (Utiliza un algoritmo de consenso propio llamado KRAFT):  
    Se elimina la dependencia de ZooKeeper haciendo que ahora todo se maneja dentro del clúster de Kafka.
    De esta forma se logra una:
    - Simplificación arquitectónica: Un solo sistema para operar (solo brokers de Kafka).
    - Mayor resiliencia: Evita el single point of failure de ZooKeeper.
    - Mejor escalabilidad: Metadatos distribuidos en el propio clúster.
    - Más eficiente: Reduce latencia en operaciones de control.

    El algoritmo KRAFT (Kafka Raft Algorithm For Truth) es la implementación de Kafka del protocolo Raft (un algoritmo de consenso distribuido) para gestionar los metadatos del clúster sin depender de ZooKeeper. 

    - **Componentes**:
        - **Metadata Log** (Log de Metadatos):   
        Donde se almacenan todos los cambios en el estado del clúster (por ejemplo creación de topics, cambios en brokers).    
        Es un log distribuido y replicado (similar a las particiones de Kafka).

        - **Quorum Controller**:    
        Reemplaza al ZooKeeper Controller en el modo legacy. Es un broker elegido como líder (vía Raft) que toma decisiones.  
        El mismo gestiona:

            1. Elección de líderes de partición.
            2. Asignación de réplicas.
            3. Estados del clúster.

        - **Nodos del Quórum** (Brokers especiales): Un subconjunto de brokers (generalmente 3 o 5) que participan en el consenso Raft. Forman el "quórum de control" (encargados de validar operaciones).

    - **Flujo del algoritmo**: Se puede dividir en 3 fases:
        - 1. **Elección del Líder** (Leader Election)
                - Los nodos del quórum (brokers configurados como controllers) inician una votación Raft.
                - El nodo con el log de metadatos más actualizado se convierte en el Quorum Controller líder.
                - Los demás nodos son seguidores (followers) y replican los cambios del líder.  
        - 2. **Propagación de Metadatos**
                - **Cliente/envío de comando**: Un admin o broker envía una operación (ej: crear un topic).
                - **Validación por el líder**: El Quórum Controller líder escribe la operación en su log de metadatos.
                - **Replicación en el quórum**: El líder envía la entrada del log a los demás nodos del quórum.
                - **Confirmación (Commit)**: Cuando la mayoría del quórum (ej: 2 de 3 nodos) replica el cambio, se considera confirmado.
                - **Aplicación del cambio**: El líder actualiza su máquina de estados (state machine) y notifica a los brokers afectados.
        - 3. **Tolerancia a Fallos**
                - **Si el líder falla**: Los followers inician una nueva elección Raft en segundos. El nuevo líder debe tener el log más actualizado.
                - **Si un follower falla**: El clúster sigue operando mientras haya mayoría (ej: 2 de 3 nodos vivos).   

```
    ┌────────────────────────────────────────────────────────────┐
    │                                                            │                            
    │   ┌───────────────────────┐       ┌─────────────────────┐  │
    │   │  Node1:               │       │  Node2:             │  │
    │   │  Broker + Controller  │◄────► │  Broker + Controller│  │
    │   └───────────┬───────────┘       └───────────┬─────────┘  │
    │               │                               │            │
    │               │                               │            │
    │   ┌───────────▼───────┐       ┌───────────────┴─────┐      │
    │   │ Node3:            │       │  Comunicación       │      │
    │   │Broker + Controller│ ◄───► │  via Protocolo Raft │      │
    │   └───────────────────┘       └─────────────────────┘      │ 
    │                                                            │
    └────────────────────────────────────────────────────────────┘
``` 


> [!NOTE]  
> 1)    
> En el proyecto de Replicación de Base de Datos (MySQL, Bash, Python, Prometheus, Grafana, Cadvisor y Docker) se habla un poco sobre quorum y algoritmos de consenso.    
> En modo de resumen en el mismo se desarrollan las distintas topologías (maestro-esclavo, maestro-maestro, circular y grupo de replicación), niveles de sincronización (async, semi-sync y un intento de sync ya que MySQL no permite este nivel) utilizando como métodos de replicación el BinLog y GTID.    
> Todo se desarrolla de manera automática a través de Bash y Python.  
> El script bash permite escalar de forma automática la cantidad de nodos, definir las distintas topologías, niveles de sincronización y otras propiedades de utilidad para el proyecto.    
> También gestiona copias de seguridad para las modificaciones realizadas.    
> La capa de datos fue desarrollada en python y permite abstraer los nodos de MySQL y gestionarlos en un gestor centralizados de los mismos.    
> Todos los script python tienen su correspondiente test unitario y de integración.    
> Se provee de una capa de monitoreo basado en Prometheus, Grafana y Cadvisor. Todos los servicios fueron desplegados en Docker.     
> Si le interesa aprender sobre estrategia para la disponibilidad, redundancia  y tolerancia a fallo a través de la replicación se lo recomiendo ampliamente.  
> 2)     
> Kafka incluye herramientas para convertir un clúster con ZooKeeper a KRAFT (ej: kafka-metadata-shell). Requiere un downtime planificado.

Actualmente fue liberada la versión 4.0.0 de kafka que elimina por completo la dependencia con zookeeper e impone el protocolo KRAFT.    
Para el proyecto se utiliza la versión 3.7.2 con KRAFT.

### **Implementación del Cluster con KRAFT**
Para el proyecto se utilizará un broker de 3 nodos con el modo aislado (KRAFT) para alta disponibilidad y resiliencia.     
Como mencioné la versión a utilizar será la 3.7.2 oficial provista por Apache Kafka.    
Los mismos estan definidos en docker-compose.yml, por ejemplo la definición de uno de los nodos es la siguiente:    

``` docker
x-kafka-default-environment: &kafka-default-environment
  KAFKA_PROCESS_ROLES: broker,controller # Modo KRaft (sin ZooKeeper)
  # Protocolos de seguridad para cada listener
  KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT,PLAINTEXT_HOST:PLAINTEXT
  KAFKA_CONTROLLER_QUORUM_VOTERS: 1@kafka-1:9093,2@kafka-2:9093,3@kafka-3:9093 # Lista de controladores para elección de líder
  KAFKA_LISTENERS: PLAINTEXT://:19092,CONTROLLER://:9093,PLAINTEXT_HOST://:9092 # Endpoints para clientes, controladores y acceso externo
  KAFKA_INTER_BROKER_LISTENER_NAME: PLAINTEXT # Listener usado para comunicación entre brokers
  KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER # Listener exclusivo para tráfico de controlador
  CLUSTER_ID: 4L6g3nShT-eMCtK--X86sw # Identificador único del cluster KRaft
  KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 3 #  Réplicas para el topic __consumer_offsets
  KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS: 0 # Se elimina delay en rebalanceo de consumidores
  KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 2 # Mínimo replicas in-sync para transacciones
  KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 3 # Réplicas para logs de estado transaccional
  KAFKA_LOG_DIRS: /tmp/kraft-combined-logs # Directorio para almacenamiento de logs
  KAFKA_CREATE_TOPICS: game_events_1:3:3  # Topic para el proyecto, sigue el formato: nombre_topic:particiones:réplicas
  KAFKA_DEFAULT_REPLICATION_FACTOR: 3 # Factor de replicación por defecto para nuevos topics
  KAFKA_MIN_INSYNC_REPLICAS: 2 # Mínimo replicas in-sync para confirmar writes
  KAFKA_NUM_PARTITIONS: 3 # Número default de particiones para nuevos topics
  KAFKA_NUM_IO_THREADS: 8 # Hilos para operaciones de I/O en disco
  KAFKA_NUM_NETWORK_THREADS: 3 # Hilos para manejo de conexiones de red
  KAFKA_QUEUED_MAX_REQUESTS: 500 # Máximo requests en cola antes de throttling
  KAFKA_LOG_RETENTION_HOURS: 168 # Retención de logs: 7 días
  KAFKA_LOG_SEGMENT_BYTES: 1073741824 # Tamaño máximo segmento de log: 1GB
  KAFKA_LOG_RETENTION_CHECK_INTERVAL_MS: 300000 # Frecuencia de verificación de retención: 5 minutos
  KAFKA_LOG_CLEANUP_POLICY: delete # Política de limpieza: borrado por tiempo/tamaño
  KAFKA_AUTO_LEADER_REBALANCE_ENABLE: "true" # Rebalanceo automático de líderes entre brokers
  KAFKA_UNCLEAN_LEADER_ELECTION_ENABLE: "false" # Previene elección de líderes sin replicas completas
  KAFKA_CONTROLLED_SHUTDOWN_ENABLE: "true" # Shutdown graceful para migrar particiones
  KAFKA_CONTROLLED_SHUTDOWN_MAX_RETRIES: 3 # Intentos máximos para shutdown controlado

  kafka_1_proyecto_proc_tiempo_real_matias_alvarez:
    image: apache/kafka:3.7.2
    hostname: kafka-1
    container_name: kafka-proyecto-muonline-1
    ports:
      - 29092:9092
    volumes:
      - kafka1_data:/var/lib/kafka/data
    environment:
      KAFKA_NODE_ID: 1
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka-1:19092,PLAINTEXT_HOST://localhost:29092
      <<: *kafka-default-environment
    networks:
      - net_proyecto_matias_alvarez_proc_tiempo_real


  kafka_2_proyecto_proc_tiempo_real_matias_alvarez:
   # ...
``` 

La definición general es casi la misma para cada nodo a excepción de nombres de contenedores, puertos y algunos variables de entorno:
- KAFKA_NODE_ID: Identificador del nodo, en nuestro caso se utiliza un valor creciente para cada servicio empezando por 1.
- KAFKA_ADVERTISED_LISTENERS: Especifica la lista de direcciones (host/IP y puerto) que un broker de Kafka anunciará a los clientes para que puedan conectarse, para cada nodo debe definirse el propio.  

## **Visualización para SQLite3 y MongoDB**
Para poder interactuar con las dos bases de datos se proponen una solución para cada una.
- Script personalizado para SQLite3 desde terminal:  
    Puede interactuar con SQLite desde el contenedor o desde la terminal usando el script desarrollado: "interactuar_db.py".  
    El mismo permite realizar consulta como también ejecutar comandos (insert, update, delete, etc).
    Su modo de uso es sencillo:
    ``` bash
        $ python $DIR_PROYECTO/data/python/db/interactuar_db.py "\<QUERY>" "\<es_consulta>"
    ``` 
    El primer argumento pertenece a una QUERY y el segundo es un booleano que permite obtener un resultado cuando es Falso o caso contrario realizar un commit y no recibir ningún resultado 

    <!-- <p align="center"> <img src="./images/ejemplo_consulta_sqlite_a_traves_de_interactuar_db.png"  width="auto" height="auto"> -->
    <p align="center"> <img src="https://i.ibb.co/21sGFcv9/ejemplo-consulta-sqlite-a-traves-de-interactuar-db.png"  width="auto" height="auto">
    
    [Link Imagen](https://i.ibb.co/21sGFcv9/ejemplo-consulta-sqlite-a-traves-de-interactuar-db.png)
    

- Mongo Express:   
    Para consultar MongoDB se creó un contenedor con una imagen de Mongo Express.   
    La misma es una interfaz web de administración gratuita y de código abierto diseñada para gestionar MongoDB de manera visual y sencilla.  

    Para acceder a la misma debe ingresar a :
    ``` javascript
        http://localhost:9000/
    ``` 

    Apenas ingrese podrá observar la leyenda "Databases" donde podrá ingresar a la base de datos provista para el proyecto.   
    Luego de haber ingresado encontrará la leyenda "Collections" y un conjunto de colecciones.    
    Para consultar la colección de eventos generados debe ingresar a "Game_Events".

    <!-- <p align="center"> <img src="./images/ejemplo_web_ui_mongo_express.png"  width="auto" height="auto"> -->
        <p align="center"> <img src="https://i.ibb.co/0ybpYpN1/ejemplo-web-ui-mongo-express.png"  width="auto" height="auto">
    
    [Link Imagen](https://i.ibb.co/0ybpYpN1/ejemplo-web-ui-mongo-express.png)

## **Apache Spark**
Apache Spark comienza en el año 2009 en el AMPLab de la Universidad de California Berkeley, donde fue concebido como respuesta directa a las limitaciones de rendimiento de Hadoop MapReduce.    
Su innovación fundamental radicaba en la capacidad de realizar computaciones en memoria, lo que revolucionó la velocidad del procesamiento de datos a gran escala.   
En 2014 se convirtió en un proyecto de alto nivel de la Fundación Apache, consolidando su posición en el ecosistema de big data.
Puede trabajar con Apache Spark a través de Python, Java o Scala.  

> [!TIP]    
> Si le interesa aprender un poco de la historia del Big Data y de Hadoop se le dedican algunas lineas en mi proyecto:    
> "Arquitecturas y Modelos De Datos Para Data Warehouse".    
> La sección donde se habla esto se encuentra en "El Surgimiento del Big Data" una sub sección de "Historia del Almacenamiento de Datos y la Toma de Decisiones".   
> Puede dirigirse a la misma a través de la tabla de contenido del proyecto.   
> Si le interesa aprender sobre las distintas arquitecturas y formas de modelado para data warehouse puede leer y ejecutar el proyecto.   
> El mismo es teórico-práctico donde se explican y ejemplifican los distintos modelos de datos y las arquitecturas utilizadas para la implementación de almacenes de datos.   
> Desde el lado de las arquitecturas, se habla, diseña e implementa las arquitecturas Corporate Information Factory, Multidimensional y Data Vault (2.0).   
> Se provee la documentación de todo el proceso, incluido la de los esquemas de los almacenes de datos y data marts.    
> Se habla de almacenes de datos y sus distintos tipos como almacenes de datos corporativos, data marts y operacionales, como se desarrollan, sus distintos tipos, casos de usos, entre otros tantos datos de interés.      
> Para facilitar el proyecto se provee de un gestor del proyecto que se encarga de realizar todo el proceso de forma autónoma.   

En el núcleo de la arquitectura de Spark se encuentran dos componentes esenciales: SparkContext y SparkSession.   
El SparkContext representa el punto de entrada desde las primeras versiones, encargándose de establecer conexión con el cluster manager, coordinar ejecución de tareas y gestionar recursos computacionales.    
SparkSession emergió en Spark 2.0 como una unificación de todos los contextos anteriores, proporcionando un punto de entrada unificado para trabajar con SQL, DataFrames y Datasets (este unicamente a través de scala), simplificando considerablemente el desarrollo de aplicaciones.

La arquitectura física de Spark se organiza alrededor del concepto de nodos maestros y esclavos.   
El nodo maestro, conocido como Driver, ejecuta la función main del programa y alberga el SparkContext, siendo responsable de convertir las operaciones del usuario en un plan de ejecución distribuido.    
Los nodos esclavos, llamados Executors (o Workers), son procesos distribuidos en el cluster que ejecutan tareas asignadas por el driver y almacenan datos en memoria o disco.   
Cada executor contiene múltiples slots para tareas ejecutándose en paralelo, maximizando así la utilización de recursos.

Los modos de despliegue definen cómo se ejecutan las aplicaciones Spark.   
El modo local ejecuta todo en una sola JVM, usado generalmente para desarrollo y pruebas.   
El modo cluster permite que el driver se ejecute dentro del cluster, gestionado por el cluster manager, proporcionando mayor tolerancia a fallos.   
El modo cliente mantiene el driver fuera del cluster, útil para debugging pero menos robusto.   
Spark Standalone funciona como cluster manager incorporado, ofreciendo una implementación básica pero efectiva para clusters dedicados.

La gestión de recursos representa un aspecto muy importante y Spark ofrece múltiples opciones.   
Apache YARN, el resource manager de Hadoop, está ampliamente adoptado en entornos empresariales y permite compartir recursos entre múltiples frameworks.    
Apache Mesos ofrece un enfoque más generalizado para centros de datos distribuidos.    
Por ultimo se puede utilizar Kubernetes  permitiendo despliegue nativo en entornos cloud.    
Cada manager presenta ventajas específicas según el contexto de implementación y es importante saber cuando usar cada uno.

A lo largo del tiempo la API de Spark fue evolucionando.   
La arquitectura inicial se construyó alrededor de RDDs (Resilient Distributed Datasets), que proporcionaban abstracción tolerante a fallos para procesamiento distribuido, es la forma de más bajo nivel.   
Luego con la introducción de DataFrames y Spark SQL se agregaron optimizaciones automáticas a través de motores de optimización como Catalyst y el motor Tungsten, con objetivos en el rendimiento y la facilidad de uso. 
También se presentó Structured Streaming que unificó posteriormente las APIs para procesamiento por lotes y streaming.  

> [!NOTE]   
> Antes de Structured Streaming para el procesamiento de streaming actual se utilizaba una abstracción llamada DStream.   
> La finalidad era la misma: dividir los datos entrantes en microlotes que eran procesados a través de los RDDs y no se podía utilizar SQL, DataFrame o Datasets.   
> Desde Spark 2 esta solución fue despreciada y se debe utilizar Structured Streaming.

Estos motores de optimización están detrás del alto rendimiento de Spark.   
Catalyst opera como optimizador de consultas que transforma operaciones del usuario en planes de ejecución optimizados mediante múltiples fases: análisis, optimización lógica, planificación física y generación de código.    
Tungsten funciona como motor de ejecución que optimiza uso de memoria y CPU mediante técnicas como code generation, evitando overhead de interpretación mediante generación de bytecode específico y gestión eficiente de memoria fuera del heap.

La plataforma se organiza como stack unificado a través de múltiples componentes especializados que estan integrados.   
Spark Core constituye la base fundamental con funcionalidades esenciales de planificación y gestión de memoria.    
Spark SQL domina el procesamiento de datos estructurados mediante SQL y DataFrames.   
Para escenarios de tiempo real, Spark Streaming ofrece capacidades de micro-lotes, evolucionando hacia Structured Streaming con semántica exactly-once.   
MLlib proporciona algoritmos de aprendizaje automático escalables.    
GraphX se especializa en procesamiento de grafos.

En la versión 3.4 se agrega Spark Connect que representa una evolución arquitectónica significativa mediante arquitectura gRPC-based que separa al cliente del servidor.   
Esto permite a aplicaciones conectarse remotamente a clusters Spark sin necesidad de incluir todas las dependencias en el lado cliente, facilitando el desarrollo de aplicaciones web y móviles que utilizan Spark como backend computacional.   
La última versión actual (4.0.1) continúa mejorando esta conectividad con mejor manejo de sesiones, mayor estabilidad y actualizaciones de componentes de infraestructura.

El impacto de Apache Spark radica en su capacidad para hacer el procesamiento de datos a gran escala más rápido, accesible y unificado.   
Recordemos que la idea es procesar los datos a nivel memoria.    
Sirve como motor analítico para casos de uso en industrias como finanzas, salud, manufactura y retail, donde el procesamiento veloz de grandes volúmenes de información resulta crítico para la toma de decisiones.   

### **Implementación Del Cluster**
Para el proyecto se implementa un cluster en modo standalone con un nodo maestro y dos nodos workers.   
La versión utilizada es la 3.5.7.

> [!NOTE]    
> El proyecto inicialmente iba a ser resuelto en Spark 4.0.1 pero a medida que fui avanzando el proyecto me encontré que no podía utilizar esta versión.  
> Para utilizarla debía cambiar la implementación de kafka por una versión superior (3.9.0 o 4.0.0).      
> Esto se debe a que Spark 4 tiene problemas con las versiones anteriores de Kafka a la 3.9.0, es decir, son incompatibles.  
> Decidí continuar con la versión 3.7.2 de Kafka para evitar gastar tiempo resolviendo problemas de incompatibilidad de dependencias con los productores y consumidores ya desarrollados.    
> Los cambios de versiones traen mejoras pero también cambios que pueden afectar a mi código actual.   
> Tengo pensado sacar una versión 2 de este proyecto o por lo menos de diseño e implementación de arquitecturas de streaming, en la misma la idea inicial es realizarlo con Spark 4 y Kafka 4, junto a otros frameworks de procesamiento en tiempo real.    

Como imagen a utilizar en el docker-compose.yml utilizaré la versión oficial provista para Apache Spark 3.5.7 de Apache.

El desarrollo de los servicios maestros y workers en el docker-compose.yml son los siguientes:

- Nodo maestro:
    - Variables de entorno:
        - Se habilita el modo maestro.
        - Se define la IP del maestro
        - Se define la dirección IP que cada nodo individual usa para enlazar sus servicios y comunicación interna.
        - Se define la dirección IP/hostname que el proceso Driver anuncia para que los Executors (workers) se conecten de vuelta a él.
        - Se define el hostname públicamente accesible que un nodo anuncia para conexiones externas/cliente.
    - Puertos:
        - 8080:8080
        - 7077:7077
        - 4040:4040
    - Los volúmenes:
        - ./data/spark/jobs:/opt/spark/jobs
        - ./data/spark:/opt/spark/logs
        - ./data/spark/conf:/opt/spark/conf 
    - La red a utilizar y su IP.
    - El comando de ejecución al momento de iniciarse spark en modo master.

- Nodos esclavos:
    - Variables de entorno:
        - Se habilita el modo worker.
        - Se define la IP del maestro
        - Se define la cantidad de cores
        - Se define la cantidad de memoria ram
        - Se define el puerto a utilizar
        - Se define el puerto a utilizar para la WebUI
    - Puertos: (cada nodo maneja su propio puerto)
        - 8081:8081 # Nodo Worker 1
        - 8082:8082 # Nodo Worker 2
    - Los volúmenes:
        - ./data/spark/jobs:/opt/spark/jobs
        - ./data/spark/logs:/opt/spark/logs
    - La red a utilizar.
    - El comando de ejecución al momento de iniciarse spark en modo worker.

- Dockerfiles: Los tres servicios utilizan el mismo Dockerfile el cual realiza lo siguiente:
    - Define la imagen a utilizar: spark:3.5.7-scala2.12-java17-python3-ubuntu
    - Define variables de entornos necesarios.
    - Copia las dependencias necesarias para el proyecto en la carpeta /jars
    - Instala Delta-Spark necesario para llamarlo en el script python.
    - Crea Carpetas las carpetas para las tablas Delta y de checkpoint.
    - Da privilegios al usuario spark a las dependencias y carpetas creadas.

### **Problemas y Soluciones**
La implementación del cluster trajo algunos problemas que debieron ser resueltos antes de poder procesar los datos.

#### **Detección De Host Maestro Inválido**
Al momento de definir los servicios y iniciar el cluster pasa lo siguiente:
- El nodo maestro se iniciaba.
- Los nodos esclavos iniciaban y se cerraban luego de 3 segundos.

Para entender qué era lo que sucedía leí los logs de los 3 contenedores.   
El nodo maestro mencionaba que se había ejecutado correctamente spark y se podía comunicar internamente a través del puerto 7070, también se ejecutaba la WebUI a través del puerto 8080 de forma correcta.   
Los nodos esclavos mencionan que no encontraban la dirección del maestro lanzando la excepción "SparkUncaughtExceptionHandler", lo extraño es que mencionan que la URL del master era inválida.

<!-- <p align="center"> <img src="./images/error_spark_workers_url_master_invalida.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/vvPJxq6g/error-spark-workers-url-master-invalida.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/vvPJxq6g/error-spark-workers-url-master-invalida.png)

Una vez observado este comportamiento, lo primero que verifiqué es si los nodos workers y master estaban en la misma red.   
De forma afirmativa, los nodos estaban en la misma red, por lo que deberían poder entender el hostname del master.   
Para confirmar esto lo primero que hice fue ver si los workers eran capaces de devolver la ip del hostname del master (spark_master).  
Para verificar esto hice que cada worker ejecutará:
``` bash
$ getent hosts spark_master | awk '{ print $1 }'
``` 
Dando como resultado la IP del contenedor: 172.24.0.2
Esto confirma que los workers estan en la misma red que el master y debería ser capaz de resolver el host master.

Esto me llevo a verificar si las variables de entorno SPARK_MASTER_HOST y SPARK_DRIVER_HOST definidas en el maestro generaban problemas.  
Pero esten o no esten definidas en ese momento bajo el valor "spark_master" no cambiaba nada.   

Por lo que la opción más coherente es ¿qué pasa si utilizo la ip en vez del host al momento de conectarme al maestro?  
Para probar esta conjetura actualice las IP de los nodos maestros y esclavos para que utilizaran la IP 172.24.0.2 en vez del nombre del host y volví a iniciar los 3 servicios.   
En este caso, los nodos maestros y workers funcionaban bien.  
Los workers detectaban al maestro y se unían a él como workers.   

<!-- <p align="center"> <img src="./images/error_spark_workers_solucion_1_url_master_invalida.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/fzcmfV7y/error-spark-workers-solucion-1-url-master-invalida.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/fzcmfV7y/error-spark-workers-solucion-1-url-master-invalida.png)

> [!NOTE]     
> La versión de spark utilizada en esta imagen es la 4.0.1 pero ocurre de forma análoga en 3.5.7  

De esta forma ya tenía solucionado este problema.   
Ahora, simplemente debería definir la IP de forma estática y hacer correr al master bajo esa IP y que los workers se conecten a la misma.    
Si bien este razonamiento es correcto, nacen dos preguntas naturales:
- ¿Cómo podría garantizar que una persona que pruebe el proyecto pueda utilizar esta IP sin problemas al momento de la creación? 
- ¿Qué pasa si tiene mas servicios desplegados y alguno está usando la IP provista?

Para resolver este problema decidí aplicar una IP estática al momento de creación de la red y del contenedor de maestro de spark.  
Ahora la pregunta es ¿qué IP o rango de IP podría utilizar que sea poco probable que se esté utilizando?   
Dado que los contenedores docker tienden a definir los rangos de IP entre: 172.16.0.0/16 y 172.17.0.0/16, esto significa que puede estar en el rango [172.X.0.0;172.X.255.255] donde X puede ser 16 o 17.     
Si bien la probabilidad de elegir una IP que colisione con una ip creada ya es poco probable, decidí definir una IP de clase A.   

La IP elegida fue: "10.20.30.47" pero podria haber sido una cualquiera del rango [10.0.0.0;10.255.255.255]

Ahora simplemente debe actualizarse el docker-compose:
Actualizamos la definición de la red.
- Versión Original:

    ``` docker
    networks:
    net_proyecto_matias_alvarez_proc_tiempo_real:
        driver: bridge
    ``` 

- Versión final:
    ``` docker
    networks:
    net_proyecto_matias_alvarez_proc_tiempo_real:
        driver: bridge
        ipam:
        config:
            - subnet: 10.20.30.0/24 
            gateway: 10.20.30.1
    ``` 

Luego debemos actualizar el contenedor master:

``` docker 
    # Variables de Entorno
    SPARK_MASTER_HOST: 10.20.30.47
    SPARK_LOCAL_IP: 10.20.30.47    
    SPARK_DRIVER_HOST: 10.20.30.47 
    SPARK_PUBLIC_DNS: 10.20.30.47  
    
    # Definición de RED
    networks:
    net_proyecto_matias_alvarez_proc_tiempo_real:
        ipv4_address: 10.20.30.47  
    # Comando de ejecución al momento de iniciarse
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.master.Master --host 10.20.30.47 --port 7077 --webui-port 8080 
``` 

y volver a ejecutar los contendores:

Maestro:
<!-- <p align="center"> <img src="./images/error_spark_workers_solucion_2_url_master_invalida.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/1fcVyYrr/error-spark-workers-solucion-2-url-master-invalida.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/1fcVyYrr/error-spark-workers-solucion-2-url-master-invalida.png)

Worker (en este caso el 1):
<!-- <p align="center"> <img src="./images/error_spark_workers_solucion_2_url_master_invalida_worker_1.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/PZZbVdvv/error-spark-workers-solucion-2-url-master-invalida-worker-1.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/PZZbVdvv/error-spark-workers-solucion-2-url-master-invalida-worker-1.png)

Si nos dirigimos a "http://localhost:8080/" veremos:
<!-- <p align="center"> <img src="./images/ejemplo_spark_ui_funcionando.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/Rps4q4DR/ejemplo-spark-ui-funcionando.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/Rps4q4DR/ejemplo-spark-ui-funcionando.png)

Si ingresamos a alguno de los workers por ejemplo al worker 1: "http://10.20.30.8:8081/" veremos que carga de forma correcta:   
<!-- <p align="center"> <img src="./images/ejemplo_sparkui_worker1.png"  width="auto" height="auto"> -->
<p align="center"> <img src="https://i.ibb.co/jPN98Z1y/ejemplo-sparkui-worker1.png"  width="auto" height="auto">

[Link Imagen](https://i.ibb.co/jPN98Z1y/ejemplo-sparkui-worker1.png)


De modo de prueba podemos ejecutar /opt/spark/bin/pyspark y ver si es capaz de ejecutar un comando simple:
<!-- <p align="center"> <img src="./images/ejemplo_spark_probando_funcionamiento.png"  width="auto" height="auto">   -->
<p align="center"> <img src="https://i.ibb.co/S4K0T1hL/ejemplo-spark-probando-funcionamiento.png"  width="auto" height="auto">  

[Link Imagen](https://i.ibb.co/S4K0T1hL/ejemplo-spark-probando-funcionamiento.png)  

<!-- <p align="center"> <img src="./images/ejemplo_spark_probando_funcionamiento_spark_ui.png"  width="auto" height="auto">   -->
<p align="center"> <img src="https://i.ibb.co/GQPQ8LtW/ejemplo-spark-probando-funcionamiento-spark-ui.png"  width="auto" height="auto">  

[Link Imagen](https://i.ibb.co/GQPQ8LtW/ejemplo-spark-probando-funcionamiento-spark-ui.png)  

De esta forma confirmamos que el maestro y los workers están funcionando correctamente.  

#### **Dependencias Y Problemas Versiones Nuevas**
Una vez solucionado el problema anterior, podemos empezar a realizar el script para procesar los eventos en tiempo real, pero nos encontramos con un primer problema:

Debemos definir correctamente las distintas dependencias para poder iniciar el proceso de conexión a kafka, procesar los datos y enviarlos al delta lake.  
Recordemos que inicialmente estaba utilizando la versión 4.0.1.   
Dado que Apache Spark 4.0.1 es la versión más reciente, es un poco cuestión de suerte encontrar que las dependencias funcionen entre sí, es decir, los desarrolladores de cada dependencia hayan actualizado a una versión compatible con la 4.0.1 de spark o en contra parte, que las versiones se mantengan compatibles.
 
Las dependencias mínimas que necesito son:
- **commons-pool**
- **delta-spark**
- **kafka-clients**
- **spark-sql-kafka**
- **spark-token-provider-kafka**

A excepción de kafka-cliente que estoy obligado a utilizar la versión 3.7.2, el resto es un poco prueba y error encontrar la versión compatible entre todos.   

El único punto de partida es que debe buscarse aquellas dependencias que utilicen la versión de scala 2.13 y luego puede probarse a través de la fecha de lanzamiento de cada dependencia (fechas cercanas tienen mayór posibilidad).   
Por supuesto, cada una de ellas se lanza en la fecha que los desarrolladores la liberan.

> [!TIP]   
> Hay dos formas de utilizar/descargar las dependencias.   
> La primera es descargarla a través de https://repo1.maven.org/maven2, buscando la dependencia exacta y luego descargando las distintas versiones.   
> La segunda es utilizar el flag --packages \<groupId:artifactId:version> al momento de realizar el spark-submit   
> Por ejemplo: /opt/spark/bin/spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.1  ...
> De esta forma, Spark la descarga y la distribuye entre los nodos.

Lo mayór que llegue a avanzar fue utilizando las siguientes librerias:
- **delta-spark_2.13-4.0.0.jar**
- **kafka-clients-3.7.2.jar**
- **spark-sql-kafka-0-10_2.13-4.0.1.jar**
- **spark-token-provider-kafka-0-10_2.13-4.0.1.jar**

Como podrá notar la última versión publicada de de delta-spark al momento de probarse era la 4.0.0, si bien, posiblemente funcionará con spark 4.0.1 podría llegar a no funcionar.  
A este punto llegue al error final que ya no pude superar: Una clase faltante del paquete commons-pool2.   
Probe distintas versiones de commons-pool desde 2.11.1 hasta 2.9.0 (la última, según fecha de lanzamiento).   

Investigando sobre el error descubrí que el problema radicaba en la versión de Apache Kafka.    
La versión 3.7.2 ya no era soportada por Apache Spark 4.0.1.     
Si quería seguir con esta versión debía upgradear la versión de Kafka al rango [3.9.0;4.0.0], pero como explique anteriormente, no quería complicarme con tener que actualizar el script productor y consumidor ya realizados.   

Una vez entendiendo el problema me puse a investigar qué versión de spark reciente podía tolerar kafka 3.7.2, de esta investigación encontré que la última versión liberada de Spark 3 podía manejarla.   
Ya sabiendo “en que parte me encuentro ahora" se vuelve a realizar todo el proceso de encontrar el conjunto de dependencias compatibles aunque ahora buscando que utilicen scala 2.12.   
El resultado final fue las siguientes dependencias:

- **commons-pool2-2.11.1.jar**: Proporciona un pool de objetos genéricos para reutilizar conexiones y recursos.  
- **kafka-clients-3.7.2.jar**: Cliente oficial de Kafka para producir y consumir mensajes de topics.  
- **spark-streaming-kafka-0-10_2.12-3.5.7.jar**: Conector de Spark Streaming para integrar con Kafka.
- **delta-spark_2.12-3.3.2.jar**: Conector de Spark SQL para leer/escribir streams de DataFrames desde/hacia Kafka.  
- **spark-sql-kafka-0-10_2.12-3.5.7.jar**: Maneja autenticación y tokens de seguridad para la integración Spark-Kafka.  
- **spark-token-provider-kafka-0-10_2.12-3.5.7.jar**: Conector para trabajar con Delta Lake, proporcionando tablas transaccionales sobre datos.  
- **delta-storage-3.3.2.jar** : Capa de almacenamiento backend para Delta Lake, maneja operaciones de archivos.

> [!NOTE]      
> Si observa "./data/spark/libs" observará que hay más dependencias pero relacionadas a mongoDB.      
> Estas se mantienen para el próximo proyecto de arquitecturas de streaming, donde realizaré arquitecturas como lambda y delta, que necesitan de una capa de procesamiento batch.     
> Mi idea es utilizar la información provista del almacén de eventos para procesar ciertos datos que no son procesados en streaming y que son de interés.  

Una vez resueltas estas problemáticas podemos avanzar hacia el diseño del procesamiento de datos en streaming.   

### **Diseñando El Procesamiento Con Structured Streaming**

Para realizar el procesamiento de los datos inicialmente hay que configurar la sesión de spark con las extensiones para Delta Lake y la definición de la ubicación de las tablas Delta, además de otras configuraciones de utilidad, como por ejemplo, eliminar las inferencia de esquema y la ejecución de consultas adaptativas.    
El objetivo de estas configuraciones es hacer que el stream sea confiable y eficiente.  
Recuerde que al utilizar Structured Streaming se utiliza SparkSession.   

> [!IMPORTANT]  
> Eliminar la inferencia de esquema de forma automática es importante para nuestro caso de uso.   
> Apache Spark asume que al inferir el esquema este será rígido y no cambiará, generando un error al intentar procesar un evento con un esquema distinto.   
> Para mi caso de uso es obligatorio desactivarlo, la mayoría de los eventos no utilizan el mismo esquema final, algunos muestran información de dos personajes, otros incluso muestran un mapa, e incluso, hay atributos propios agregados por el propio evento fuera del recomendado por los ReponsesTypes.  

Ya resuelta las configuraciones necesarias ahora tenemos que lograr consumir los eventos del juego.   
Para eso utilizamos readStream() y lo configuramos para consumir el cluster de kafka donde nos suscribimos al topic "game_events" buscando obtener solo los datos más recientes.  

Los datos que ingresan se transforman mediante un proceso de parseo que convierte los valores JSON en una estructura tabular utilizando un esquema predefinido, extrayendo campos clave como el timestamp del evento, tipo de evento y estado, mientras se preserva el timestamp original de Kafka para trazabilidad.  

En este punto es importante el esquema base Responses utilizado para brindar un esquema general.      
Recuerde que los distintos Reponses utilizan el esquema base para extenderlo y que este brinda los atributos mencionados anteriormente, permitiendo de esta forma, que podamos utilizar el método get_json_object() el cual permite obtener los valores de un JSON a través del uso de JsonPath.  

> [!TIP]    
> Si desea ver ejemplos de uso de JsonPath puede revisar el proyecto "Proyecto de Ingeniería de Datos con Apache NiFi, SQL Server 2022 y Apache Superset".   

Si bien el uso de este método debe hacerse con cuidado, ya que no es del todo eficiente, nos permite gestionar el esquema dispar inicial de nuestros eventos.  
Una estrategia que se puede utilizar es obtener el tipo de evento con get_json_object() y luego basado en su valor aplicar el esquema establecido en "./data/spark/jobs/utils/schemas/schemas.py" usando from_json() pero tenemos la contra que debemos configurar la encadenación con when() y otherwise() para muchos esquemas.   
Otra estrategia sería crear un esquema general con todos los atributos posibles, pero esto generaría un esquema gigante con un montón de atributos que mayoritariamente serian nulos, haciendo una opción peor que la anterior.  

Dado que quise evitar estos inconvenientes, opté para este proyecto por gestionar los datos necesarios con el método get_json_object().  

Para la capa de streaming se implementa cuatro métricas: 
- Calculo de jugadores onlines en ventajas de 5 minutos. Se cuentan personajes únicos y total de eventos.
- Agrupación de eventos por tipo en ventanas de 10 minutos categorizado los casos de éxito o fallo de la acción.
- Identificación de los mapas más activos en ventajas de 15 minutos, permitiendo entender la densidad de jugadores y patrones de juegos.  
- Distribución de razas en ventajas deslizantes de 5 minutos.

Cada una de las métricas mencionadas utiliza watermarks para manejar datos tardíos y ventanas de tiempo específicas apropiadas para su caso de uso.

Por ejemplo si cargamos las tablas Delta a DataFrames podríamos ver algo como lo siguiente:

<!-- <img src="./images/ejemplo_tipo_de_eventos_10min.png"  width="auto" height="auto">    -->
<img src="https://i.ibb.co/7NXf4R0g/ejemplo-tipo-de-eventos-10min.png"  width="auto" height="auto">   

[Link Imagen](https://i.ibb.co/7NXf4R0g/ejemplo-tipo-de-eventos-10min.png)   

> [!TIP]   
> Recuerde que "Fallido" se refiere a que no se pudo llevar a cabo la solicitud ya que no se cumplieron las necesidades del evento.  
> Por ejemplo "quest_evolución" de tipo fallido se da porque los 17 eventos fueron realizados por personajes con poca cantidad de reset a la mínima establecida.   

<!-- <img src="./images/ejemplo_cantidad_eventos_de_los_pj_en_los_ultimos_min.png"  width="auto" height="auto">    -->
<img src="https://i.ibb.co/MkbFVjPx/ejemplo-cantidad-eventos-de-los-pj-en-los-ultimos-min.png"  width="auto" height="auto">   

[Link Imagen](https://i.ibb.co/MkbFVjPx/ejemplo-cantidad-eventos-de-los-pj-en-los-ultimos-min.png)   

Ver los datos en DataFrame es más simple que si quisiéramos observar la información almacenada en el Delta Lake, por ejemplo, veríamos algo como esto:  
<!-- <img src="./images/cantidad_de_jugadores_por_mapa.png"  width="auto" height="auto">    -->
<img src="https://i.ibb.co/8L69rtGK/cantidad-de-jugadores-por-mapa.png"  width="auto" height="auto">   

[Link Imagen](https://i.ibb.co/8L69rtGK/cantidad-de-jugadores-por-mapa.png)   

Se implementa una función que se encarga de extraer información de personajes de aquellos eventos que tienen una interacción entre varios de ellos a través de todos los campos posibles dentro de esos eventos.    
Se utilizan operaciones de coalescencia para manejar la variabilidad en la estructura de los datos.   
Esta función busca consistentemente identificadores de personajes, razas y ubicaciones a través de los múltiples JsonPath posibles, filtrando luego cualquier registro que no contenga información esencial de personajes.

Para el almacenamiento, se define una función robusta que escribe las métricas en tablas Delta con manejo de errores completo, verificando DataFrames vacíos y proporcionando logging detallado.   
El script inicia múltiples streams de escritura hacia Delta Lake con ubicaciones de checkpoint separadas para garantizar exactamente una semántica de procesamiento, mientras opcionalmente también escribe en consola para fines de debugging y monitoreo.

Finalmente, el script implementa un manejo de excepciones comprehensivo que asegura la terminación ordenada de todos los streams en caso de errores, previniendo pérdida de datos y manteniendo la integridad del procesamiento, también se aplica una estrategia de graceful shutdown para almacenar todos los datos una vez enviada la señal de finalización.   

> [!TIP]    
> El graceful shutdown fue pensado para funcionar con el gestor, desde el contenedor y a través de la acción "kill" de Spark UI.        
> Desde el contendor tiene dos opciones:    
> La primera opción es utilizar la combinación CTRL+C, solo si realizó la ejecución de spark-submit y observa los logs de ejecución.      
> La segunda es matando el proceso a través del uso de kill -15 $NUM_PID o pkill -f "python3 /opt/spark/jobs/capa_procesamiento/mu_speed_layer.py".    
> Es importante que si utiliza el comando "kill" utilice el flag -15 para enviar la señal SIGTERM.   
> Para obtener el número de PID utilice el comando: pgrep -f "python3 /opt/spark/jobs/capa_procesamiento/mu_speed_layer.py"   
> Cualquiera de las opciones elegidas cerrará de forma segura el job de procesamiento.   

<!-- <img src="./images/spark_cerrado_seguro.png"  width="auto" height="auto">    -->
<img src="https://i.ibb.co/k2Jpctc4/spark-cerrado-seguro.png"  width="auto" height="auto">   

[Link Imagen](https://i.ibb.co/k2Jpctc4/spark-cerrado-seguro.png)   


## **Gestor Del Proyecto**
Se realiza un gestor del proyecto para facilitar la interacción con el proyecto.   
El mismo se encargará de todo el proceso, instalación, configuración, inicio y apagado de servicios y su desinstalación.
     
La ubicación se encuentra en la carpeta raíz del proyecto bajo el nombre "gestor_proyecto.sh".  

> [!TIP]  
> La decisión de utilizar bash está basada en la experiencia con otros proyectos armando distintos casos de usos de gestores.     
> En general, si no hay que gestionar muchas automatizaciones a través de la interacción con un archivo de configuración de distintos dominios usar bash simplifica el proceso.     
> Aun así, siempre depende de las necesidades de cada proyecto para tomar la mejor decisión sobre el diseño e implementación de un gestor.     

El gestor interactúa con un archivo de configuración que se encuentra en la raíz del proyecto llamado conf.dat.    
El mismo simplemente define un flag que persiste si se construyeron los servicios o no.   
Dependiendo del proyecto se tiene mas propiedades, por ejemplo, cantidad de nodos a utilizar, configuraciones de los servicios, etc.   

> [!IMPORTANT]     
> Nunca modifique algún valor en los archivos conf.dat de mis proyectos, el gestor o cualquier servicio responsable se encargará de gestionar cualquier cambio.   


Antes de utilizarlo debe seguir estos pasos:

``` bash
  # 1. Diríjase a la carpeta raíz del proyecto
  $ cd $UBICACION_RAIZ_DEL_PROYECTO 
  # 2. De permisos de ejecución al script
  $ chmod +x gestor_proyecto.sh
```

> [!IMPORTANT]    
> El símbolo $ debe ignorarse. Es una forma de explicitar que es un comando que debe aplicarse a la terminal.   

El gestor permite:
- Instalar el proyecto.
    - Sin iniciar los servicios.
        ``` bash
            $ ./gestor_proyecto.sh instalar
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_instalar_sin_iniciar.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/6JsKS1CZ/ejemplo-gestor-instalar-sin-iniciar.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/6JsKS1CZ/ejemplo-gestor-instalar-sin-iniciar.png)

    - Iniciando los servicios luego de la instalación.
        ``` bash
            $ ./gestor_proyecto.sh instalar_iniciar
        ``` 
        <p align="center"><em> Los dataset no fueron procesados previamente</em></p>
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_instalar_iniciar.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/PZtcJxWb/ejemplo-gestor-instalar-iniciar.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/PZtcJxWb/ejemplo-gestor-instalar-iniciar.png)

- Iniciar Servicios 
    - Servicio específico.
        ``` bash
            $ ./gestor_proyecto.sh iniciar_servicio $NOMBRE_SERVICIO
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_iniciando_servicio.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/shWX793/ejemplo-gestor-iniciando-servicio.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/shWX793/ejemplo-gestor-iniciando-servicio.png)

    - Inicia todos los servicios.
        ``` bash
            $ ./gestor_proyecto.sh iniciar_servicio ALL
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_iniciando_todos_los_servicio.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/JWP0xvwH/ejemplo-gestor-iniciando-todos-los-servicio.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/JWP0xvwH/ejemplo-gestor-iniciando-todos-los-servicio.png)

- Apagar Servicios 
    - Un servicio específico.
        ``` bash
            $ ./gestor_proyecto.sh apagar_servicio $NOMBRE_SERVICIO
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_apagando_servicio.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/h1J4BhJY/ejemplo-gestor-apagando-servicio.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/h1J4BhJY/ejemplo-gestor-apagando-servicio.png)

    - Todos los servicios a la vez.
        ``` bash
            $ ./gestor_proyecto.sh apagar_servicio ALL
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_apagando_todos_los_servicio.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/pBFFnN5q/ejemplo-gestor-apagando-todos-los-servicio.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/pBFFnN5q/ejemplo-gestor-apagando-todos-los-servicio.png)

- Desinstalar el proyecto completamente (junto a cualquier dato y almacenamiento).
    ``` bash
        $ ./gestor_proyecto.sh desinstalar
    ``` 
    <!-- <p align="center"> <img src="./images/ejemplo_gestor_desinstalar_proyecto.png" width="auto" height="auto"> </p> -->
    <p align="center"> <img src="https://i.ibb.co/hJCyd4ry/ejemplo-gestor-desinstalar-proyecto.png" width="auto" height="auto"> </p>
    
    [Link Imagen](https://i.ibb.co/hJCyd4ry/ejemplo-gestor-desinstalar-proyecto.png)

- Iniciar generacion eventos
    ``` bash
        $ ./gestor_proyecto.sh iniciar_generacion_eventos
    ``` 
    <!-- <p align="center"> <img src="./images/ejemplo_gestor_iniciar_generacion_eventos.png" width="auto" height="auto"> </p> -->
    <p align="center"> <img src="https://i.ibb.co/RT8t8qsr/ejemplo-gestor-iniciar-generacion-eventos.png" width="auto" height="auto"> </p>
    
    [Link Imagen](https://i.ibb.co/RT8t8qsr/ejemplo-gestor-iniciar-generacion-eventos.png)

> [!TIP]   
> Por alguna razón al usar el gestor se obtiene una pequeña latencia.   
> Podrá observar los eventos unos segundos después de que ocurran.      
> Esto es solo visual.   

- Finalizar generación de eventos
    ``` bash
        $ ./gestor_proyecto.sh finalizar_generacion_eventos
    ``` 
    <!-- <p align="center"> <img src="./images/ejemplo_gestor_finalizar_generacion_eventos.png" width="auto" height="auto"> </p> -->
    <p align="center"> <img src="https://i.ibb.co/wFrd1jwZ/ejemplo-gestor-finalizar-generacion-eventos.png" width="auto" height="auto"> </p>
    
    [Link Imagen](https://i.ibb.co/wFrd1jwZ/ejemplo-gestor-finalizar-generacion-eventos.png)


- Iniciar procesamiento streaming
    ``` bash
        $ ./gestor_proyecto.sh iniciar_procesamiento_streaming
    ``` 
    <!-- <p align="center"> <img src="./images/ejemplo_gestor_iniciar_procesamiento_streaming.png" width="auto" height="auto"> </p> -->
    <p align="center"> <img src="https://i.ibb.co/3G6nGJQ/ejemplo-gestor-iniciar-procesamiento-streaming.png" width="auto" height="auto"> </p>
    
    [Link Imagen](https://i.ibb.co/3G6nGJQ/ejemplo-gestor-iniciar-procesamiento-streaming.png)

> [!IMPORTANT]    
> Inicie el procesamiento de streaming antes de la generación de eventos.    

- Finalizar procesamiento Streaming

    ``` bash
        $ ./gestor_proyecto.sh finalizar_procesamiento_streaming
    ``` 
    <!-- <p align="center"> <img src="./images/ejemplo_gestor_finalizar_procesamiento_streaming.png" width="auto" height="auto"> </p> -->
    <p align="center"> <img src="https://i.ibb.co/dsLtjdNM/ejemplo-gestor-finalizar-procesamiento-streaming.png" width="auto" height="auto"> </p>
    
    [Link Imagen](https://i.ibb.co/dsLtjdNM/ejemplo-gestor-finalizar-procesamiento-streaming.png)

- Iniciar el Consumer
    ``` bash
        $ ./gestor_proyecto.sh iniciar_consumer
    ``` 
> [!TIP]   
> El gestor solo inicia el consumer si este no esta ejecutandose.   
> El mismo se inicia al momento de iniciar el contendor mu_online por lo que no debería iniciarlo.  

- Finalizar el Consumer
    ``` bash
        $ ./gestor_proyecto.sh finalizar_consumer
    ``` 
    
- Ver información de utilidad
    - Ver URLs
        ``` bash
            $ ./gestor_proyecto.sh ver_urls_webui
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_ver_urls.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/pcFzrjB/ejemplo-gestor-ver-urls.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/pcFzrjB/ejemplo-gestor-ver-urls.png)

    - Ver información de los contenedores.
        ``` bash
            $ ./gestor_proyecto.sh ver_info_contenedores
        ```
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_ver_info_contendores.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/NdKXNL5Y/ejemplo-gestor-ver-info-contendores.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/NdKXNL5Y/ejemplo-gestor-ver-info-contendores.png)

    - Ver la ayuda.
        ``` bash
            $ ./gestor_proyecto.sh
            $ ./gestor_proyecto.sh ayuda
        ``` 
        <!-- <p align="center"> <img src="./images/ejemplo_gestor_ayuda.png" width="auto" height="auto"> </p> -->
        <p align="center"> <img src="https://i.ibb.co/TDdpQnVn/ejemplo-gestor-ayuda.png" width="auto" height="auto"> </p>
        
        [Link Imagen](https://i.ibb.co/TDdpQnVn/ejemplo-gestor-ayuda.png)

> [!TIP]  
> La variable de entorno de ejemplo $NOMBRE_SERVICIO debe contener alguno de estos valores:
> **mu_online**: Inicia el contendor encargado de simular los eventos de MuOnline              
> **kafka_1**: Inicia el contenedor de Kafka 1.              
> **kafka_2**: Inicia el contenedor de Kafka 2.               
> **kafka_3**: Inicia el contenedor de Kafka 3.               
> **spark_master**: Inicia el contenedor maestro de apache spark.              
> **spark_worker_1**: Inicia el contenedor worker 1 de apache spark.                
> **spark_worker_2**: Inicia el contenedor worker 2 de apache spark.                
> **spark_history_server**: Inicia la interfaz de supervisión de apache spark.              
> **mongodb**: Inicia el contendor de MongoDB.               
> **mongo_express**: Inicia la plataforma Mongo Express.                
> **ALL**: Hace referencia a todos los servicios mencionados.               


## **Ejecución Del Proyecto**
Para ejecutar el proyecto realice lo siguiente:

``` bash
  # 0. De forma recomendada cambie el nombre de la carpeta por uno simple, por ejemplo "proyecto_matias_alvarez_arq_kappa"
  $ mv $UBICACION_RAIZ_DEL_PROYECTO proyecto_matias_alvarez_arq_kappa

  # 1. Diríjase a la carpeta raíz del proyecto
  $ cd $UBICACION_RAIZ_DEL_PROYECTO 

  # 2. De permisos de ejecución al script
  $ chmod +x gestor_proyecto.sh 

  # 3. Instale el proyecto e inicie los servicios
  $ ./gestor_proyecto.sh instalar_iniciar

  # Si desea evitar tener que iniciar sesión de los objetos Cuenta y Personaje
  $ docker exec mu_online_proyecto_proc_tiempo_real_matias_alvarez bash -c  "cp /mu_online/db/bd_creadas/con_jugadores_minimos_online/proyecto_matias_alvarez.db /mu_online/db/proyecto_matias_alvarez.db"

  # También puede eliminar la base de datos (o cambiarle el nombre) para que se cree una nueva desde cero.  
  # Al momento de ejecutarse el generador de eventos creará Cuentas y Personajes y luego iniciará sesión varias de ellas.  

  # 4. Inicie el procesamiento de streaming
  $ ./gestor_proyecto.sh iniciar_procesamiento_streaming

  # 5. Inicie la generación de eventos
  $ ./gestor_proyecto.sh iniciar_generacion_eventos

  # 6. Luego de visualizar los distintos eventos generados, finalice los procesos
  $ ./gestor_proyecto.sh finalizar_procesamiento_streaming
  $ ./gestor_proyecto.sh finalizar_generacion_eventos

  # 7. Desinstale el proyecto
  $ ./gestor_proyecto.sh desinstalar
``` 

### **¿Qué hacer si todo sale mal?**
En el caso que no pueda utilizar el gestor del proyecto realice lo siguiente:

``` bash
  # 0. De forma recomendada cambie el nombre de la carpeta por uno simple, por ejemplo "proyecto_matias_alvarez_arq_kappa"
  $ mv $UBICACION_RAIZ_DEL_PROYECTO proyecto_matias_alvarez_arq_kappa

  # 1. Diríjase a la carpeta raíz del proyecto
  $ cd $UBICACION_RAIZ_DEL_PROYECTO 

  # 2. Instale el proyecto e inicie los servicios
  $ docker compose up --build --detach

  # Si desea evitar tener que iniciar sesión de los objetos Cuenta y Personaje
  $ docker exec bash mu_online_proyecto_proc_tiempo_real_matias_alvarez -c "cp /mu_online/db/bd_creadas/con_jugadores_minimos_online/proyecto_matias_alvarez.db /mu_online/db/proyecto_matias_alvarez.db"
  
  # En caso que mu_online no inicie el Consumer debe iniciarlo.
  # Inicialmente no hace falta realizarlo ya que se inicia el iniciar el contendor mu_online.
  # Tenga en cuenta que si finaliza el Consumer deberá iniciarlo antes del procesamiento en streaming
  # $ docker exec -ti mu_online_proyecto_proc_tiempo_real_matias_alvarez bash -c "python src/Consumer/consumer.py &" 

  # 3. Inicie el procesamiento de streaming
  $ docker exec -ti spark_master_proyecto_proc_tiempo_real_matias_alvarez bash -c "/opt/spark/bin/spark-submit --master spark://10.20.30.47:7077 --driver-memory 2g --executor-memory 2g /opt/spark/jobs/capa_procesamiento/mu_speed_layer.py"

  # 4. Inicie la generación de eventos
  # Si desea visualizar los eventos puede quitar el simbolo '&'
  $ docker exec -ti mu_online_proyecto_proc_tiempo_real_matias_alvarez bash -c "python src/Game.py &"

  # 5. Luego de visualizar los distintos eventos generados, finalice los procesos
  $ docker exec -ti spark_master_proyecto_proc_tiempo_real_matias_alvarez bash -c "pkill python3 /opt/spark/jobs/capa_procesamiento/mu_speed_layer.py"
  $ docker exec -ti mu_online_proyecto_proc_tiempo_real_matias_alvarez bash -c "pkill python src/Game.py"

  # 6. Desinstale el proyecto
  $ docker compose down -v
``` 

## **Conclusiones**
La implementación del proyecto muestra cómo se puede diseñar e implementar una solución completa para la generación, procesamiento y el análisis de eventos para un servidor de Mu Online.    
Las tecnologías utilizadas permiten construir un sistema robusto, escalable, eficiente, extensible, disponible y tolerante a fallo que proporciona información valiosa para mejorar la experiencia del jugador e incluso optimizar/mejorar el rendimiento del "juego".  

Vimos la importancia de generar un sistema de eventos coherente que permiten generar eventos de calidad, a través de la abstracción y modelado de los distintos agentes del juego, como las Cuentas, Personajes, Clases, Mapas, etc.   
Esta interacción permitió crear una capa de acceso a los datos donde los objetos tenían una consistencia fuerte teniendo de esta forma la última versión.   
El modelado de los datos en SQLite permite simplificar la escritura y lectura para el proyecto, si bien no es un modelo correctamente normalizado, permite que la escritura y consulta de los datos tengan un buen performance, por ejemplo, tener en el esquema atributos derivados que se deberían calcular permanentemente permite ahorrar tiempo de consulta a cambio de redundancia de datos y posibles errores de actualización si no se tiene cuidado (cosa que las formas normales estrictas evitan).   
Para mejorar el rendimiento se aplicó una nueva estrategias (usada en mis proyectos) a través del uso de LRU realizado en Python, dándonos un sistema caché para recuperar y almacenar los objetos aumentando la velocidad de generación de eventos.   

Siguiendo un enfoque robusto se desarrollaron clases para especificar errores propio del sistema, ya sea basados en los objetos del juego, del ServerManager o con la base de datos, por ejemplo, en caso que un objeto y la base de datos tuvieran versiones distintos se lanza la excepción "ObjectInconsistentWithDataBaseInformationError".   
También se gestionan estos errores para evitar el cierre del juego, arrastrar errores de los objetos o fallar al generar un evento.

Para darle un esquema a los eventos se implementó distintos formatos de respuestas a través de la clase Response y las clases que extienden a la misma, de esta forma los eventos siguen un esquema designado que facilita a la hora de saber cómo pueden llegar estos al momento de procesarse, ya sea con spark, kafka, o cualquier otro framework de procesamiento.    
Recordemos que todo el sistema es auditable a través del Logger, que almacena la información de todo lo que ocurre a través de distintos niveles de detalles y formato de escritura.   
Su modelado de tipo asíncrono esta pensado en que a medida que se procesan los distintos bloques de código el sistema no debe esperar a que el logger almacene la información, de esta forma se aumenta el perfomance de la aplicación.   

El diseño fue creado para que fuera fácilmente extensible, pueden agregarse nuevos objetos, eventos y mecánicas.   
Desde un punto de escalabilidad y evolución, no es tan complejo migrar de SQLite a otra base de datos como Postgres, simplemente hay que realizar ciertos cambios en la clase Driver y el schema definido (los tipos de datos de SQLite son distintos a los de postgres), luego, simplemente revisar las consultas aplicadas a la base de datos aunque dado que las consultas utilizadas no son tan distintas entre los dos lenguajes la migración śintactica no generará ningún problema.   
El resto de los componentes seguiría igual, gracias a la separación de responsabilidades y desacople entre los distintos componentes.   
Lo mismo sucede si deseara migrar el sistema caché a redis, memcached, o cualquier otro, se modifica parcialmente la clase Driver para que ahora se gestionen los objetos a través del nuevo sistema.

Para distribuir estos eventos se utiliza Apache Kafka, para eso se configura un cluster de 3 nodos para que trabajen en conjunto dando disponibilidad, tolerancia a fallo y redundancia (dado el factor de replicación).   
También se configura el protocolo KRAFT para evitar tener que configurar e iniciar Zookeeper ahorrándonos gasto de recursos, velocidad de decisión y un posible punto de fallo (si falla zookeeper fallan todos los nodos).   
Todos los eventos se retienen hasta 7 días, en caso que no se consumieran puede seguirse desde donde se dejó.  

Estos datos/eventos son publicados por el juego a un topic llamado Game_Events que luego es consumido por Apache Spark para ser procesados a través de Structured Streaming y por un consumidor que envía los datos al almacén de eventos en MongoDB.    

Para procesar los eventos en casi tiempo real (spark procesa en micro-lotes) se implementa, configura e inicia un cluster de spark con un maestro y dos trabajadores.     
Para poder utilizar spark de forma correcta se debió implementar una IP estática para el maestro ya que por alguna razón los workers no era capaz de entender el nombre de host, aunque podían comunicarse entre si y ver la ip del master a través del comando "getent hosts ...".    
Dado que es menos probable que se utilice una IP de rango Clase A y genere conflictos con otros proyectos o contenedores se le asigna uno al maestro, solucionando el problema.   
Volviendo al procesamiento en streaming, el script procesa algunos eventos de interés, por lo que se debió configurar de forma correcta el cluster bajando las dependencias necesarias para nuestro caso, teniendo en cuenta compatibilidad de nuestros servicios utilizados y de las distintas dependencias, crear carpetas necesarias y brindando los privilegios necesarios a las mismas.     
Luego, se configuran ciertos comportamientos esperados en el procesamiento con el objetivo de evitar errores, mejorar performance y evitar cierres abruptos ante errores.   
Los eventos son procesados en ventanas temporales dividiendo el flujo de datos en segmentos temporales para realizar agregaciones de interés utilizando estrategias de ventanas fijas (dándonos información en un tiempo fijo) y deslizantes (dándonos información más detallada a través del tiempo, superponiendo los datos en cierto momento y viendo que sucede luego de cierta cantidad de tiempo).
Todos estos datos procesados son almacenados en Delta Lake que nos proporciona confiabilidad, rendimiento y flexibilidad junto a beneficios como transacciones ACID, aplicación de esquemas, capacidades de viaje en el tiempo (time travel) y optimizaciones para mejorar el rendimiento.   
Se aplica una estrategia de checkpoints para que los eventos solo se procesen una única vez, evitando tener eventos duplicados y generar problemas a la hora de realizar análisis.   

Recuerde que puede analizar los datos operativos y de eventos con las distintas herramientas provistas para el proyecto.

El proyecto es desplegado a través de docker donde se diseñó los distintos DockerFiles que configuran los servicios y el docker-compose.yml que crean esos servicios.  
Se definieron volúmenes gestionados por docker y volúmenes de tipo bind mount, de esta forma persistimos información y también podemos interactuar con la misma desde el sistema host.  

> [!IMPORTANT]  
> En un futuro se sacará una nueva versión de este proyecto orientado a arquitecturas de streaming donde aplicaremos distintas arquitecturas como Lambda, Delta, entre otras, a través de distintas estrategias de procesamiento donde utilizaremos frameworks como Kafka, Flume y nuevamente Spark pero aplicando procesamientos más complejos para finalmente dar comparativas, casos de usos y ventajas y desventajas.     
> Este proyecto será subido a GitHub, posiblemente bajo el nombre de "Arquitecturas De Streaming y Estrategias De Procesamientos", o usando el nombre de este proyecto pero con el sufijo "Parte 2".   
> Sea cual sea la decisión se actualizará la sección de "Otros Proyectos" y esta nota.    

## **Otros Proyectos**   
En esta sección encontrará los distintos proyecto que he realizado, puede ver el de su interés o aquellos que permiten solucionar alguna problematica de su empresa.   
Cada uno de ellos representan arquitecturas de referencia diseñadas específicamente para resolver problemáticas empresariales reales como: lentitud en procesos de datos, mala gobernanza o calidad de datos después de aplicar procesos de transformación, reporting inconsistente, infraestructuras frágiles y con falta de escalabilidad, problemas disponibilización de datos, patrones correctos de modelados, almacén de datos correcto para su caso de uso y su implementación, migración a entornos big data, etc.   

Cada desarrollo ofrece una solución completa (end-to-end), robusta y eficiente, implementada con tecnología de vanguardia y explicada en detalle desde el principio hasta el final.    
Encontrarás documentación exhaustiva que cubre la toma de decisiones, diseño arquitectónico, selección de tecnologías y proceso de implementación, complementada con fundamentos teóricos para facilitar su comprensión tanto para perfiles técnicos como de negocio.  
Puede utilizar la tabla de contenido para avanzar a las secciones de su interés y observar las imagenes de ejecución real del proyecto a medida que avanza en el.   

Todos los proyectos se resuelven de forma automatizada ya que incorporan un gestor CLI que automatiza completamente el despliegue, configuraciones, operaciones y cualquier otra necesidad.    
De esta forma con un solo comando cualquier usuario puede tener el sistema funcionando en minutos, sin necesidad de intervención manual o conocimiento técnico especializado, permitiendo evaluar la solución en condiciones reales de operación.

Recuerde que estas implementaciones no son solo demostraciones técnicas, sino propuestas prácticas y extrapolables que muestran diferentes enfoques para resolver desafíos complejos en entornos empresariales.

Le invito a explorar los repositorios para descubrir cómo estas soluciones pueden aplicarse en su contexto específico.   

Estos Proyectos son:
- **Infraestructura Big Data: Cluster Hadoop & Estrategías De Migración Multi-Herramienta**     
    Enfocado para organizaciones con data warehouses tradicionales que enfrentan limitaciones críticas de escalabilidad cuando los volúmenes de datos superan la capacidad de sistemas relacionales convencionales.   
    La migración hacia entornos Big Data representa un desafío técnico complejo que consume meses de planificación y ejecución, con altos riesgos de interrupción operativa y pérdida de integridad de datos.   
    La falta de estrategias de migración probadas genera incertidumbre en la transición, mientras la carencia de interfaces unificadas limita el acceso a datos distribuidos para equipos de negocio.    
    La dependencia de soluciones propietarias incrementa costos de licenciamiento y reduce flexibilidad arquitectónica, afectando la capacidad de adaptación a nuevas fuentes de datos y casos de uso analítico.

    Se diseña e implementa una plataforma Big Data enterprise que migra data warehouse dimensional completo desde SQL Server hacia arquitectura distribuida mediante cluster Hadoop pseudo-distribuido implementado desde binarios oficiales.    
    La solución consolida +12 servicios especializados incluyendo Hadoop 3.4.1 con NameNode, 3 DataNodes, ResourceManager y NodeManager configurados con replicación triple y tolerancia a fallos N-1.    
    El data warehouse distribuido se implementa con Apache Hive 3.1.3 y metastore PostgreSQL 17.5, proporcionando capacidad SQL sobre datos en HDFS.    
    Se desarrollan 3 estrategias de migración optimizadas: Apache Sqoop para transferencia batch masiva mediante MapReduce logrando 5x mayor velocidad que ETL tradicional, Apache NiFi para orquestación visual con capacidades de streaming que reduce tiempo de desarrollo en 60%, y BCP para transferencias críticas de alto rendimiento.    
    La arquitectura incluye Apache Hue como interfaz unificada que permite a equipos de negocio realizar análisis de forma autónoma sin dependencia de especialistas técnicos.    
    La automatización completa con Docker reduce tiempos de despliegue en 80% mediante gestor Bash que gestiona todo el ciclo de vida desde construcción hasta migración, estableciendo base escalable para analytics a nivel petabyte con configuración de memoria optimizada (4GB Map, 8GB Reduce) y balanceador de cluster con threshold del 10%.

    Tecnologías: Apache Hadoop 3.4.1, Apache Hive 3.1.3, Apache Sqoop 1.4.7, Apache NiFi 1.27, Apache Hue 4.11.0, PostgreSQL 17.5, SQL Server 2022, Docker, Bash 5.2.21, pgAdmin 4.


- **Sistemas de Replicación MySQL Enterprise: Alta Disponibilidad, Escritura y Automatización Avanzada**    
    Enfocado para organizaciones que dependen de bases de datos críticas que enfrentan desafíos operativos severos en gestión de alta disponibilidad y escalabilidad.   
    Las configuraciones manuales de replicación consumen horas de especialistas y son propensas a errores humanos que generan downtime costoso.   
    La falta de automatización en failover y recuperación ante desastres impacta directamente la continuidad del negocio, mientras la incapacidad para escalar dinámicamente limita el crecimiento y adaptación a demandas fluctuantes.   
    Sistemas legacy sin monitoreo unificado imposibilitan la detección temprana de problemas, generando pérdidas financieras por interrupciones no planificadas y afectando la experiencia del usuario final.   

    Se diseña e implementa una plataforma enterprise de replicación MySQL que redefine la gestión de bases de datos distribuidas mediante automatización integral.   
    La misma implementa 4 arquitecturas avanzadas (Maestro-Esclavo, Maestro-Maestro, Circular, Grupo) con capacidades de failover automático en menos de 30 segundos y sistema de versionado con snapshots para rollback inmediato, también permite configurar el nivel de sincronización.       
    La solución combina scripts Bash que reducen despliegues de horas a segundos y eliminan 90% de errores de configuración manual, con framework Python especializado que aplica patrones Singleton y Observer para validación de consistencia transaccional entre nodos.   
    La arquitectura diferenciadora incluye sistema de gestión de ciclo de vida completo que automatiza configuración, operación y mantenimiento de clusters, escalado dinámico de 1 a 9 nodos con distribución inteligente de carga y tolerancia a fallos N-1, stack de monitoreo enterprise con Prometheus, Grafana y cAdvisor que reduce detección de problemas en 70% mediante métricas en tiempo real, implementación de replicación por grupo con algoritmos de consenso para alta disponibilidad automática, e integración MySQL Router con AdminAPI e InnoDB Cluster para enrutamiento inteligente de conexiones.   
    Los procesos de automatización clave abarcan configuración automática de métodos de replicación (Bin-Log y GTID) según topología, bootstrapping inteligente que adapta procedimientos por tipo de nodo y modelo, sistema de backups versionado con gestión de estados y recuperación granular, y framework de testing que valida consistencia transaccional y detecta inconsistencias pre-producción.    
    Métricas de impacto cuantificables: 90% reducción en errores de configuración, failover automático en menos de 30 segundos, 99.95% uptime, 40% mejora en rendimiento de escritura, 70% reducción en tiempo de detección de problemas.

    Tecnologías: MySQL 8.4.3 (Server, Router, Shell, AdminAPI), Docker, Python 3.10-3.12, Bash 5.1.16, Prometheus 3.2.0, Grafana 11.5.2, cAdvisor 0.49.1, SQLAlchemy, MySQL-Connector-Python, Docker-Compose

- **Plataforma de Datos Empresarial: Pipeline E2E, ETL Vectorizado, Orquestación Airflow, DW Dimensional y BI**
    Enfocado para organizaciones que enfrentan desafíos críticos en la gestión integral de datos empresariales, donde la información proveniente de múltiples fuentes operativas (ventas, compras, proveedores, empleados, gastos) converge sin una estrategia unificada.   
    Estas empresas sufren consecuencias directas como reporting inconsistente entre áreas, procesos ETL manuales que consumen días de procesamiento y son propensos a errores, falta de visibilidad unificada del negocio para la toma de decisiones estratégicas, y arquitecturas frágiles sin automatización que imposibilitan la escalabilidad.   
    La incapacidad para transformar datos crudos distribuidos en inteligencia accionable impacta directamente en la ventaja competitiva y eficiencia operacional, generando pérdidas financieras por decisiones basadas en información desactualizada o incompleta.

    La solución implementa una plataforma de datos empresarial completa que transforma datos operativos en inteligencia estratégica mediante un pipeline E2E automatizado.   
    El núcleo tecnológico integra un framework ETL modular en pandas con procesamiento vectorizado que acelera transformaciones en 40% y mejora la calidad de datos en 85%, procesando datasets heterogéneos (CSV, XLSX, etc) con detección automática de encoding y separadores (en caso de ser necesario).   
    La orquestación con 5 DAGs complejos en Apache Airflow logra 70% de mejora en velocidad mediante procesamiento concurrente y automatiza +20 horas semanales de trabajo manual, mientras el data warehouse dimensional Kimball implementado en SQL Server con SCD Tipo 2 optimiza el rendimiento de consultas en 60% y garantiza historización completa.

    La arquitectura en capas segmenta responsabilidades mediante redes Docker especializadas, donde la capa de orquestación gestiona Airflow con metadatos en MySQL y procesamiento Python, la capa de almacenamiento implementa el DW con modelo dimensional y sistema de comunicación event-driven, y la capa de visualización proporciona BI self-service con Apache Superset.   
    El sistema identifica y corrige 95% de incidencias en tiempo real mediante validación multi-capa que incluye detección de outliers por método IQR, gestión avanzada de duplicados (directos y no directos) con trazabilidad completa, normalización de formatos geográficos y desnormalización inteligente de fechas, nombres, productos y sociedades.

    La innovación clave incluye el sistema de comunicación event-driven mediante Listener Python que garantiza coordinación síncrona entre Airflow y SQL Server a través de base de datos dedicada, permitiendo solicitudes de creación de infraestructura, procesamiento de áreas de preparación y carga dimensional con confirmación de estado en tiempo real.   
    El framework de calidad establece data lineage completo desde datos brutos hasta dashboards ejecutivos mediante columnas de auditoría especializadas (Error_{campo}, {ID}_Actualizado, {ID}_Correcto), mientras el gestor CLI (en python usando el modulo Click) automatiza el ciclo de vida completo desde despliegue containerizado hasta operaciones de DAGs y monitoreo de servicios.

    Métricas de impacto cuantificables reportan procesamiento de 11 datasets empresariales con +50 atributos mediante +15 scripts especializados, eliminación de 20 horas semanales de trabajo manual, identificación y corrección de 12 tipos de errores críticos con trazabilidad completa en tablas auxiliares (tbl_errores), y establecimiento de un nuevo estándar de confiabilidad para la toma de decisiones ejecutivas.    
    La plataforma proporciona capacidades de self-service para usuarios no técnicos mediante dimensiones y hechos conformados en esquema estrella con Enterprise Bus Matrix definido, mientras el sistema de comunicación garantiza resiliencia mediante patrón productor-consumer con tabla de mensajes y estados (pendiente/procesado, OK/FAIL/ALREADY DONE).

    Tecnologías: Python 3.11-3.12, Apache Airflow 2.10.3, SQL Server 2022, MySQL 8.4.3, Apache Superset 3.1.3, Docker 26.1.1, con componentes especializados de procesamiento (pandas 2.1.4, numpy 1.26.3, chardet, openpyxl), almacenamiento (modelo dimensional Kimball, SCD Tipo 2, triggers, procedimientos almacenados, tablas auxiliares), orquestación (DAGs con BranchPythonOperator, TriggerDagRunOperator, PythonOperator y BashOperator) y sistema de comunicación (Listener). 

- **Enterprise Data Factory: ETL Automatizado Y Análisis Dimensional**     
    Enfocado a empresas de distribución multicanal con graves problemas de calidad de datos que le impiden la realización de análisis confiables, creando reporting inconsistente entre áreas, con realización de procesos ETL manuales propensos a errores que consumen días de procesamiento, y falta de visibilidad unificada del negocio para la toma de decisiones estratégicas.      
    Es la versión paralela de "Plataforma de Datos Empresarial: Pipeline E2E, ETL Vectorizado, Orquestación Airflow, DW Dimensional y BI" pero utilizando otras tecnologías.   

    Se abordará una arquitectura frágil sin automatización, con fuentes de datos dispersas en formatos inconsistentes, duplicados críticos en registros maestros, falta de integridad referencial, y incapacidad para escalar procesamientos que realizan transformaciones manuales sin trazabilidad de errores que generaban desconfianza en los datos.       
    Se implementa una plataforma ETL industrializada que transforma los procesos manuales en flujos automatizados, reduciendo tiempos de procesamiento de días a minutos mediante grupos especializados en Apache NiFi con transformaciones multi-estrategia (ANSI SQL, Groovy, RecordPath y Expresiones REGEX).      
    Cada FlowFile es enriquecido con metadatos dinámicos que permiten enrutamiento automático y procesamiento contextual a través del lenguaje de expresión NiFi, permitiendo bifurcaciones condicionales y manejo granular de errores.        
    Se implementa controladores especializados para las conexiones JDBC optimizadas y la creación de esquema y serialización eficiente.      
    Los esquemas serán capas dinámica progresivas (Inicial, Intermedio, Final) que se adaptan a cada etapa de transformación manteniendo integridad de datos.     
    Cada transformación mantiene trazabilidad completa mediante columnas de error especializadas que permiten auditar el cambio de cada dato desde su origen hasta el modelo dimensional, facilitando la identificación de problemas upstream y la recuperación de falsos positivos.
    Se configura la infraestructura para procesamiento masivo sin pérdida de datos.    
    Se diseña e implementa un DW a través del modelado dimensional propuesto por Kimball con historización completa a través de SCD Tipo 2 mediante triggers automatizados y Enterprise Bus Matrix, logrando 92% de mejora en calidad de datos mediante normalización de formatos y gestión avanzada de duplicados (directos y no directos).   
    Toda esta información permite el BI self-service con Apache Superset, que ya estará configurado, con las credenciales y base de datos a consultar.   
    Sistema completamente autogestionado con gestor Bash que orquesta ciclo completo desde despliegue containerizado, la carga del template al canvas, configuración necesario para cada servicio, etc.  

    Tecnologías: Docker, Apache NiFi 1.27, SQL Server 2022, Apache Superset 3.1.3, Adminer 5.3.0, Bash 5.2.21.
    
- **Enterprise Data Warehouse: Implementación de Arquitecturas CIF, Kimball & Data Vault 2.0**      
    Enfocado para empresas que enfrentan desafíos críticos en la selección e implementación de su arquitectura de data warehouse: corporaciones que requieren una única fuente de la verdad pero no saben si invertir en un EDW normalizado, empresas en crecimiento que necesitan agilidad analítica sin comprometer escalabilidad, y organizaciones con entornos complejos que buscan máxima flexibilidad para integrar adquisiciones y cambios regulatorios.

    Se abordará la falta de criterios objetivos para seleccionar entre arquitecturas CIF, Multidimensional o Data Vault según contexto específico, el desconocimiento de trade-offs reales entre normalización, rendimiento y flexibilidad, y la dificultad para evaluar impactos en tiempo de implementación, costos de mantenimiento y complejidad técnica antes del despliegue.

    Dado estas problemáticas se implementa una plataforma comparativa que implementa tres arquitecturas completas de data warehouse sobre el mismo dataset empresarial, permitiendo evaluación real de cada enfoque:

    - Corporate Information Factory - CIF (Inmon) - Enfoque Corporativo:   
        Se diseña e implementa un EDW normalizado en 3NF/BCNF con +70 tablas que elimina 85% de redundancia a través de un modelo entidad-relación con integridad referencial estricta.   
        Se desarrollan Data Marts dependientes con modelado dimensional y estrategia SCD Tipo 2 para historización completa.    
        Ideal para corporaciones que priorizan consistencia y gobierno de datos como única fuente de la verdad.
  
    - Multidimensional (Kimball) - Enfoque Ágil:       
        Se construyen Data Marts independientes con esquemas estrella y copo de nieve optimizados para análisis.   
        Se implementa Enterprise Bus Matrix con dimensiones conformadas que permiten integración futura.   
        Enfoque Bottom-Up que reduce time-to-value de meses a semanas, perfecto para empresas medianas que buscan velocidad e insights rápidos.

    - Data Vault 2.0 - Enfoque Escalable:    
        Se implementa estructura Hubs-Links-Satellites con hash SHA256 unificado a través de +45 tablas especializadas.   
        Se modela capas RAW Vault para datos crudos y Business Vault para transformaciones con reglas de negocio.   
        Optimizado para entornos dinámicos con integraciones complejas, proporcionando trazabilidad 100% de cambios.

    Todos los DW consumiran un sistema fuente en MySQL con tablas transaccionales que simulan operaciones empresariales reales.   
    Se utilizará PostgreSQL para EDW normalizado y Data Vault, ClickHouse para Data Marts dimensionales.        
    Cada base de datos soportará la carga incremental a través de estrategía con Hash SHA256 calculado en base a sus atributos.   
    Se desplegará todos los servicios a través de docker utilizando el gestor Bash que orquesta y configura el despliegue multi-arquitectura.   

    Al final del proyecto se tendrán conocimientos de selección arquitectónica a través de la evaluación de 7 dimensiones: caso de uso, tamaño organizacional, presupuesto, equipo técnico, complejidad de fuentes, tiempo de implementación y flexibilidad requerida.   

    De esta forma se proporciona evidencia concreta y métricas reales para tomar decisiones de inversión en arquitectura de datos, demostrando capacidad para evaluar trade-offs complejos y alinear tecnología con objetivos estratégicos, reduciendo la incertidumbre en proyectos de data warehouse mediante comparativa empírica de enfoques.

    Tecnologías: Docker, MySQL 8.4.3, PostgreSQL 17.5, ClickHouse 25.6.2.5, Python, Bash 5.2.21, Adminer 5.3.0, DBeaver Cloud.   
    
- **Disponibilización De Datos - API de catálogo de contenido: EDA, canalización ETL y FastAPI con Redis**      
    Enfocado para aquellas organizaciones que manejan grandes volúmenes de datos distribuidos que enfrentan desafíos críticos en la disponibilización de información para la toma de decisiones.   
    Que pueden todavía tener procesos manuales de transformación que consumen tiempo y son propensos a errores, mientras la falta de una API unificada limita la integración con sistemas corporativos y la experiencia de usuario final.   
    La latencia en consultas impide análisis en tiempo real y reduce la capacidad de respuesta operativa, generando reporting inconsistente entre áreas y duplicación de esfuerzos en el procesamiento de datos.   
    Esta incapacidad para acceder a información confiable y actualizada impacta directamente en la ventaja competitiva y la eficiencia operacional.

    De esta forma se implementa una solución end-to-end que transforma datos crudos distribuidos en información estructurada y disponible mediante API REST de alto rendimiento con las mejores practicas.    
    La arquitectura orientada a servicios integra un pipeline ETL automatizado con Python y Pandas que procesa miles de registros aplicando reglas de calidad basadas en análisis exploratorio (EDA) comprehensivo, eliminando valores nulos, duplicados y redundancias mediante normalización de formatos y corrección de inconsistencias, logrando 85% de mejora en calidad de datos.    
    Se diseña e implementa modelo relacional avanzado en PostgreSQL con 15 tablas normalizadas que capturan relaciones complejas entre entidades sin redundancia.    
    La API FastAPI modular con +20 endpoints organizados en dominios funcionales implementa validación estricta con Pydantic, inyección de dependencias y documentación OpenAPI automática.    
    El sistema de caché Redis con políticas de expiración diferenciadas optimiza acceso a datos frecuentes, reduciendo latencia de segundos a milisegundos y mejorando rendimiento en 60% para consultas concurrentes.    
    La solución completa se containeriza con Docker y se automatiza mediante gestor Bash unificado que orquesta el ciclo completo desde transformación hasta despliegue, incluyendo sistema resiliente con reintentos automáticos y degradación elegante ante fallos de servicios dependientes.

    Tecnologías: Docker, Python 3.12, PostgreSQL 17, FastAPI, Redis, SQLAlchemy ORM, Uvicorn, Pydantic, FastAPI-Cache2, Pandas, PickleCoder, Bash 5.2

> [!TIP]   
> Si tienes alguna duda o quieres hacer networking puedes agregarme:  
> - [**Linkedin**](https://www.linkedin.com/in/matias-alvarez-g/)