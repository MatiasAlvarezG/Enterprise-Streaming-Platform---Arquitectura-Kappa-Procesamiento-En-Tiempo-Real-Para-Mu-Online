# Se utiliza la iamgen oficial de Python 3.12
FROM python:3.12

# Se define la ruta del contenedor
WORKDIR /mu_online

# Se copia la informacón necesaria al contenedor
COPY ./data/python/ .

# Se instala nano, less y los requerimiento del proyecto
RUN apt-get update && \
 apt-get install -y nano less && \
 apt-get clean && \
 rm -rf /var/lib/apt/lists/* && \
 pip install --no-cache-dir -r conf/requirements.txt

# Se da permisos de ejecución al entrypoint
RUN chmod +x /mu_online/conf/proyecto_matias_alvarez.sh

# Se establece el entrypoint como script a iniciar
CMD ["/mu_online/conf/proyecto_matias_alvarez.sh"]
