#####################################################################
## Error pensado para fallos en objeto Cuenta y Personaje
#####################################################################

class CreateAccountError(Exception):
    '''Clase de error para la creación de Cuenta.'''
    def __init__(self, msg):
       super().__init__(msg)


class CreateCharacterError(Exception):
    '''Clase de error para la creación de Personaje.'''
    def __init__(self, msg):
       super().__init__(msg)


class AddCharacterError(Exception):
    '''Clase de error para fallas al 
       agregado de Personaje en Cuenta.'''
    def __init__(self, msg):
       super().__init__(msg)


class ObjectNotFoundError(Exception):
    '''Clase de error cuando no se encontró el objeto.'''
    def __init__(self, msg):
       super().__init__(msg)


class NotEnoughDataError(Exception):
    '''Clase de error cuando no se puede obtener 
       la respuesta con los datos propuesto.'''
    def __init__(self, msg):
       super().__init__(msg)


class InvalidObjectError(Exception):
    '''Clase de error cuando el objeto propuesto es 
       inválido para el caso de uso solicitado.'''
    def __init__(self, msg):
       super().__init__(msg)


class InvalidIdError(Exception):
    '''Clase de error para id inválido.'''
    def __init__(self, msg):
       super().__init__(msg)


class InvalidCreateObject(Exception):
    def __init__(self, msg):
       super().__init__(msg)
       

#####################################################################


#####################################################################
## Error pensado para fallos en la base de datos
#####################################################################
class DataBaseError(Exception):
    '''Clase de Error para casos de la base de datos'''
    def __init__(self, msg):
       super().__init__(msg)


class UpdateObjectError(Exception):
    '''Clase de error para fallos en 
       actualización en la base de datos.'''
    def __init__(self, msg):
        super().__init__(msg)


class PreviouslyCreatedObjectError(Exception):
    '''Clase de error para casos donde ya existe un registro.'''
    def __init__(self, msg):
        super().__init__(msg)


class QueryResponseEmptyError(Exception):
    '''Clase de error para Query Vacia.'''
    def __init__(self, msg):
        super().__init__(msg)


class ObjectNotCreatedError(Exception):
    '''
    Clase de Error para casos donde no se obtuvo 
    un objeto de la base de datos porque 
    la misma no existe.
    '''
    def __init__(self, msg):
       super().__init__(msg)


class TableNotCreatedError(Exception):
    '''
    Clase de error para tablas no creadas.
    '''
    def __init__(self, msg):
       super().__init__(msg)


class ObjectInconsistentWithDataBaseInformationError(Exception):
    '''
    Clase de error para casos donde se tiene un objeto
    incoherente con la información en la base de datos.
    '''
    def __init__(self, msg):
       super().__init__(msg)

#####################################################################


#####################################################################
## Error pensado en fallos de ResponseTypes
#####################################################################

class ResponseError(Exception):
    '''Clase de error relacionado a un Response.'''
    def __init__(self, msg):
       super().__init__(msg)

#####################################################################


#####################################################################
## Error pensado para fallos de ServerManager
#####################################################################

class AddCacheServerManagerError(Exception):
    '''Clase de error cuando se intenta agregar un objeto al cache.'''
    def __init__(self, msg):
       super().__init__(msg)

class GetCacheServerManagerError(Exception):
    '''Clase de error al intentar obtener un objeto del cache.'''
    def __init__(self, msg):
       super().__init__(msg)

class DeleteCacheServerManagerError(Exception):
    '''Clase de error cuando no se puede eliminar un objeto del cache.'''
    def __init__(self, msg):
       super().__init__(msg)

#####################################################################




