-- CONTENIDO GENERADO TOTALMENTE POR IA
-- =============================================================================
-- ADMINISTRACIÓN DE BASES DE DATOS (ABD) - UVA - CURSO 26/27
-- Script DDL de puesta en producción de la base de datos aeropuerto_pnr
-- Escenario: Registro de Nombres de Pasajeros (PNR) de los vuelos de un
--            aeropuerto (LO 1/2020, art. 5), según el enunciado de TDBD 25/26.
-- SGBD: MySQL 8.x (InnoDB)
--
-- Suposiciones del enunciado de TDBD 25/26 tenidas en cuenta:
--   1) Itinerario completo = escalas de un viaje y horario de cada una.
--   2) No se contempla el apartado k) (información PNR escindida).
--   3) Automatic Ticket Fare Quote (apartado m) = valor alfanumérico.
--   4) Equipaje (apartado o) = número de bultos + descripción en texto libre.
--   5) No se contempla el apartado r) (historial de modificaciones).
--
-- Uso:  mysql -u <usuario> -p < aeropuerto_pnr.sql
-- =============================================================================

-- Descomentar solo si se quiere recrear la base de datos desde cero
-- (BORRA TODOS LOS DATOS):
-- DROP DATABASE IF EXISTS aeropuerto_pnr;

CREATE DATABASE IF NOT EXISTS aeropuerto_pnr
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE aeropuerto_pnr;

-- =============================================================================
-- 1. CATÁLOGOS: países, aeropuertos, compañías aéreas, agencias
-- =============================================================================

CREATE TABLE pais (
    codigo_iso   CHAR(2)      NOT NULL,                 -- ISO 3166-1 alfa-2
    nombre       VARCHAR(100) NOT NULL,
    continente   ENUM('Europa','Asia','África','América del Norte',
                      'América del Sur','Oceanía','Antártida') NOT NULL,
    CONSTRAINT pk_pais        PRIMARY KEY (codigo_iso),
    CONSTRAINT uq_pais_nombre UNIQUE (nombre)
) ENGINE=InnoDB;

CREATE TABLE aeropuerto (
    codigo_iata  CHAR(3)      NOT NULL,
    nombre       VARCHAR(100) NOT NULL,
    ciudad       VARCHAR(100) NOT NULL,
    codigo_pais  CHAR(2)      NOT NULL,
    CONSTRAINT pk_aeropuerto PRIMARY KEY (codigo_iata),
    CONSTRAINT fk_aeropuerto_pais FOREIGN KEY (codigo_pais)
        REFERENCES pais (codigo_iso)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_aeropuerto_ciudad (ciudad),
    INDEX idx_aeropuerto_pais (codigo_pais)
) ENGINE=InnoDB;

CREATE TABLE aerolinea (
    id_aerolinea INT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo_iata  CHAR(2)      NOT NULL,
    nombre       VARCHAR(100) NOT NULL,
    CONSTRAINT pk_aerolinea        PRIMARY KEY (id_aerolinea),
    CONSTRAINT uq_aerolinea_iata   UNIQUE (codigo_iata),
    CONSTRAINT uq_aerolinea_nombre UNIQUE (nombre)
) ENGINE=InnoDB;

CREATE TABLE agencia_viaje (
    id_agencia   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre       VARCHAR(100) NOT NULL,
    tipo         ENUM('AGENCIA_VIAJES','OPERADOR_TURISTICO') NOT NULL,
    direccion    VARCHAR(200) NULL,
    telefono     VARCHAR(25)  NULL,
    email        VARCHAR(120) NULL,
    CONSTRAINT pk_agencia_viaje PRIMARY KEY (id_agencia),
    INDEX idx_agencia_nombre (nombre)
) ENGINE=InnoDB;

-- =============================================================================
-- 2. VUELOS: vuelos, escalas (itinerario) y códigos compartidos (apartado ñ)
-- =============================================================================

