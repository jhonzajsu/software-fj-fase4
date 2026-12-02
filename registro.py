# Archivo de logs del sistema Software FJ
# Aqui se escriben los eventos y los errores, no se usa base de datos

import os                      # para crear la carpeta de logs
from datetime import datetime  # para poner la fecha y hora en cada linea

# carpeta y archivo donde quedan los registros (al lado de este archivo)
CARPETA_LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")  # ruta de la carpeta logs
ARCHIVO_LOG = os.path.join(CARPETA_LOGS, "software_fj.log")  # ruta del archivo de log


# escribe una linea en el log con este formato:
# 2026-11-20 10:15:30 | ERROR | mensaje
def registrar(nivel, mensaje):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # fecha y hora actual
    linea = fecha + " | " + nivel + " | " + mensaje + "\n"  # se arma la linea
    try:  # escribir un archivo puede fallar (permisos, disco lleno)
        os.makedirs(CARPETA_LOGS, exist_ok=True)  # crea la carpeta si no existe
        with open(ARCHIVO_LOG, "a", encoding="utf-8") as archivo:  # "a" agrega al final
            archivo.write(linea)  # se escribe la linea
    except OSError as error:  # OSError es el error de archivos
        # si el log falla el programa sigue, solo se avisa por pantalla
        print("No se pudo escribir en el log: " + str(error))


# atajo para guardar un evento normal
def evento(mensaje):
    registrar("INFO", mensaje)  # INFO = algo que paso bien


# atajo para guardar un error con texto libre
def error(mensaje):
    registrar("ERROR", mensaje)  # ERROR = algo que fallo


# guarda el error y tambien la causa si viene encadenado (raise ... from ...)
def error_excepcion(excepcion):
    texto = type(excepcion).__name__ + ": " + str(excepcion)  # nombre de la clase y mensaje
    if excepcion.__cause__ is not None:  # __cause__ es el error original
        texto = texto + " | causa: " + type(excepcion.__cause__).__name__ + ": " + str(excepcion.__cause__)  # se agrega la causa
    registrar("ERROR", texto)  # se escribe todo en una sola linea


# deja el log vacio al iniciar una simulacion nueva
def limpiar_log():
    try:  # igual que arriba, puede fallar
        os.makedirs(CARPETA_LOGS, exist_ok=True)  # crea la carpeta si no existe
        with open(ARCHIVO_LOG, "w", encoding="utf-8") as archivo:  # "w" borra lo anterior
            archivo.write("")  # queda el archivo vacio
    except OSError as error_archivo:  # si no se puede, se avisa y se sigue
        print("No se pudo limpiar el log: " + str(error_archivo))
