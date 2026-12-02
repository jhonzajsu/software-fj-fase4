# Sistema Software FJ: guarda clientes, servicios y reservas en listas

import registro  # para escribir en el log
from entidades import Cliente  # para crear clientes
from servicios import ReservaSala, AlquilerEquipo, AsesoriaEspecializada  # los tres servicios
from reservas import Reserva  # para crear reservas
from excepciones import (ClienteInvalidoError, ClienteNoEncontradoError,
                         ServicioInvalidoError, ServicioNoDisponibleError,
                         ParametroInvalidoError)  # errores que se usan aqui


# pasa un texto a entero, si no se puede lanza un error del sistema
def convertir_entero(valor, nombre):
    if valor is None:  # no llego el dato
        raise ParametroInvalidoError("Falta el dato '" + nombre + "'")
    try:  # int() falla si el texto no es numero
        return int(valor)  # se devuelve el numero
    except (ValueError, TypeError) as error:  # el texto no es numero
        # encadenamiento: se guarda el ValueError original como causa
        raise ParametroInvalidoError("'" + nombre + "' debe ser un numero, llego '" + str(valor) + "'") from error


class SistemaSoftwareFJ:

    # tipos de servicio que se pueden crear
    TIPOS = {"sala": ReservaSala, "equipo": AlquilerEquipo, "asesoria": AsesoriaEspecializada}

    def __init__(self):
        self.clientes = []   # no hay base de datos, todo queda en listas
        self.servicios = []  # lista de servicios
        self.reservas = []   # lista de reservas

    # ---------- clientes ----------

    # se usa try / except / else
    def registrar_cliente(self, nombre, documento, correo, telefono):
        for c in self.clientes:  # no se puede repetir el documento
            if str(c.obtener_documento()) == str(documento):  # ya existe
                raise ClienteInvalidoError("Ya existe un cliente con el documento " + str(documento))
        try:  # Cliente() valida los datos al crearse
            cliente = Cliente(nombre, documento, correo, telefono)
        except ClienteInvalidoError:  # algun dato estaba mal
            registro.error("Registro de cliente rechazado: " + str(nombre))  # se deja en el log
            raise  # se vuelve a lanzar para que el main lo muestre
        else:  # el cliente quedo bien
            self.clientes.append(cliente)  # se agrega a la lista
            registro.evento("Cliente registrado: " + cliente.obtener_nombre())  # se deja en el log
            return cliente  # se devuelve el cliente creado

    def buscar_cliente(self, documento):
        for c in self.clientes:  # se recorre la lista
            if str(c.obtener_documento()) == str(documento):  # lo encontro
                return c  # se devuelve
        raise ClienteNoEncontradoError("No hay ningun cliente con el documento " + str(documento))  # no esta

    # ---------- servicios ----------

    def crear_servicio(self, tipo, *datos):  # *datos recibe los datos que lleguen
        if tipo not in SistemaSoftwareFJ.TIPOS:  # tipo que no existe
            raise ServicioInvalidoError("El tipo de servicio '" + str(tipo) + "' no existe")
        clase = SistemaSoftwareFJ.TIPOS[tipo]  # se escoge la clase segun el tipo
        try:  # se intenta crear el servicio
            servicio = clase(*datos)  # *datos pasa la lista como parametros
        except TypeError as error:  # faltan o sobran datos
            # python lanza TypeError, se convierte en error del sistema y se encadena
            raise ServicioInvalidoError("Faltan datos para crear el servicio de tipo " + tipo) from error
        self.servicios.append(servicio)  # se agrega al catalogo
        registro.evento("Servicio creado: " + servicio.describir())  # se deja en el log
        return servicio  # se devuelve el servicio creado

    def buscar_servicio(self, nombre):
        for s in self.servicios:  # se recorre el catalogo
            if s.obtener_nombre() == nombre:  # lo encontro
                return s  # se devuelve
        raise ServicioNoDisponibleError("El servicio '" + str(nombre) + "' no existe en el catalogo")  # no esta

    # ---------- reservas ----------

    def crear_reserva(self, documento, nombre_servicio, duracion, cantidad=1):
        cliente = self.buscar_cliente(documento)  # puede lanzar ClienteNoEncontradoError
        servicio = self.buscar_servicio(nombre_servicio)  # puede lanzar ServicioNoDisponibleError
        if not servicio.esta_disponible():  # el servicio esta apagado
            raise ServicioNoDisponibleError("El servicio '" + nombre_servicio + "' esta fuera de servicio")
        duracion = convertir_entero(duracion, "duracion")  # puede llegar como texto
        cantidad = convertir_entero(cantidad, "cantidad")  # igual la cantidad
        reserva = Reserva(cliente, servicio, duracion, cantidad)  # se crea pendiente
        self.reservas.append(reserva)  # se agrega a la lista
        registro.evento("Reserva " + reserva.obtener_codigo() + " creada para " + cliente.obtener_nombre())  # se deja en el log
        return reserva  # se devuelve la reserva creada

    # cuenta las reservas que hay en cada estado
    def resumen_reservas(self):
        conteo = {}  # diccionario estado -> cantidad
        for r in self.reservas:  # se recorren las reservas
            estado = r.obtener_estado()  # estado de esta reserva
            conteo[estado] = conteo.get(estado, 0) + 1  # se suma uno a ese estado
        return conteo  # se devuelve el conteo
