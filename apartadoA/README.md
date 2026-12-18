PRÁCTICAS DE LA ASIGNATURA
TECNOLOGÍA Y DISEÑO DE BASES DE DATOS
GRADO EN I.INFORMÁTICA (UVA)

CURSO 25/26

# ENUNCIADO PARA LA PRÁCTICA

El registro de los datos de pasajeros en los vuelos es objeto de una regulación que establece la obligación para los operadores aéreos de crear y transmitir convenientemente un Registro de Nombres de Pasajeros (PNR), concretando los datos que estos operadores deben registrar y cómo transmitirlos a las autoridades. Estas obligaciones, así como los datos que debe contener este registro se encuentran regulados en la *Ley Orgánica 1/2020, de 16 de septiembre, sobre la utilización de los datos del Registro de Nombres de Pasajeros para la prevención, detección, investigación y enjuiciamiento de delitos de terrorismo y delitos graves*<sup>1</sup>. En esta práctica se va a abordar el diseño y creación de una base de datos para una versión simplificada de PNR. Se utilizará como base la norma referida, aplicando las simplificaciones y suposiciones que acompañan este enunciado.

## SUPOSICIONES

Se tomará como documento de referencia la LO 1/2020, en particular su *Artículo 5. Datos del Registro de Nombres de Pasajeros (datos PNR)*. No obstante, se harán las siguientes **suposiciones**:

1) Por "Itinerario completo del viaje para el PNR específico" se entenderá las escalas de un viaje y horario de cada una de ellas.
2) No se tendrá en cuenta lo expresado en el apartado k) del artículo 5.
3) El valor del *Automatic Ticket Fare Quote* referido en el apartado m) será de tipo alfanumérico. Se simularán posibles valores.
4) La información relativa al equipaje a la cual se refiere el apartado o) se entenderá como número de bultos y una descripción en texto libre donde se podrían hacer las observaciones oportunas si fuese necesario.
5) No se tendrá en cuenta lo expresado en el apartado r).

## ORGANIZACIÓN DE LA PRÁCTICA

La práctica se organiza en dos partes, que reflejan los avances en el ciclo de vida de una base de datos.

### **HITO 1: Modelado conceptual**

Tareas:

a) Recopilar los requisitos y transacciones más importantes que deben tenerse en cuenta a la hora de crear una base de datos que permita almacenar la información de un PNR.

b) Modelar el esquema conceptual de la base de datos necesaria para satisfacer los requisitos expresados.

c) Transformar el esquema E/R obtenido a los esquemas relacionales correspondientes.

### **HITO 2: Base de datos relacional**

Tareas:

a) Definir las dependencias funcionales aplicables a los esquemas relacionales obtenidos en el hito 1 y examinar el nivel de normalización de cada uno de ellos.

b) Implementar el script SQL DDL que permita crear la base de datos relacional propuesta en el hito 1. NO obstante, debería ser posible probar la base de datos con otra instancia distinta de la utilizada para las pruebas.

c) Implementar el script SQL DML que pueble la base de datos con alguna instancia de ejemplo y que contenga las consultas necesarias para responder a tres de las transacciones propuestas en el hito 1.

d) Plantear y resolver las consultas que se proponen en el listado, utilizando la base de datos obtenida.

CONSULTAS:

1. Documento de identidad, nombre, apellidos y nacionalidad de los pasajeros del vuelo cuyo código es V3469.
2. Documento de identidad, nombre, apellidos y nacionalidad de la tripulación del vuelo cuyo código es V3469.
3. Vuelos con origen en Europa y destino China realizados por la persona con documento de identidad 9993333X.
4. Listado de viajeros (documento de identidad, nombre, apellidos, nacionalidad) que han volado entre Madrid y Londres en el último mes.
5. Listado de viajeros que en todos sus vuelos durante el último mes lo han hecho sin equipaje.

---

<sup>1</sup> En el aula virtual se puede encontrar una copia de esta norma.
