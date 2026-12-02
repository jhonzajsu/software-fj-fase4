# Excepciones propias del sistema Software FJ
# Curso: Programacion (213023) - UNAD - Fase 4


# clase base: todas las excepciones del sistema heredan de esta
# asi en el main se pueden atrapar todas juntas con un solo except
class SoftwareFJError(Exception):  # hereda de Exception, la clase de errores de python

    def __init__(self, mensaje):  # recibe el texto que explica el error
        super().__init__(mensaje)  # se le pasa el mensaje a Exception
        self.mensaje = mensaje     # se guarda para mostrarlo y escribirlo en el log


# datos del cliente que no cumplen las validaciones
class ClienteInvalidoError(SoftwareFJError):
    pass  # no necesita nada nuevo, solo cambia el nombre del error


# el cliente que se busca no esta registrado
class ClienteNoEncontradoError(SoftwareFJError):
    pass  # igual que el anterior, el nombre ya dice que paso


# un servicio mal creado (tarifa negativa, tipo que no existe, etc.)
class ServicioInvalidoError(SoftwareFJError):
    pass  # se usa al crear servicios


# el servicio existe pero ahora no se puede usar
class ServicioNoDisponibleError(SoftwareFJError):
    pass  # se usa cuando no hay cupos o el servicio esta apagado


# parametros que faltan o que no tienen sentido (horas, cantidad, etc.)
class ParametroInvalidoError(SoftwareFJError):
    pass  # se usa al validar horas y cantidades


# errores al crear, confirmar o procesar una reserva
class ReservaError(SoftwareFJError):
    pass  # se usa en la clase Reserva


# acciones que no se pueden hacer, por ejemplo procesar una reserva cancelada
class OperacionNoPermitidaError(SoftwareFJError):
    pass  # se usa cuando el estado de la reserva no deja hacer la accion


# cuando un calculo da un valor que no tiene sentido (costo negativo, etc.)
class CalculoInconsistenteError(SoftwareFJError):
    pass  # se usa al calcular costos con impuesto y descuento
