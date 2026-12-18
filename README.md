PRÁCTICAS DE LA ASIGNATURA
ADMINISTRACIÓN DE BASES DE DATOS
GRADO EN I. INFORMÁTICA (UVA)

CURSO 26/27

# ENUNCIADO PARA LA PRÁCTICA

La práctica de la asignatura *Administración de Bases de Datos (ABD)* para el curso 26/27 se basa en el escenario planteado en la práctica de la asignatura *Tecnología y Diseño de Bases de Datos (TDBD)* del curso 25/26: Registro de Nombres de Pasajeros (PNR) de los vuelos.
Se utilizará el SGBD MySQL. Se puede reutilizar la propuesta preparada en la asignatura TDBD en el curso 25/26 para los esquemas e instancias de la base de datos. En esta práctica se realizarán las tareas de administración de la base de datos de un aeropuerto. Se puede suponer que el aeropuerto mueve un promedio de 300.000 viajeros cada mes, se puede viajar a más de 200 destinos desde él, y operan alrededor de 50 compañías aéreas.

Debe considerarse que con la base de datos interactúan al menos los siguientes conjuntos de aplicaciones:

- Una aplicación que incorpora datos de forma masiva a partir de los ficheros de carga que las compañías aéreas aportan al aeropuerto. Estos ficheros se cargan de forma regular y son de dos tipos: a) Ficheros con planificación de vuelos de cada compañía, que el aeropuerto utiliza para hacer su propia planificación en función de las necesidades de las compañías; b) Ficheros con datos de viajeros, que se reciben una vez se han realizado los vuelos (todos los viajeros que figuran asociados a un vuelo, han volado).
- Una aplicación o conjunto de aplicaciones que analiza el comportamiento (tendencia) del aeropuerto. Esta aplicación extrae a partir del conjunto de datos almacenados indicadores: sobre los destinos con más vuelos y viajeros en cada período temporal, compañías que mueven más viajeros, tiempo promedio de los vuelos, días con picos de viajeros, etc.
- Una aplicación o conjunto de aplicaciones que genera los informes (ficheros) que deben presentarse a las autoridades y se encarga de transmitirlos acorde a lo establecido en en el artículo 9 de la *Ley Orgánica 1/2020, de 16 de septiembre, sobre la utilización de los datos del Registro de Nombres de Pasajeros para la prevención, detección, investigación y enjuiciamiento de delitos de terrorismo y delitos graves* (LO 1/2020).

NOTA: Como complemento a este enunciado se adjunta el enunciado de la práctica de la asignatura TDBD del curso 20/21, incluyendo el texto de la LO 1/2020.

## ORGANIZACIÓN DE LA PRÁCTICA

La práctica consta de dos hitos, en los que se reflejarán los avances en el ciclo de vida de una base de datos.

### **HITO 1: Transacciones, plan de copias de seguridad y recuperación de la base de datos.**

**Fecha de entrega: 29 de octubre, jueves, 23:55**
**Fecha de defensa: 3 de noviembre, martes, horarios lectivos de la asignatura**

Tareas:

a) Poner en producción la base de datos propuesta en el SGBD MySQL instalado en las máquinas virtuales de la escuela.

b) Diseñar dos transacciones que accedan simultáneamente a la base de datos. Una será una versión simplificada de la aplicación que carga datos de las necesidades de las compañías aéreas para la planificación de vuelos y la segunda una versión simplificada de la aplicación que genera estadísticas. Mientras la aplicación de carga incorpora nuevos vuelos para las compañías, la aplicación que genera estadísticas calcula los destinos de cada compañía para el próximo mes. La carga se puede simular con una secuencia de inserciones. Para el cálculo de estadísticas se usará un procedimiento almacenado que tomará como parámetro el identificador de cada compañía (se invoca para cada compañía). Preparar el código SQL para cada una de ellas. Plantear una situación en la que pueda darse un interbloqueo entre estas dos transacciones y simularlo en dos escenarios distintos: 1. Aislamiento por defecto y detección de interbloqueos activa; 2. Máxima disponibilidad y detección de interbloqueos inactiva. Probarlo y explicar qué ha ocurrido en cada caso.

c) Indicar cuál es la política de bloqueos más adecuada para las transacciones asociadas a las aplicaciones que acceden a la base de datos.

d) Preparar un procedimiento almacenado o un script que simule la importación de datos asociada a la aplicación que importa los datos con las necesidades de las compañías aéreas, esto es, cargue datos en la base de datos cuando se le invoque<sup>1</sup>. El fichero se llamará datosABD.txt.

e) Decidir la política de carga de datos de la aplicación anterior: frecuencia y momento en que se hará. Preparar un script para llevar a la práctica esta política de carga de datos. ¿Qué debería bloquear esta transacción?

f) Establecer un plan de copias de seguridad y recuperación, donde se indicará como mínimo:

   a. Frecuencia de las copias completas de la base de datos, tipo de copia (lógica/física, online/offline) y momentos en que se llevará a cabo.
   b. Conveniencia de planificar copias parciales de algunos objetos de la base de datos en función de las modificaciones que llevarán a cabo las transacciones.
   c. Frecuencia de las copias incrementales y momentos en que se aplicarán.
   d. Número de copias que se almacenarán y lugar de almacenamiento.
   e. Estrategia de recuperación frente a fallos que dañen la base de datos.

g) Implementar los comandos y/o procedimientos necesarios para llevar a la práctica el plan de copias de seguridad y recuperación diseñado.

DOCUMENTACIÓN:

Se recomienda generar la siguiente documentación sobre el trabajo realizado en la práctica:

