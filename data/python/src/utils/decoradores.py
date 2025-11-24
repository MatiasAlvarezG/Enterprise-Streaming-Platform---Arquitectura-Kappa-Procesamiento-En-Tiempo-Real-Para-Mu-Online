from functools import wraps

def priorizar_test(*prioridad):
    '''
    Función decoradora para ordenar los métodos de test.
    '''
    def decorator(test_method):
        test_method.order = prioridad
        return test_method
    return decorator


def log_separador(logger, ancho=60):
    '''
    Función decoradora que se encarga de crear separadores visuales para
     envolver cualquier función con logs de inicio y fin. 
    '''
    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Se verifica si el logger debe escribir algún log
            if not logger.almacenar_logs():
                return func(*args, **kwargs) 
            
            nombre = func.__name__
            logger.enviar_mensaje(nivel='info', mensaje=f"inicio [{nombre}]".center(ancho, '='), nivel_log=3) 
            logger.enviar_mensaje(nivel='info', mensaje=f'Paramertos: {kwargs}', nivel_log=3) 
            resultado = func(*args, **kwargs)
            logger.enviar_mensaje(nivel='info', mensaje=f"fin [{nombre}]".center(ancho, '='), nivel_log=3) 
            return resultado
        return wrapper
    return decorador

