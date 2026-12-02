# Clase abstracta Entidad y clase Cliente

from abc import ABC, abstractmethod  # ABC sirve para hacer clases abstractas
from excepciones import ClienteInvalidoError  # error que se lanza si un dato esta mal


# clase abstracta: representa cualquier cosa del sistema que tenga un codigo
# no se pueden crear objetos de Entidad, solo de las clases hijas
class Entidad(ABC):

    def __init__(self, codigo):  # todas las entidades tienen un codigo
        self._codigo = codigo  # el _ indica que es un dato protegido

    def obtener_codigo(self):  # para leer el codigo desde afuera
        return self._codigo  # devuelve el codigo

    # cada clase hija tiene que decir como se muestra
    @abstractmethod
    def mostrar_info(self):
        pass  # aqui no hace nada, lo hacen las hijas

    # cada clase hija tiene que validar sus propios datos
    @abstractmethod
    def validar(self):
        pass  # aqui no hace nada, lo hacen las hijas


# cliente de la empresa, los datos personales quedan privados (con __)
class Cliente(Entidad):

    def __init__(self, nombre, documento, correo, telefono):  # datos que pide el cliente
        super().__init__("CLI-" + str(documento))  # el codigo sale del documento
        self.__nombre = nombre        # privado
        self.__documento = documento  # privado
        self.__correo = correo        # privado
        self.__telefono = telefono    # privado
        self.validar()                # si algo esta mal aqui mismo se lanza el error

    # metodos para leer los datos privados desde afuera
    def obtener_nombre(self):
        return self.__nombre  # devuelve el nombre

    def obtener_documento(self):
        return self.__documento  # devuelve el documento

    def obtener_correo(self):
        return self.__correo  # devuelve el correo

    # el correo se puede cambiar, pero se vuelve a validar
    def cambiar_correo(self, correo_nuevo):
        correo_anterior = self.__correo  # se guarda por si el nuevo esta mal
        self.__correo = correo_nuevo  # se pone el correo nuevo
        try:  # se revisa si el correo nuevo sirve
            self.validar()
        except ClienteInvalidoError:  # el correo nuevo no sirve
            self.__correo = correo_anterior  # se deja el correo que habia
            raise                            # y se vuelve a lanzar el mismo error

    def validar(self):
        # nombre: no vacio, minimo 3 letras y solo letras y espacios
        if self.__nombre is None or str(self.__nombre).strip() == "":  # nombre vacio
            raise ClienteInvalidoError("El nombre del cliente es obligatorio")
        nombre = str(self.__nombre).strip()  # se quitan espacios de los lados
        if len(nombre) < 3:  # muy corto
            raise ClienteInvalidoError("El nombre '" + nombre + "' es muy corto")
        if not nombre.replace(" ", "").isalpha():  # isalpha acepta letras con tilde
            raise ClienteInvalidoError("El nombre '" + nombre + "' solo puede tener letras")

        # documento: solo numeros y entre 6 y 10 digitos
        documento = str(self.__documento)  # se pasa a texto para revisarlo
        if not documento.isdigit():  # tiene algo que no es numero
            raise ClienteInvalidoError("El documento '" + documento + "' solo puede tener numeros")
        if len(documento) < 6 or len(documento) > 10:  # largo fuera de rango
            raise ClienteInvalidoError("El documento debe tener entre 6 y 10 digitos")

        # correo: tiene que tener una @ y un punto despues de la @
        correo = str(self.__correo)  # se pasa a texto
        if correo.count("@") != 1:  # ninguna @ o mas de una
            raise ClienteInvalidoError("El correo '" + correo + "' no es valido")
        usuario, dominio = correo.split("@")  # se parte en dos por la @
        if usuario == "" or "." not in dominio:  # nada antes de la @ o dominio sin punto
            raise ClienteInvalidoError("El correo '" + correo + "' no es valido")

        # telefono: 10 digitos (celular en Colombia)
        telefono = str(self.__telefono)  # se pasa a texto
        if not telefono.isdigit() or len(telefono) != 10:  # letras o largo distinto de 10
            raise ClienteInvalidoError("El telefono '" + telefono + "' debe tener 10 numeros")

    # en pantalla el documento sale tapado, solo los ultimos 4 numeros
    def mostrar_info(self):
        documento = str(self.__documento)  # documento como texto
        oculto = "*" * (len(documento) - 4) + documento[-4:]  # asteriscos + ultimos 4
        return "Cliente " + self.__nombre + " | doc " + oculto + " | " + self.__correo  # texto para mostrar
