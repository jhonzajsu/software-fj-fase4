# Clase abstracta Servicio y los tres servicios de Software FJ

from abc import abstractmethod  # para marcar los metodos que las hijas deben escribir
from entidades import Entidad   # Servicio hereda de Entidad
from excepciones import (ServicioInvalidoError, ServicioNoDisponibleError,
                         ParametroInvalidoError, CalculoInconsistenteError)  # errores que se usan aqui


# pone un valor en pesos con punto de miles, ej: 150000 -> $150.000
def formato_pesos(valor):
    return "$" + "{:,.0f}".format(valor).replace(",", ".")  # la coma de miles se cambia por punto


# revisa que un dato sea un numero entero dentro de un rango
def revisar_entero(valor, nombre, minimo, maximo):
    # bool tambien es int en python, por eso se compara el tipo exacto
    if type(valor) is not int:  # no es entero
        raise ParametroInvalidoError("El valor de '" + nombre + "' debe ser un numero entero")
    if valor < minimo or valor > maximo:  # esta fuera del rango
        raise ParametroInvalidoError("'" + nombre + "' debe estar entre " + str(minimo) + " y " + str(maximo) + ", llego " + str(valor))


# clase abstracta de los servicios, hereda de Entidad
class Servicio(Entidad):

    contador = 0  # cuenta los servicios creados para darles un codigo

    def __init__(self, nombre, tarifa_hora):  # datos comunes a todos los servicios
        Servicio.contador = Servicio.contador + 1  # un servicio mas
        super().__init__("SER-" + str(Servicio.contador))  # codigo SER-1, SER-2...
        self._nombre = nombre  # nombre del servicio
        self._tarifa_hora = tarifa_hora  # cuanto vale una hora
        self._disponible = True  # al crearlo queda disponible
        self.validar()           # valida nombre y tarifa (y lo de cada hija)

    def obtener_nombre(self):
        return self._nombre  # devuelve el nombre

    def esta_disponible(self):
        return self._disponible  # True si se puede reservar

    def cambiar_disponibilidad(self, disponible):
        self._disponible = disponible  # True lo activa, False lo saca de servicio

    # validacion comun a todos los servicios
    def validar(self):
        if self._nombre is None or str(self._nombre).strip() == "":  # sin nombre
            raise ServicioInvalidoError("El servicio necesita un nombre")
        if type(self._tarifa_hora) not in (int, float):  # la tarifa no es numero
            raise ServicioInvalidoError("La tarifa de '" + str(self._nombre) + "' debe ser un numero")
        if self._tarifa_hora <= 0:  # tarifa cero o negativa
            raise ServicioInvalidoError("La tarifa de '" + str(self._nombre) + "' debe ser mayor que cero")

    def mostrar_info(self):
        return self.describir()  # cada hijo tiene su propia descripcion

    # metodos que cada servicio sobrescribe (polimorfismo)
    @abstractmethod
    def describir(self):
        pass  # lo escribe cada hija

    @abstractmethod
    def validar_parametros(self, duracion, cantidad=1):
        pass  # lo escribe cada hija

    # sobrecarga: en python no se puede repetir el nombre de un metodo,
    # entonces impuesto y descuento tienen valor por defecto y asi
    # calcular_costo se puede llamar con 1, 2, 3 o 4 datos
    @abstractmethod
    def calcular_costo(self, duracion, cantidad=1, impuesto=0, descuento=0):
        pass  # lo escribe cada hija

    # aparta cupos del servicio cuando se confirma una reserva
    def apartar(self, cantidad):
        if not self._disponible:  # el servicio esta apagado
            raise ServicioNoDisponibleError("El servicio '" + self._nombre + "' no esta disponible")

    # devuelve los cupos cuando una reserva se cancela
    def liberar(self, cantidad):
        pass  # por defecto no hay nada que devolver

    # aplica el impuesto y el descuento al subtotal, lo usan todos los hijos
    def _aplicar_ajustes(self, subtotal, impuesto, descuento):
        if impuesto < 0 or impuesto > 100:  # porcentaje imposible
            raise CalculoInconsistenteError("El impuesto debe estar entre 0 y 100, llego " + str(impuesto))
        if descuento < 0 or descuento > 100:  # porcentaje imposible
            raise CalculoInconsistenteError("El descuento debe estar entre 0 y 100, llego " + str(descuento))
        total = subtotal - subtotal * descuento / 100  # primero se quita el descuento
        total = total + total * impuesto / 100         # despues se suma el impuesto
        if total < 0:  # un costo nunca puede quedar negativo
            raise CalculoInconsistenteError("El costo no puede ser negativo")
        return round(total)  # se redondea a pesos


