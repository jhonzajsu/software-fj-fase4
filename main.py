# Fase 4 - Sistema Integral de Gestion de Clientes, Servicios y Reservas
# Empresa: Software FJ
# Estudiante: Jhon
# Curso: Programacion (213023) - UNAD
#
# Simula operaciones validas e invalidas para mostrar que el programa
# sigue funcionando aunque haya errores. Todo queda en logs/software_fj.log

import registro  # para escribir en el log
from sistema import SistemaSoftwareFJ  # clase que guarda todo en listas
from servicios import formato_pesos  # para mostrar valores en pesos
from excepciones import SoftwareFJError  # clase base de los errores del sistema

# contadores para el resumen final
resultados = {"ok": 0, "error": 0}  # operaciones buenas y con error


# ejecuta una operacion y atrapa cualquier error para que el programa no se caiga
# aqui se usa try / except / else / finally
def operacion(numero, descripcion, funcion):
    print("\n[" + str(numero) + "] " + descripcion)  # se muestra que operacion va
    registro.evento("Operacion " + str(numero) + ": " + descripcion)  # se deja en el log
    try:  # se intenta la operacion
        mensaje = funcion()  # aqui se corre la operacion
    except SoftwareFJError as error:  # errores que el sistema ya conoce
        print("   ERROR (" + type(error).__name__ + "): " + str(error))  # nombre del error y mensaje
        if error.__cause__ is not None:  # si viene encadenado se muestra la causa
            print("   causa: " + type(error.__cause__).__name__ + ": " + str(error.__cause__))
        registro.error_excepcion(error)  # se guarda en el log con su causa
        resultados["error"] = resultados["error"] + 1  # un error mas
    except Exception as error:  # cualquier otro error que no se esperaba
        print("   ERROR INESPERADO (" + type(error).__name__ + "): " + str(error))  # se muestra
        registro.error_excepcion(error)  # tambien se guarda
        resultados["error"] = resultados["error"] + 1  # un error mas
    else:  # no hubo error
        print("   OK: " + mensaje)  # se muestra el resultado
        resultados["ok"] = resultados["ok"] + 1  # una operacion buena mas
    finally:  # pase lo que pase
        registro.evento("Fin de la operacion " + str(numero))  # se sigue con la siguiente


