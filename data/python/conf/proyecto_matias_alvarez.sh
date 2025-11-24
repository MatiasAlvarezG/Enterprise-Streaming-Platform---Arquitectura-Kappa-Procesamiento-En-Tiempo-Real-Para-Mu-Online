#!/bin/bash
# proyecto_matias_alvarez.sh

# Script utilizado como entrypoint para iniciar el consumidor al momento de iniciar el contenedor.   
# Recuerde que también lo puede iniciar a través del gestor.  

_verificar_script_ejecutandose(){
  # ARG $SCRIPT
  local SCRIPT=$1

  if pgrep -f "$SCRIPT" > /dev/null 2>&1; then
    echo "0"  # Está ejecutándose
  else 
    echo "1"  # No está ejecutándose
  fi
}

# Se inicia el Consumer si el mismo no esta iniciado
if [[ $(_verificar_script_ejecutandose "python src/Consumer/consumer.py") == "1" ]]; then
  echo "INFO ::: Iniciando Consumer..."
  # Se inicia en segundo plano
  python src/Consumer/consumer.py &
fi

# Se mantiene el contenedor en ejecución
tail -f /dev/null