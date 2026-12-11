# Modelo de amenazas: App de notas (v2)

## 1. ¿Qué estamos construyendo?
Estamos construyendo una aplicación web de notas privadas con sistema de autenticación. Los **usuarios** pueden registrarse, iniciar sesión y crear, leer, buscar, editar y borrar sus propias notas a través de la interfaz y la API. Los **administradores** gestionan aspectos operativos y de cuentas mediante un panel de administración. La **API** se conecta con la base de datos y las dependencias externas para procesar las solicitudes, mientras que un **atacante** (externo o un usuario malintencionado) puede intentar leer datos ajenos, alterar registros o abusar del sistema.

## 2. Activos
| Activo | Por qué importa | Propiedad CIA más crítica |
|---|---|---|
| Notas de los usuarios | Contienen información privada y sensible confiada a la app; su exposición o alteración rompe el propósito principal del servicio. | Confidencialidad (e Integridad) |
| Contraseñas y credenciales de usuario | Permiten verificar la identidad y controlar el acceso; si se comprometen, permiten suplantar cuentas. | Confidencialidad (y Autenticidad) |
| Secretos (claves, tokens de firma, variables de entorno) | Protegen sesiones, conexiones y firmas criptográficas; si se filtran, comprometen la identidad y el acceso al sistema. | Confidencialidad |
| Logs de auditoría | Registran eventos clave y acciones para investigar incidentes y sostener el no repudio; si se alteran o pierden, se pierde trazabilidad. | Integridad (y Disponibilidad) |
| Backups | Permiten recuperar datos ante fallos graves o borrados; si fallan o se exponen, se pierde capacidad de recuperación o se filtran datos. | Disponibilidad e Integridad |
| Base de datos | Almacena de forma centralizada usuarios, credenciales y notas; su caída o corrupción afecta la operación y los datos. | Disponibilidad e Integridad |
| API y servidor web | Procesan las peticiones y conectan a los usuarios con sus datos y la base; si caen, el servicio queda inutilizable. | Disponibilidad |

## 3. Superficie de ataque
* **Formulario de registro y login:** Punto de entrada de credenciales, susceptible a fuerza bruta, enumeración de usuarios o abuso de autenticación.
* **Endpoints de gestión de notas (crear, leer, buscar, editar y borrar):** Interfaces donde se envían parámetros, IDs de recursos y contenido de notas que pueden contener entradas maliciosas o referencias a objetos de terceros.
* **Gestión de sesión / cookies:** Mecanismo que mantiene la sesión activa tras el login y puede ser robado o manipulado.
* **Panel de administración:** Interfaz con privilegios elevados para tareas administrativas.
* **Base de datos:** Almacén donde impactan las consultas generadas por la aplicación y donde residen los datos sensibles.
* **Dependencias de terceros:** Librerías y paquetes externos usados por la app que pueden tener vulnerabilidades conocidas o compromisos en la cadena de suministro.
* **Mensajes de error del sistema:** Respuestas ante fallos que pueden exponer detalles internos si no se filtran.

## 4. Amenazas (STRIDE)
*(Escala: B=1, M=2, A=3. Riesgo = Probabilidad × Impacto: Bajo [1–2], Medio [3–4], Alto [6], Crítico [9]).*

| # | Categoría | Amenaza concreta | Probabilidad (B/M/A) | Impacto (B/M/A) | Riesgo |
|---|---|---|---|---|---|
| 1 | **S** (Spoofing / Suplantación) | Un atacante inicia sesión haciéndose pasar por un usuario legítimo usando una contraseña robada o adivinada. | A | A | **Crítico (9)** |
| 2 | **S** (Spoofing / Suplantación) | Un atacante compromete una cuenta de administrador (por robo de credenciales o sesión) y suplanta un rol con altos privilegios. | B | A | **Medio (3)** |
| 3 | **T** (Tampering / Alteración) | Un atacante modifica el ID de una nota en la petición (IDOR) para editar o borrar notas de otro usuario sin autorización. | M | A | **Alto (6)** |
| 4 | **T** (Tampering / Alteración) | Un atacante inyecta código SQL en campos de entrada para alterar datos o manipular consultas en la base de datos. | M | A | **Alto (6)** |
| 5 | **R** (Repudiation / Repudio) | Un usuario borra o modifica notas importantes y niega la acción porque no hay registro de auditoría o el log fue alterado. | M | M | **Medio (4)** |
| 6 | **I** (Information Disclosure / Fuga de información) | Un atacante accede a notas privadas de otros usuarios mediante consulta maliciosa o expone un *stack trace* / secretos en errores. | A | A | **Crítico (9)** |
| 7 | **I** (Information Disclosure / Fuga de información) | Se filtra la base de datos o un backup y las contraseñas están almacenadas con hashes débiles o sin sal (*salt*), facilitando su cracking. | M | A | **Alto (6)** |
| 8 | **I** (Information Disclosure / Fuga de información) | Un usuario escribe payload de XSS almacenado en una nota y al abrirla en el navegador de otro usuario se ejecuta script y roba datos/sesión. | M | A | **Alto (6)** |
| 9 | **I** (Information Disclosure / Fuga de información) | Un atacante roba o secuestra el token/cookie de sesión de un usuario y accede a su cuenta sin conocer la contraseña. | M | A | **Alto (6)** |
| 10 | **D** (Denial of Service / Denegación de servicio) | Un atacante envía ráfagas de peticiones al login o búsqueda de notas saturando el servidor o la base de datos. | M | A | **Alto (6)** |
| 11 | **E** (Elevation of Privilege / Elevación de privilegios) | Un usuario normal accede directamente a la URL del panel de administración porque el servidor no valida correctamente el rol. | B | A | **Medio (3)** |
| 12 | **E** (Elevation of Privilege / Elevación de privilegios) | Una dependencia de terceros incluye una vulnerabilidad conocida o paquete comprometido que permite ejecutar código o escalar privilegios. | M | A | **Alto (6)** |