def simulacion():
    registro.limpiar_log()  # cada vez que se corre empieza un log nuevo
    registro.evento("Inicio de la simulacion de Software FJ")  # primera linea del log
    sistema = SistemaSoftwareFJ()  # sistema vacio, sin clientes ni servicios

    print("=" * 60)  # linea de adorno
    print("   SOFTWARE FJ - Clientes, servicios y reservas")  # titulo
    print("=" * 60)  # linea de adorno

    # ---------- clientes ----------
    # lambda deja pasar la operacion como funcion para que operacion() la ejecute

    # 1. cliente con todos los datos bien
    operacion(1, "Registrar cliente valido: Laura Mendez",
              lambda: sistema.registrar_cliente("Laura Mendez", "1045879632", "laura.mendez@correo.com", "3104567890").mostrar_info())

    # 2. otro cliente bien
    operacion(2, "Registrar cliente valido: Andres Pardo",
              lambda: sistema.registrar_cliente("Andres Pardo", "80654321", "andres.pardo@correo.com", "3157894561").mostrar_info())

    # 3. correo sin @ -> ClienteInvalidoError
    operacion(3, "Registrar cliente con correo sin @",
              lambda: sistema.registrar_cliente("Sofia Rojas", "52987456", "sofia.correo.com", "3001112233").mostrar_info())

    # 4. documento con letras -> ClienteInvalidoError
    operacion(4, "Registrar cliente con letras en el documento",
              lambda: sistema.registrar_cliente("Mateo Lopez", "10ABC456", "mateo@correo.com", "3012223344").mostrar_info())

    # 5. documento repetido -> ClienteInvalidoError
    operacion(5, "Registrar otra vez el documento de Laura",
              lambda: sistema.registrar_cliente("Laura M", "1045879632", "otra@correo.com", "3104567890").mostrar_info())

    # ---------- servicios ----------

    # 6. sala para 8 personas a $60.000 la hora
    operacion(6, "Crear servicio: sala de juntas",
              lambda: sistema.crear_servicio("sala", "Sala Juntas", 60000, 8).describir())

    # 7. 3 portatiles a $12.000 la hora
    operacion(7, "Crear servicio: alquiler de portatiles",
              lambda: sistema.crear_servicio("equipo", "Portatil", 12000, 3).describir())

    # 8. asesoria avanzada a $90.000 la hora
    operacion(8, "Crear servicio: asesoria en ciberseguridad",
              lambda: sistema.crear_servicio("asesoria", "Ciberseguridad", 90000, "Seguridad", "avanzado").describir())

    # 9. tarifa negativa -> ServicioInvalidoError
    operacion(9, "Crear servicio con tarifa negativa",
              lambda: sistema.crear_servicio("sala", "Sala Pequena", -20000, 4).describir())

    # 10. tipo que no existe -> ServicioInvalidoError
    operacion(10, "Crear servicio de un tipo que no existe",
              lambda: sistema.crear_servicio("transporte", "Van", 50000).describir())

    # 11. falta el nivel -> TypeError encadenado en ServicioInvalidoError
    operacion(11, "Crear asesoria sin el nivel (parametro faltante)",
              lambda: sistema.crear_servicio("asesoria", "Bases de datos", 70000, "Datos").describir())

    # ---------- reservas ----------

    # 12. reserva que sale bien de principio a fin
    def reserva_sala_ok():
        reserva = sistema.crear_reserva("1045879632", "Sala Juntas", 5, 6)  # 5 horas, 6 personas
        reserva.confirmar()  # pasa a confirmada
        reserva.procesar(19)  # con IVA del 19%
        return reserva.mostrar_info()  # texto con el costo
    operacion(12, "Reserva de sala 5 horas para 6 personas con IVA", reserva_sala_ok)

    # 13. mas personas que la capacidad -> ReservaError con causa ParametroInvalidoError
    operacion(13, "Reserva de sala para 12 personas (capacidad 8)",
              lambda: sistema.crear_reserva("80654321", "Sala Juntas", 2, 12).confirmar())

    # 14. duracion en letras -> ValueError encadenado en ParametroInvalidoError
    operacion(14, "Reserva con la duracion escrita en letras",
              lambda: sistema.crear_reserva("80654321", "Portatil", "tres", 1).confirmar())

    # 15. documento que no esta -> ClienteNoEncontradoError
    operacion(15, "Reserva de un cliente que no esta registrado",
              lambda: sistema.crear_reserva("99999999", "Portatil", 2, 1).confirmar())

    guardadas = {}  # se guarda la reserva de portatiles para usarla despues

    # 16. alquiler bien, quedan 1 de 3 portatiles
    def alquiler_ok():
        reserva = sistema.crear_reserva("80654321", "Portatil", 4, 2)  # 4 horas, 2 portatiles
        reserva.confirmar()  # aparta los 2 portatiles
        guardadas["portatiles"] = reserva  # se guarda para cancelarla despues
        return reserva.mostrar_info() + " (quedan libres: " + sistema.buscar_servicio("Portatil").describir() + ")"
    operacion(16, "Alquiler de 2 portatiles por 4 horas", alquiler_ok)

    # 17. piden 3 y queda 1 -> ServicioNoDisponibleError
    operacion(17, "Alquiler de 3 portatiles cuando solo queda 1",
              lambda: sistema.crear_reserva("1045879632", "Portatil", 2, 3).confirmar())

    # 18. se cancela el alquiler y vuelven los portatiles
    def cancelar_ok():
        guardadas["portatiles"].cancelar()  # pasa a cancelada
        return guardadas["portatiles"].mostrar_info() + " -> " + sistema.buscar_servicio("Portatil").describir()
    operacion(18, "Cancelar el alquiler de portatiles", cancelar_ok)

    # 19. procesar una cancelada -> OperacionNoPermitidaError
    operacion(19, "Procesar la reserva que ya se cancelo",
              lambda: guardadas["portatiles"].procesar())

    # 20. asesoria con impuesto y descuento
    def asesoria_ok():
        reserva = sistema.crear_reserva("1045879632", "Ciberseguridad", 3, 2)  # 3 horas, 2 personas
        reserva.confirmar()  # pasa a confirmada
        reserva.procesar(19, 10)  # IVA 19% y 10% de descuento
        return reserva.mostrar_info()  # texto con el costo
    operacion(20, "Asesoria de 3 horas con IVA y 10% de descuento", asesoria_ok)

    # 21. descuento de 150% -> CalculoInconsistenteError
    def descuento_malo():
        reserva = sistema.crear_reserva("80654321", "Ciberseguridad", 1, 1)  # 1 hora, 1 persona
        reserva.confirmar()  # pasa a confirmada
        reserva.procesar(19, 150)  # un descuento de 150% no tiene sentido
        return reserva.mostrar_info()  # no alcanza a llegar aqui
    operacion(21, "Procesar asesoria con descuento de 150%", descuento_malo)

    # 22. sala apagada -> ServicioNoDisponibleError
    def sala_fuera_de_servicio():
        sistema.buscar_servicio("Sala Juntas").cambiar_disponibilidad(False)  # se apaga la sala
        return sistema.crear_reserva("80654321", "Sala Juntas", 1, 2).mostrar_info()  # falla aqui
    operacion(22, "Reservar la sala cuando esta fuera de servicio", sala_fuera_de_servicio)

    # 23. sobrecarga: el mismo metodo con 1, 2, 3 y 4 datos
    def variantes_costo():
        asesoria = sistema.buscar_servicio("Ciberseguridad")  # se toma la asesoria creada
        texto = "2 h: " + formato_pesos(asesoria.calcular_costo(2))  # solo horas
        texto = texto + " | 2 h y 2 personas: " + formato_pesos(asesoria.calcular_costo(2, 2))  # horas y personas
        texto = texto + " | con IVA: " + formato_pesos(asesoria.calcular_costo(2, 2, 19))  # mas impuesto
        texto = texto + " | con IVA y 20% desc: " + formato_pesos(asesoria.calcular_costo(2, 2, 19, 20))  # mas descuento
        return texto  # las cuatro variantes juntas
    operacion(23, "Calcular costos de asesoria con distintos parametros", variantes_costo)

    # ---------- resumen ----------
    print("\n" + "=" * 60)  # linea de adorno
    print("RESUMEN")  # titulo
    print("Operaciones correctas: " + str(resultados["ok"]))  # cuantas salieron bien
    print("Operaciones con error controlado: " + str(resultados["error"]))  # cuantas fallaron
    print("Clientes registrados: " + str(len(sistema.clientes)))  # cuantos clientes hay
    for c in sistema.clientes:  # se muestra cada cliente
        print("   " + c.mostrar_info())
    print("Servicios en catalogo: " + str(len(sistema.servicios)))  # cuantos servicios hay
    for s in sistema.servicios:  # se muestra cada servicio
        print("   " + s.describir())  # polimorfismo: cada servicio se describe a su manera
    print("Reservas por estado: " + str(sistema.resumen_reservas()))  # conteo por estado
    for r in sistema.reservas:  # se muestra cada reserva
        print("   " + r.mostrar_info())
    print("Log guardado en: " + registro.ARCHIVO_LOG)  # donde quedo el log
    registro.evento("Fin de la simulacion: " + str(resultados["ok"]) + " correctas, " + str(resultados["error"]) + " con error")  # ultima linea del log


# el programa principal tambien va protegido, asi nunca se cierra de golpe
if __name__ == "__main__":  # solo corre si se ejecuta este archivo
    try:  # se corre toda la simulacion
        simulacion()
    except Exception as error:  # si algo grave se escapa
        print("Error grave: " + str(error))  # se avisa
        registro.error_excepcion(error)  # y se guarda en el log