# reserva de salas de reuniones
class ReservaSala(Servicio):

    def __init__(self, nombre, tarifa_hora, capacidad):  # la sala tiene capacidad
        self._capacidad = capacidad  # se guarda antes porque validar() la revisa
        super().__init__(nombre, tarifa_hora)  # lo demas lo hace Servicio

    def validar(self):
        super().validar()  # primero lo comun (nombre y tarifa)
        if type(self._capacidad) is not int or self._capacidad <= 0:  # capacidad mala
            raise ServicioInvalidoError("La capacidad de la sala debe ser un entero mayor que cero")

    def describir(self):
        return "Reserva de sala: " + self._nombre + " | " + str(self._capacidad) + " personas | " + formato_pesos(self._tarifa_hora) + " por hora"  # texto de la sala

    # duracion = horas (1 a 12), cantidad = personas que asisten
    def validar_parametros(self, duracion, cantidad=1):
        revisar_entero(duracion, "horas", 1, 12)  # maximo 12 horas
        revisar_entero(cantidad, "personas", 1, self._capacidad)  # no mas que la capacidad

    # si se reserva 4 horas o mas la sala sale 10% mas barata
    def calcular_costo(self, duracion, cantidad=1, impuesto=0, descuento=0):
        self.validar_parametros(duracion, cantidad)  # primero se revisan los datos
        subtotal = self._tarifa_hora * duracion  # tarifa por horas
        if duracion >= 4:  # paquete de 4 horas o mas
            subtotal = subtotal * 0.9  # 10% menos
        return self._aplicar_ajustes(subtotal, impuesto, descuento)  # impuesto y descuento


# alquiler de equipos (portatiles, proyectores, etc.)
class AlquilerEquipo(Servicio):

    SEGURO = 15000  # valor fijo de seguro por cada equipo

    def __init__(self, nombre, tarifa_hora, unidades):  # cuantos equipos hay
        self._unidades = unidades  # equipos que quedan para alquilar
        super().__init__(nombre, tarifa_hora)  # lo demas lo hace Servicio

    def validar(self):
        super().validar()  # primero lo comun
        if type(self._unidades) is not int or self._unidades < 0:  # unidades malas
            raise ServicioInvalidoError("Las unidades del equipo deben ser un entero de 0 en adelante")

    def describir(self):
        return "Alquiler de equipo: " + self._nombre + " | " + str(self._unidades) + " unidades libres | " + formato_pesos(self._tarifa_hora) + " por hora"  # texto del equipo

    # duracion = horas (1 a 72), cantidad = equipos que se llevan
    def validar_parametros(self, duracion, cantidad=1):
        revisar_entero(duracion, "horas", 1, 72)  # maximo 3 dias
        revisar_entero(cantidad, "equipos", 1, 50)  # maximo 50 equipos por reserva

    def calcular_costo(self, duracion, cantidad=1, impuesto=0, descuento=0):
        self.validar_parametros(duracion, cantidad)  # primero se revisan los datos
        subtotal = self._tarifa_hora * duracion * cantidad + AlquilerEquipo.SEGURO * cantidad  # horas por equipos mas seguro
        return self._aplicar_ajustes(subtotal, impuesto, descuento)  # impuesto y descuento

    # se descuentan los equipos, si no alcanzan el servicio no esta disponible
    def apartar(self, cantidad):
        super().apartar(cantidad)  # revisa que el servicio este activo
        if cantidad > self._unidades:  # no alcanzan los equipos
            raise ServicioNoDisponibleError("Solo quedan " + str(self._unidades) + " unidades de '" + self._nombre + "' y se pidieron " + str(cantidad))
        self._unidades = self._unidades - cantidad  # se restan los equipos alquilados

    def liberar(self, cantidad):
        self._unidades = self._unidades + cantidad  # vuelven los equipos


# asesorias especializadas con un consultor
class AsesoriaEspecializada(Servicio):

    NIVELES = {"basico": 1.0, "avanzado": 1.5}  # el avanzado cuesta 50% mas
    ADICIONAL = 20000  # valor por hora de cada asistente despues del primero

    def __init__(self, nombre, tarifa_hora, area, nivel):  # la asesoria tiene area y nivel
        self._area = area  # tema de la asesoria
        self._nivel = nivel  # basico o avanzado
        super().__init__(nombre, tarifa_hora)  # lo demas lo hace Servicio

    def validar(self):
        super().validar()  # primero lo comun
        if self._area is None or str(self._area).strip() == "":  # sin area
            raise ServicioInvalidoError("La asesoria necesita un area")
        if self._nivel not in AsesoriaEspecializada.NIVELES:  # nivel que no existe
            raise ServicioInvalidoError("El nivel '" + str(self._nivel) + "' no existe, debe ser basico o avanzado")

    def describir(self):
        return "Asesoria: " + self._nombre + " | area " + self._area + " | nivel " + self._nivel + " | " + formato_pesos(self._tarifa_hora) + " por hora"  # texto de la asesoria

    # duracion = horas (1 a 8), cantidad = personas en la asesoria (1 a 5)
    def validar_parametros(self, duracion, cantidad=1):
        revisar_entero(duracion, "horas", 1, 8)  # maximo una jornada
        revisar_entero(cantidad, "asistentes", 1, 5)  # maximo 5 personas

    def calcular_costo(self, duracion, cantidad=1, impuesto=0, descuento=0):
        self.validar_parametros(duracion, cantidad)  # primero se revisan los datos
        subtotal = self._tarifa_hora * duracion * AsesoriaEspecializada.NIVELES[self._nivel]  # tarifa por horas por nivel
        subtotal = subtotal + AsesoriaEspecializada.ADICIONAL * (cantidad - 1) * duracion  # asistentes extra
        return self._aplicar_ajustes(subtotal, impuesto, descuento)  # impuesto y descuento