## 5. Controles propuestos
| # amenaza | Control | Principio aplicado |
|---|---|---|
| 1 | Exigir contraseñas robustas, aplicar límite de intentos fallidos y habilitar MFA. | **Defensa en profundidad** |
| 2 | Exigir MFA obligatorio para cuentas de administrador, monitorear accesos admin y rotar credenciales ante sospecha. | **Defensa en profundidad** y **Mínimo privilegio** |
| 3 | Validar en el backend que el `user_id` autenticado sea propietario de la nota antes de leer, editar o borrar (`403` si no lo es). | **Mínimo privilegio** y **Fallar de forma segura** (denegar por defecto) |
| 4 | Usar consultas parametrizadas / ORM seguro en todas las consultas y validar tipos/formatos de entrada. | **Defensa en profundidad** |
| 5 | Registrar eventos clave (login, creación/edición/borrado de notas) con timestamp e ID de actor, sin guardar contraseñas ni contenido sensible de notas, y proteger los logs contra escritura/borrado arbitrario. | **Seguridad por diseño** y **Defensa en profundidad** |
| 6 | Desactivar *debug/stack traces* en producción, devolver mensajes de error genéricos y mantener secretos fuera del código (variables de entorno / gestor de secretos). | **Fallar de forma segura** y **Defensa en profundidad** |
| 7 | Hashear contraseñas con algoritmos lentos y con *salt* (como Argon2 o bcrypt) y cifrar/proteger backups. | **Defensa en profundidad** |
| 8 | Escapar/sanitizar el contenido de las notas al renderizar en el frontend y aplicar Content Security Policy (CSP). | **Defensa en profundidad** |
| 9 | Usar cookies con banderas `HttpOnly`, `Secure` y `SameSite`, y expiración/rotación adecuada de tokens de sesión. | **Defensa en profundidad** y **Mínimo privilegio** |
| 10 | Aplicar *rate limiting* por IP/cuenta, *timeouts* en peticiones y consultas, y límites de tamaño de payload. | **Defensa en profundidad** y **Fallar de forma segura** |
| 11 | Verificar rol de administrador en cada endpoint/vista del panel en el servidor y denegar acceso por defecto si falta el rol o falla la verificación. | **Mínimo privilegio** y **Fallar de forma segura** |
| 12 | Fijar versiones (*lockfiles*), auditar dependencias periódicamente y actualizar paquetes vulnerables con pruebas. | **Defensa en profundidad** |

## 6. Reflexión
* **¿Cuál es la amenaza de mayor riesgo y por qué?**
  La suplantación de identidad por robo de credenciales (amenaza 1) y la fuga de información por fallos de acceso o exposición de errores/secretos (amenaza 6) tienen el puntaje más alto (9/9) porque combinan probabilidad alta y un golpe directo a la confidencialidad de las notas privadas. En la práctica, el IDOR (amenaza 3) y el XSS almacenado o robo de sesión (amenazas 8 y 9) también son críticos de vigilar porque son muy frecuentes en apps web de contenido generado por usuarios.
* **¿Qué te costó más identificar?**
  Me costó más separar mentalmente vulnerabilidades que en una app sencilla parecen "lo mismo" —como mezclar IDOR con inyección SQL, o tratar una URL como si estuviera oculta— y pensar en los activos secundarios (como logs, secretos y backups) antes de que ocurra un problema. También me resultó útil ver cómo una misma categoría o activo puede impactar en más de una propiedad de seguridad.