# Software FJ: gestión de clientes, servicios y reservas

Proyecto de la Fase 4 (Prácticas simuladas) del curso Programación (213023) de la UNAD. Es un sistema orientado a objetos, sin base de datos, para la empresa Software FJ. Maneja tres servicios: reserva de salas, alquiler de equipos y asesorías especializadas. Los errores se controlan con excepciones propias y todo queda registrado en un archivo de logs.

## Cómo se ejecuta

Requiere Python 3.8 o superior y no usa librerías externas.

```
python main.py
```

El programa simula 23 operaciones: registros válidos e inválidos de clientes, servicios bien y mal creados, y reservas que se completan o fallan. Al final muestra un resumen. El log queda en `logs/software_fj.log`.

## Archivos

| Archivo | Contenido |
|---|---|
| `excepciones.py` | `SoftwareFJError` y las excepciones que heredan de ella |
| `registro.py` | Escritura del archivo de logs (eventos y errores) |
| `entidades.py` | Clase abstracta `Entidad` y clase `Cliente` con sus validaciones |
| `servicios.py` | Clase abstracta `Servicio` y sus hijas `ReservaSala`, `AlquilerEquipo` y `AsesoriaEspecializada` |
| `reservas.py` | Clase `Reserva` con confirmar, cancelar y procesar |
| `sistema.py` | `SistemaSoftwareFJ`, que guarda clientes, servicios y reservas en listas |
| `main.py` | Simulación de las operaciones y resumen final |

## Qué se aplicó

- Abstracción: `Entidad` y `Servicio` heredan de `ABC` y tienen métodos abstractos.
- Herencia y polimorfismo: cada servicio sobrescribe `describir()`, `validar_parametros()` y `calcular_costo()`.
- Encapsulación: los datos personales del cliente son atributos privados (`__nombre`, `__documento`...) y se leen con métodos `obtener_...`.
- Sobrecarga: `calcular_costo(duracion, cantidad=1, impuesto=0, descuento=0)` se puede llamar con uno, dos, tres o cuatro datos.
- Excepciones: `try/except`, `try/except/else` (`Reserva.confirmar`, `registrar_cliente`), `try/except/else/finally` (`Reserva.procesar`, `operacion` en `main.py`) y encadenamiento con `raise ... from ...`.

## Autor

Jhon Salazar, Estudiante 213023_354. Trabajo desarrollado de forma individual.