1. Informe pdf. Contendrá el informe correspondiente al HITO 1 y al HITO 2, debidamente diferenciados en dos secciones o capítulos, cuyos títulos respectivos serán:
   a. "HITO 1: Transacciones, plan de copias de seguridad y recuperación de la base de datos."
   b. "HITO 2: Plan de seguridad y protección de datos.".
2. Scripts SQL utilizados y cualquier otro instrumento que se haya programado para esta práctica.
3. Datos de acceso a la base de datos acorde a lo indicado en el apartado f) del hito 2.

### **HITO 2: Plan de seguridad y protección de datos.**

**Fecha de entrega: 10 de diciembre, jueves, 23:55**
**Fecha de defensa: 15 de diciembre, martes, horarios lectivos de la asignatura**

Tareas:

a) Decidir una política de usuarios y autenticación para los usuarios de la base de datos. Esta política debe incluir al menos: criterio de asignación de login, mecanismo de autenticación para cada usuario y, en caso de utilizar contraseñas, mecanismos del SGBD que se utilizarán para asegurar la calidad y la seguridad de las contraseñas.

b) Decidir una política de control de acceso que soporte los siguientes requisitos:

   a. Existe una aplicación que analiza el comportamiento (tendencia) del aeropuerto. Esta aplicación extrae a partir del conjunto de datos almacenados indicadores: sobre los destinos con más vuelos y viajeros en cada período temporal, compañías que mueven más viajeros, tiempo promedio de los vuelos, días con picos de viajeros, etc. Sin embargo, no debe permitir obtener listados ni datos personales que permitan identificar a los viajeros. Esta aplicación tiene sus propios usuarios, distintos de los usuarios de la base de datos, los cuales acceden a ella utilizando usuario y contraseña. Estos usuarios deben estar debidamente securizados (contraseñas robustas y protegidas). La aplicación hará uso del mismo SGBD que ya se está utilizando para guardar la información sobre sus usuarios. Se considerarán al menos dos usuarios de aplicación: administrador de aplicación y usuario que realiza consultas estadísticas. En esta práctica se deben prever los objetos de base de datos de los cuales hará uso la aplicación y cuanto pueda afectar a las bases de datos, si bien no es necesario desarrollar la aplicación.

   b. Además del usuario ABD, la base de datos tiene dos tipos de usuarios:
      i. Usuarios que pueden modificar el contenido de la base de datos, pero no están autorizados para modificar los esquemas. Pueden cargar datos de modo manual o bien a través de ficheros. También pueden realizar consultas sobre la base de datos. No pueden realizar ninguna tarea específica de los ABD (backups, etc.).
      ii. Usuarios que pueden consultar cualquier información que no sean datos personales identificativos (número de pasaporte o documento de identidad, nombre y apellidos, dirección, otros). Estos usuarios pueden hacer todo tipo de consultas sobre los restantes datos, pero no pueden modificar datos.
      iii. Usuario que utilizará la aplicación para conectarse con la base de datos.

c) Preparar un procedimiento que simule la autenticación de los usuarios de la aplicación que hace el análisis estadístico. Este procedimiento lo podrá ejecutar únicamente el usuario de base de datos asociado a la aplicación. Se supondrá que los usuarios acceden a la aplicación usando login y contraseña.

d) Diseñar una estrategia para minimizar las posibilidades de los usuarios que no pueden consultar datos personales identificativos de conseguir identificar individuos utilizando inferencia a partir de una secuencia de consultas. Para ello se pueden plantear diversas opciones: introducir "errores" que dificulten la identificación en los resultados de las consultas cuyos resultados son sospechosos de generar atributos cuasiidentificadores (por ejemplo, consultas cuyo número de resultados es inferior a dos); rastrear las acciones de estos usuarios y bloquear las consultas cuyos resultados puedan conducir a la identificación de los individuos a través de atributos cuasiidentificadores; filtrar los resultados de las consultas aplicando alguna de las políticas de control de acceso vistas en clase (RBAC, LBAC, etc.); otros.

e) Prever un usuario con capacidad para inspeccionar las bases de datos creadas para esta práctica. El usuario tendrá como login 'InspectorABD'. Este usuario se proporcionará a petición de la docente, indicando todos los datos necesarios para el acceso:

   USUARIO InspectorABD
   Login: InspectorABD
   Password: …
   Datos de conexión: (máquina, puerto y cualquier instrucción adicional que sea necesaria para completar un acceso con éxito)<sup>2</sup>.

f) Diseñar, implementar y probar sobre la base de datos de la práctica los mecanismos que soportan las políticas diseñadas en los pasos anteriores.

DOCUMENTACIÓN:

Se recomienda generar la siguiente documentación sobre el trabajo realizado en la práctica:

4. Informe pdf. Contendrá el informe correspondiente al HITO 1 y al HITO 2, debidamente diferenciados en dos secciones o capítulos, cuyos títulos respectivos serán:
   a. "HITO 1: Transacciones, plan de copias de seguridad y recuperación de la base de datos."
   b. "HITO 2: Plan de seguridad y protección de datos.".
5. Scripts SQL utilizados y cualquier otro instrumento que se haya programado para esta práctica.
6. Datos de acceso a la base de datos acorde a lo indicado en el apartado f) del hito 2.

---

<sup>1</sup> Se pueden generar datos sintéticos usando procedimientos almacenados, o recurriendo a un generador de datos como https://generatedata.com/, https://www.onlinedatagenerator.com/, o cualquier otro generador de datos para hacer tests.

<sup>2</sup> Se recomienda encarecidamente probar este usuario y las instrucciones antes de entregar el informe.