CREATE TABLE vuelo (
    id_vuelo         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo_vuelo     VARCHAR(10)  NOT NULL,              -- p. ej. V3469
    id_aerolinea     INT UNSIGNED NOT NULL,
    id_origen        CHAR(3)      NOT NULL,
    id_destino       CHAR(3)      NOT NULL,
    salida_prevista  DATETIME     NOT NULL,
    llegada_prevista DATETIME     NOT NULL,
    salida_real      DATETIME     NULL,
    llegada_real     DATETIME     NULL,
    CONSTRAINT pk_vuelo PRIMARY KEY (id_vuelo),
    CONSTRAINT uq_vuelo_codigo_salida UNIQUE (codigo_vuelo, salida_prevista),
    CONSTRAINT fk_vuelo_aerolinea FOREIGN KEY (id_aerolinea)
        REFERENCES aerolinea (id_aerolinea)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    -- Sin acciones referenciales en origen/destino: MySQL no las permite
    -- en columnas usadas en una restricción CHECK.
    CONSTRAINT fk_vuelo_origen  FOREIGN KEY (id_origen)
        REFERENCES aeropuerto (codigo_iata),
    CONSTRAINT fk_vuelo_destino FOREIGN KEY (id_destino)
        REFERENCES aeropuerto (codigo_iata),
    CONSTRAINT ck_vuelo_origen_destino CHECK (id_origen <> id_destino),
    CONSTRAINT ck_vuelo_horario_previsto CHECK (llegada_prevista > salida_prevista),
    CONSTRAINT ck_vuelo_horario_real
        CHECK (salida_real IS NULL OR llegada_real IS NULL OR llegada_real > salida_real),
    INDEX idx_vuelo_aerolinea_salida (id_aerolinea, salida_prevista),
    INDEX idx_vuelo_destino_salida   (id_destino, salida_prevista),
    INDEX idx_vuelo_origen_salida    (id_origen, salida_prevista),
    INDEX idx_vuelo_salida           (salida_prevista)
) ENGINE=InnoDB;

CREATE TABLE escala (
    id_vuelo         BIGINT UNSIGNED  NOT NULL,
    orden            TINYINT UNSIGNED NOT NULL,          -- 1, 2, 3...
    codigo_aeropuerto CHAR(3)         NOT NULL,
    llegada_prevista DATETIME         NOT NULL,
    salida_prevista  DATETIME         NOT NULL,
    CONSTRAINT pk_escala PRIMARY KEY (id_vuelo, orden),
    CONSTRAINT fk_escala_vuelo FOREIGN KEY (id_vuelo)
        REFERENCES vuelo (id_vuelo)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_escala_aeropuerto FOREIGN KEY (codigo_aeropuerto)
        REFERENCES aeropuerto (codigo_iata)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_escala_horario CHECK (salida_prevista >= llegada_prevista),
    INDEX idx_escala_aeropuerto (codigo_aeropuerto)
) ENGINE=InnoDB;

