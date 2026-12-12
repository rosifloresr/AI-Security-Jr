# Modelo de amenazas: App de notas

## 1. ¿Qué estamos construyendo?
Estamos construyendo una aplicación web de notas privadas con sistema de autenticación. Los usuarios pueden registrarse e iniciar sesión mediante un formulario para gestionar su información personal. Una vez autenticados, pueden crear, leer, buscar, editar y borrar sus propias notas, las cuales se almacenan en una base de datos respaldada por una API y un panel de administración.

## 2. Activos
| Activo | Por qué importa | Propiedad CIA más crítica |
|---|---|---|
| Notas de los usuarios | Contienen información privada y sensible que los usuarios confían a la plataforma; su exposición o alteración rompe el propósito principal de la app. | Confidencialidad (e Integridad) |
| Contraseñas y credenciales de usuario | Permiten verificar la identidad y controlar el acceso; si se filtran o roban, un atacante puede suplantar a los usuarios. | Confidencialidad (y Autenticidad) |
| Base de datos | Almacena de forma centralizada todas las cuentas, contraseñas y notas del sistema; su caída o corrupción detiene el servicio o provoca pérdida de información. | Disponibilidad e Integridad |
| API y servidor web | Procesan las peticiones y conectan al usuario con sus datos; si dejan de funcionar, los usuarios legítimos no pueden operar. | Disponibilidad |

## 3. Superficie de ataque
* **Formulario de registro y login:** Punto de entrada de credenciales donde se pueden intentar ataques de fuerza bruta o inyecciones.
* **Endpoints de gestión de notas (crear, leer, buscar, editar y borrar):** Interfaces donde se envían parámetros e identificadores (IDs) que podrían ser manipulados.
* **Base de datos:** Almacén donde impactan las consultas generadas por la aplicación (vulnerable a inyección SQL o permisos excesivos).
* **Panel de administración:** Interfaz con privilegios elevados para gestionar el sistema.
* **Dependencias de terceros:** Librerías y paquetes externos utilizados para construir la app que podrían contener vulnerabilidades conocidas.
* **Mensajes de error del sistema:** Respuestas que la app devuelve cuando ocurre un fallo y que pueden filtrar detalles internos.

## 4. Amenazas (STRIDE)
*(Nota: El riesgo se calcula combinando Probabilidad × Impacto).*

| # | Categoría | Amenaza concreta | Probabilidad (B/M/A) | Impacto (B/M/A) | Riesgo |
|---|---|---|---|---|---|
| 1 | **S** (Spoofing / Suplantación) | Un atacante inicia sesión haciéndose pasar por un usuario legítimo utilizando una contraseña robada o adivinada. | A | A | **Crítico / Alto** |
| 2 | **T** (Tampering / Alteración) | Un atacante modifica el ID de una nota en la petición HTTP para editar o borrar notas pertenecientes a otro usuario, o inyecta código SQL en los campos de texto. | M | A | **Alto** |
| 3 | **R** (Repudiation / Repudio) | Un usuario o atacante borra notas importantes y luego niega haberlo hecho porque no existe un registro de actividad asociado a su cuenta. | M | M | **Medio** |
| 4 | **I** (Information Disclosure / Fuga de información) | Un atacante lee notas privadas ajenas mediante una consulta SQL mal construida (concatenación de texto) o la app muestra un *stack trace* con datos internos ante un error. | A | A | **Crítico / Alto** |
| 5 | **D** (Denial of Service / Denegación de servicio) | Un atacante envía miles de peticiones por segundo al formulario de login o al buscador de notas, saturando y tirando el servidor. | M | A | **Alto** |
| 6 | **E** (Elevation of Privilege / Elevación de privilegios) | Un usuario normal descubre la ruta y logra acceder al panel de administración sin tener permisos asignados. | B | A | **Medio / Alto** |

## 5. Controles propuestos
| # amenaza | Control | Principio aplicado (mínimo privilegio, defensa en profundidad...) |
|---|---|---|
| 1 | Implementar políticas de contraseñas robustas, autenticación multifactor (MFA) y bloqueo temporal tras varios intentos fallidos. | **Defensa en profundidad** (múltiples barreras para proteger el acceso). |
| 2 | Validar que el usuario autenticado sea el dueño del ID de la nota antes de editar/borrar y usar consultas parametrizadas. | **Seguridad por diseño** y **Defensa en profundidad** (validar entradas y parametrizar consultas). |
| 3 | Implementar registros de auditoría (*logs*) inmutables que guarden quién realizó cada acción (creación, edición, borrado) y cuándo. | **Seguridad por diseño** (trazabilidad y no repudio pensados desde el inicio). |
| 4 | Usar consultas SQL parametrizadas, restringir permisos del usuario de BD, validar entradas y ocultar detalles técnicos (*stack traces*) en mensajes de error. | **Defensa en profundidad** (varias capas detienen la fuga) y **Mínimo privilegio** (la API solo accede a lo estrictamente necesario). |
| 5 | Configurar limitación de tasa (*rate limiting*) en los endpoints de login y búsqueda, junto con tiempos de espera (*timeouts*). | **Fallar de forma segura** y **Reducción de superficie** (limitar la exposición ante tráfico abusivo). |
| 6 | Verificar estrictamente los roles y permisos en el servidor antes de servir el panel de administración y denegar el acceso por defecto ante cualquier fallo. | **Mínimo privilegio** (cada usuario solo tiene los permisos que necesita) y **Fallar de forma segura** (si algo falla, el acceso queda cerrado). |

## 6. Reflexión
* **¿Cuál es la amenaza de mayor riesgo y por qué?**
  Las amenazas de **Fuga de información (I)** (por inyección SQL o fallos de control de acceso) y **Suplantación de identidad (S)** representan el mayor riesgo. Combinan una **probabilidad alta** (el formulario de login y los campos de texto están expuestos públicamente en la superficie de ataque) con un **impacto alto**, ya que comprometen directamente la **confidencialidad** de las notas privadas, que es el activo principal por el cual los usuarios confían en la aplicación.
* **¿Qué te costó más identificar?**
  Suele costar más identificar las amenazas de **Repudio (R)** y las fugas indirectas como los **mensajes de error (*stack traces*)**, porque al pensar en cómo funciona una app uno se enfoca primero en los ataques evidentes (robar contraseñas o tirar el servidor) y pasa por alto lo que ocurre cuando el sistema falla o cuando hay que auditar quién hizo qué después de un incidente[cite: 1].