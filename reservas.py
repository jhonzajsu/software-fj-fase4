# Clase Reserva: une un cliente, un servicio, la duracion y el estado

import registro  # para escribir en el log
from entidades import Entidad, Cliente  # Reserva hereda de Entidad y usa Cliente
from servicios import Servicio, formato_pesos  # para revisar el servicio y mostrar pesos
from excepciones import (ReservaError, OperacionNoPermitidaError,
                         ParametroInvalidoError, CalculoInconsistenteError)  # errores que se usan aqui


class Reserva(Entidad):

    contador = 0  # para numerar las reservas

    # estados por los que pasa una reserva
    PENDIENTE = "pendiente"    # recien creada
    CONFIRMADA = "confirmada"  # datos revisados y cupo apartado
    PROCESADA = "procesada"    # ya se calculo y cobro
    CANCELADA = "cancelada"    # se anulo

    def __init__(self, cliente, servicio, duracion, cantidad=1):  # datos de la reserva
        Reserva.contador = Reserva.contador + 1  # una reserva mas
        super().__init__("RES-" + str(Reserva.contador))  # codigo RES-1, RES-2...
        self._cliente = cliente  # quien reserva
        self._servicio = servicio  # que servicio
        self._duracion = duracion  # cuantas horas
        self._cantidad = cantidad  # personas o equipos
        self._estado = Reserva.PENDIENTE  # toda reserva empieza pendiente
        self._costo = 0                   # el costo se calcula al procesar
        self.validar()  # revisa cliente y servicio

    def obtener_estado(self):
        return self._estado  # devuelve el estado actual

    def obtener_costo(self):
        return self._costo  # devuelve el costo (0 si no se ha procesado)

    # revisa que la reserva tenga un cliente y un servicio de verdad
    def validar(self):
        if not isinstance(self._cliente, Cliente):  # no es un objeto Cliente
            raise ReservaError("La reserva necesita un cliente valido")
        if not isinstance(self._servicio, Servicio):  # no es un objeto Servicio
            raise ReservaError("La reserva necesita un servicio valido")

    def mostrar_info(self):
        texto = self._codigo + " | " + self._cliente.obtener_nombre() + " | " + self._servicio.obtener_nombre()  # codigo, cliente y servicio
        texto = texto + " | " + str(self._duracion) + " h | " + self._estado  # horas y estado
        if self._estado == Reserva.PROCESADA:  # solo si ya se cobro
            texto = texto + " | " + formato_pesos(self._costo)  # se muestra el costo
        return texto  # texto completo

    # confirmar: valida los datos y aparta el servicio
    # aqui se usa try / except / else
    def confirmar(self):
        if self._estado != Reserva.PENDIENTE:  # solo se confirman las pendientes
            raise OperacionNoPermitidaError("La reserva " + self._codigo + " esta " + self._estado + " y no se puede confirmar")
        try:  # se revisan horas y cantidad segun el servicio
            self._servicio.validar_parametros(self._duracion, self._cantidad)
        except ParametroInvalidoError as error:  # algun dato esta mal
            # encadenamiento: el error de parametros queda como causa del error de reserva
            raise ReservaError("No se pudo confirmar la reserva " + self._codigo) from error
        else:
            # el else solo corre si el try no tuvo errores
            self._servicio.apartar(self._cantidad)  # puede lanzar ServicioNoDisponibleError
            self._estado = Reserva.CONFIRMADA  # queda confirmada
            registro.evento("Reserva " + self._codigo + " confirmada")  # se deja en el log

    # cancelar: solo si todavia no se ha procesado
    def cancelar(self):
        if self._estado == Reserva.PROCESADA or self._estado == Reserva.CANCELADA:  # ya no se puede
            raise OperacionNoPermitidaError("La reserva " + self._codigo + " ya esta " + self._estado + " y no se puede cancelar")
        if self._estado == Reserva.CONFIRMADA:  # si tenia cupo apartado
            self._servicio.liberar(self._cantidad)  # se devuelven los cupos
        self._estado = Reserva.CANCELADA  # queda cancelada
        registro.evento("Reserva " + self._codigo + " cancelada")  # se deja en el log

    # procesar: calcula el costo final y cierra la reserva
    # aqui se usa try / except / else / finally
    def procesar(self, impuesto=0, descuento=0):
        if self._estado != Reserva.CONFIRMADA:  # solo se procesan las confirmadas
            raise OperacionNoPermitidaError("La reserva " + self._codigo + " esta " + self._estado + ", solo se procesan reservas confirmadas")
        try:  # cada servicio calcula su costo a su manera (polimorfismo)
            costo = self._servicio.calcular_costo(self._duracion, self._cantidad, impuesto, descuento)
        except CalculoInconsistenteError:  # ya es un error del sistema
            raise  # se deja pasar igual
        except (TypeError, ZeroDivisionError) as error:  # errores de python en el calculo
            # un error de python se convierte en uno del sistema y se encadena
            raise CalculoInconsistenteError("Fallo el calculo de la reserva " + self._codigo) from error
        else:
            self._costo = costo  # se guarda el costo
            self._estado = Reserva.PROCESADA  # queda procesada
            registro.evento("Reserva " + self._codigo + " procesada por " + formato_pesos(costo))  # se deja en el log
        finally:
            # el finally corre siempre, salga bien o mal
            registro.evento("Intento de procesar la reserva " + self._codigo + " (impuesto " + str(impuesto) + "%, descuento " + str(descuento) + "%)")