CREATE TABLE vuelo_codeshare (
    id_vuelo               BIGINT UNSIGNED NOT NULL,
    id_aerolinea           INT UNSIGNED    NOT NULL,     -- compañía que comercializa el vuelo
    codigo_vuelo_comercial VARCHAR(10)     NOT NULL,
    CONSTRAINT pk_vuelo_codeshare PRIMARY KEY (id_vuelo, id_aerolinea),
    CONSTRAINT fk_codeshare_vuelo FOREIGN KEY (id_vuelo)
        REFERENCES vuelo (id_vuelo)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_codeshare_aerolinea FOREIGN KEY (id_aerolinea)
        REFERENCES aerolinea (id_aerolinea)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- =============================================================================
-- 3. PERSONAS: datos identificativos (nombre, contacto, API), tripulación y
--    viajeros frecuentes (apartados d, e, h, q)
-- =============================================================================

CREATE TABLE persona (
    id_persona       BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    tipo_documento   ENUM('DNI','NIE','PASAPORTE','OTRO') NOT NULL,
    num_documento    VARCHAR(20)  NOT NULL,
    nombre           VARCHAR(60)  NOT NULL,
    apellidos        VARCHAR(100) NOT NULL,
    sexo             ENUM('M','F','X') NULL,
    fecha_nacimiento DATE         NULL,
    nacionalidad     CHAR(2)      NOT NULL,
    direccion        VARCHAR(200) NULL,
    telefono         VARCHAR(25)  NULL,
    email            VARCHAR(120) NULL,
    CONSTRAINT pk_persona PRIMARY KEY (id_persona),
    CONSTRAINT uq_persona_documento UNIQUE (num_documento, tipo_documento),
    CONSTRAINT fk_persona_nacionalidad FOREIGN KEY (nacionalidad)
        REFERENCES pais (codigo_iso)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_persona_apellidos_nombre (apellidos, nombre),
    INDEX idx_persona_nacionalidad (nacionalidad)
) ENGINE=InnoDB;

CREATE TABLE tripulante (
    id_persona   BIGINT UNSIGNED NOT NULL,
    id_aerolinea INT UNSIGNED    NOT NULL,
    CONSTRAINT pk_tripulante PRIMARY KEY (id_persona),
    CONSTRAINT fk_tripulante_persona FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_tripulante_aerolinea FOREIGN KEY (id_aerolinea)
        REFERENCES aerolinea (id_aerolinea)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_tripulante_aerolinea (id_aerolinea)
) ENGINE=InnoDB;

CREATE TABLE tripulacion_vuelo (
    id_vuelo    BIGINT UNSIGNED NOT NULL,
    id_persona  BIGINT UNSIGNED NOT NULL,
    funcion     ENUM('PILOTO','COPILOTO','INGENIERO_VUELO','JEFE_CABINA',
                     'AUXILIAR_VUELO','OTRO') NOT NULL,
    CONSTRAINT pk_tripulacion_vuelo PRIMARY KEY (id_vuelo, id_persona),
    CONSTRAINT fk_tripvuelo_vuelo FOREIGN KEY (id_vuelo)
        REFERENCES vuelo (id_vuelo)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_tripvuelo_tripulante FOREIGN KEY (id_persona)
        REFERENCES tripulante (id_persona)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_tripvuelo_persona (id_persona)
) ENGINE=InnoDB;

CREATE TABLE programa_viajero_frecuente (
    id_programa  INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_aerolinea INT UNSIGNED NOT NULL,
    nombre       VARCHAR(100) NOT NULL,
    CONSTRAINT pk_programa_vf PRIMARY KEY (id_programa),
    CONSTRAINT uq_programa_vf UNIQUE (id_aerolinea, nombre),
    CONSTRAINT fk_programa_vf_aerolinea FOREIGN KEY (id_aerolinea)
        REFERENCES aerolinea (id_aerolinea)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE viajero_frecuente (
    id_persona   BIGINT UNSIGNED NOT NULL,
    id_programa  INT UNSIGNED    NOT NULL,
    numero_socio VARCHAR(30)     NOT NULL,
    nivel        VARCHAR(30)     NULL,
    CONSTRAINT pk_viajero_frecuente PRIMARY KEY (id_persona, id_programa),
    CONSTRAINT uq_viajero_frecuente_socio UNIQUE (id_programa, numero_socio),
    CONSTRAINT fk_vf_persona FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_vf_programa FOREIGN KEY (id_programa)
        REFERENCES programa_viajero_frecuente (id_programa)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- =============================================================================
-- 4. RESERVA PNR: localizador, fechas, agencia, observaciones, pagos
--    (apartados a, b, c, f, i, l)
-- =============================================================================

CREATE TABLE reserva_pnr (
    localizador        VARCHAR(10)  NOT NULL,            -- a) localizador de registro PNR
    id_aerolinea       INT UNSIGNED NOT NULL,            -- compañía que crea el PNR
    id_agencia         INT UNSIGNED NULL,                -- i) agencia / operador turístico
    fecha_reserva      DATETIME     NOT NULL,            -- b) fecha de reserva
    fecha_viaje_inicio DATE         NOT NULL,            -- c) fechas de viaje previstas
    fecha_viaje_fin    DATE         NOT NULL,
    observaciones      TEXT         NULL,                -- l) observaciones generales
    CONSTRAINT pk_reserva_pnr PRIMARY KEY (localizador),
    CONSTRAINT fk_reserva_aerolinea FOREIGN KEY (id_aerolinea)
        REFERENCES aerolinea (id_aerolinea)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_reserva_agencia FOREIGN KEY (id_agencia)
        REFERENCES agencia_viaje (id_agencia)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_reserva_fechas_viaje CHECK (fecha_viaje_fin >= fecha_viaje_inicio),
    INDEX idx_reserva_aerolinea (id_aerolinea),
    INDEX idx_reserva_agencia (id_agencia),
    INDEX idx_reserva_fecha_viaje (fecha_viaje_inicio)
) ENGINE=InnoDB;

-- f) Datos de pago. Por seguridad no se almacena el número completo de la
--    tarjeta, solo sus últimos cuatro dígitos.
CREATE TABLE pago (
    id_pago               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    localizador           VARCHAR(10)   NOT NULL,
    forma_pago            ENUM('TARJETA','TRANSFERENCIA','EFECTIVO','OTRO') NOT NULL,
    importe               DECIMAL(10,2) NOT NULL,
    moneda                CHAR(3)       NOT NULL DEFAULT 'EUR',
    fecha_pago            DATETIME      NOT NULL,
    titular               VARCHAR(150)  NOT NULL,
    tarjeta_ultimos4      CHAR(4)       NULL,
    direccion_facturacion VARCHAR(250)  NOT NULL,
    CONSTRAINT pk_pago PRIMARY KEY (id_pago),
    CONSTRAINT fk_pago_reserva FOREIGN KEY (localizador)
        REFERENCES reserva_pnr (localizador)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT ck_pago_importe CHECK (importe >= 0),
    INDEX idx_pago_localizador (localizador)
) ENGINE=InnoDB;

-- =============================================================================
-- 5. BILLETES Y PASAJES: billete (m), asiento (n), situación (j), equipaje (o),
--    menores no acompañados (l), itinerario del PNR (g)
-- =============================================================================

CREATE TABLE billete (
    numero_billete VARCHAR(20)     NOT NULL,             -- m) número de billete
    localizador    VARCHAR(10)     NOT NULL,
    id_persona     BIGINT UNSIGNED NOT NULL,             -- pasajero titular del billete
    fecha_emision  DATETIME        NOT NULL,             -- m) fecha de emisión
    solo_ida       BOOLEAN         NOT NULL DEFAULT FALSE,
    atfq           VARCHAR(50)     NULL,                 -- m) Automatic Ticket Fare Quote
    CONSTRAINT pk_billete PRIMARY KEY (numero_billete),
    CONSTRAINT uq_billete_reserva_persona UNIQUE (localizador, id_persona),
    CONSTRAINT fk_billete_reserva FOREIGN KEY (localizador)
        REFERENCES reserva_pnr (localizador)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_billete_persona FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_billete_persona (id_persona)
) ENGINE=InnoDB;

-- Cada pasaje es un tramo del itinerario de un billete: el pasajero viaja en
-- un vuelo concreto (orden_itinerario indica el orden dentro del PNR).
CREATE TABLE pasaje (
    id_pasaje            BIGINT UNSIGNED  NOT NULL AUTO_INCREMENT,
    numero_billete       VARCHAR(20)      NOT NULL,
    id_vuelo             BIGINT UNSIGNED  NOT NULL,
    orden_itinerario     TINYINT UNSIGNED NOT NULL DEFAULT 1,
    asiento              VARCHAR(5)       NULL,          -- n) datos del asiento
    situacion            ENUM('CONFIRMADO','FACTURADO','NO_PRESENTADO',
                              'ULTIMA_HORA_SIN_RESERVA')
                         NOT NULL DEFAULT 'CONFIRMADO',  -- j) situación del viajero
    num_bultos           TINYINT UNSIGNED NOT NULL DEFAULT 0,   -- o) equipaje
    descripcion_equipaje VARCHAR(500)     NULL,
    CONSTRAINT pk_pasaje PRIMARY KEY (id_pasaje),
    CONSTRAINT uq_pasaje_billete_vuelo UNIQUE (numero_billete, id_vuelo),
    CONSTRAINT uq_pasaje_billete_orden UNIQUE (numero_billete, orden_itinerario),
    CONSTRAINT uq_pasaje_vuelo_asiento UNIQUE (id_vuelo, asiento),
    CONSTRAINT fk_pasaje_billete FOREIGN KEY (numero_billete)
        REFERENCES billete (numero_billete)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_pasaje_vuelo FOREIGN KEY (id_vuelo)
        REFERENCES vuelo (id_vuelo)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_pasaje_vuelo (id_vuelo)
) ENGINE=InnoDB;

-- l) Observaciones generales sobre menores de 18 años no acompañados.
--    Nombre, sexo y edad se obtienen de persona.
CREATE TABLE menor_no_acompanado (
    id_pasaje               BIGINT UNSIGNED NOT NULL,
    idiomas                 VARCHAR(100)    NULL,
    acompanante_salida      VARCHAR(150)    NULL,
    contacto_salida         VARCHAR(150)    NULL,
    agente_salida           VARCHAR(150)    NULL,
    acompanante_llegada     VARCHAR(150)    NULL,
    contacto_llegada        VARCHAR(150)    NULL,
    agente_llegada          VARCHAR(150)    NULL,
    CONSTRAINT pk_menor_no_acompanado PRIMARY KEY (id_pasaje),
    CONSTRAINT fk_menor_pasaje FOREIGN KEY (id_pasaje)
        REFERENCES pasaje (id_pasaje)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- =============================================================================
-- FIN DEL SCRIPT
-- =============================================================================
