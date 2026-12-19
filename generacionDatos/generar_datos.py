#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GENERADO POR IA
generar_datos.py - Genera un fichero .sql con datos aleatorios (sinteticos) para
poblar la base de datos aeropuerto_pnr (ABD 26/27, escenario PNR / LO 1/2020).

Requisitos:   pip install faker
Uso basico:   python3 generar_datos.py
              mysql -u <usuario> -p < aeropuerto_pnr.sql      (crea el esquema)
              mysql -u <usuario> -p < datos_aeropuerto.sql    (carga los datos)

Ejemplos:
    python3 generar_datos.py --vuelos 2000 --pax-medios 150 --adultos 30000
    python3 generar_datos.py --seed 7 --truncate --salida otros_datos.sql

Notas de diseno:
  * Solo los vuelos YA REALIZADOS (llegada prevista <= fecha de referencia) tienen
    pasajeros y tripulacion: segun el enunciado, los datos de viajeros llegan
    cuando el vuelo ya se ha hecho. Los vuelos futuros son solo planificacion.
  * Los vuelos futuros cubren el mes siguiente, para probar destinos_mes().
  * Se fuerzan datos para las consultas de TDBD: vuelo V3469 (con pasajeros y
    tripulacion), persona 9993333X con un vuelo Europa -> China (MAD -> PEK) y
    vuelos entre Madrid y Londres en el ultimo mes.
  * Ninguna persona viaja en dos vuelos solapados; tampoco la tripulacion.
  * Los IDs se generan de forma explicita (no hace falta LAST_INSERT_ID).
"""
import argparse
import datetime as dt
import random
import string
import sys
from collections import defaultdict
from types import SimpleNamespace as NS

try:
    from faker import Faker
except ImportError:
    sys.exit("Falta la libreria Faker. Instalala con:  pip install faker")

# ----------------------------------------------------------------------------
# Catalogos fijos
# ----------------------------------------------------------------------------
EU, AS, AF = "Europa", "Asia", "África"
AN, AS_, OC = "América del Norte", "América del Sur", "Oceanía"

PAISES = [
    ("ES", "España", EU), ("GB", "Reino Unido", EU), ("FR", "Francia", EU),
    ("DE", "Alemania", EU), ("IT", "Italia", EU), ("PT", "Portugal", EU),
    ("NL", "Países Bajos", EU), ("BE", "Bélgica", EU), ("CH", "Suiza", EU),
    ("AT", "Austria", EU), ("IE", "Irlanda", EU), ("SE", "Suecia", EU),
    ("NO", "Noruega", EU), ("DK", "Dinamarca", EU), ("FI", "Finlandia", EU),
    ("PL", "Polonia", EU), ("GR", "Grecia", EU), ("CZ", "Chequia", EU),
    ("HU", "Hungría", EU), ("RO", "Rumanía", EU),
    ("CN", "China", AS), ("JP", "Japón", AS), ("KR", "Corea del Sur", AS),
    ("IN", "India", AS), ("TH", "Tailandia", AS),
    ("AE", "Emiratos Árabes Unidos", AS), ("QA", "Catar", AS),
    ("SG", "Singapur", AS),
    ("MA", "Marruecos", AF), ("EG", "Egipto", AF), ("ZA", "Sudáfrica", AF),
    ("SN", "Senegal", AF),
    ("US", "Estados Unidos", AN), ("CA", "Canadá", AN), ("MX", "México", AN),
    ("DO", "República Dominicana", AN),
    ("BR", "Brasil", AS_), ("AR", "Argentina", AS_), ("CO", "Colombia", AS_),
    ("CL", "Chile", AS_), ("PE", "Perú", AS_),
    ("AU", "Australia", OC), ("NZ", "Nueva Zelanda", OC),
]

# (IATA, nombre, ciudad, pais). MAD, LHR y PEK van los primeros: se usan en las
# consultas de TDBD y siempre se incluyen.
AEROPUERTOS_REALES = [
    ("MAD", "Adolfo Suárez Madrid-Barajas", "Madrid", "ES"),
    ("LHR", "Londres-Heathrow", "Londres", "GB"),
    ("PEK", "Pekín-Capital", "Pekín", "CN"),
    ("BCN", "Josep Tarradellas Barcelona-El Prat", "Barcelona", "ES"),
    ("LGW", "Londres-Gatwick", "Londres", "GB"),
    ("CDG", "París-Charles de Gaulle", "París", "FR"),
    ("FRA", "Fráncfort del Meno", "Fráncfort", "DE"),
    ("AMS", "Ámsterdam-Schiphol", "Ámsterdam", "NL"),
    ("FCO", "Roma-Fiumicino", "Roma", "IT"),
    ("LIS", "Lisboa-Humberto Delgado", "Lisboa", "PT"),
    ("AGP", "Málaga-Costa del Sol", "Málaga", "ES"),
    ("VLC", "Valencia", "Valencia", "ES"),
    ("SVQ", "Sevilla", "Sevilla", "ES"),
    ("PMI", "Palma de Mallorca", "Palma", "ES"),
    ("BIO", "Bilbao", "Bilbao", "ES"),
    ("VLL", "Valladolid", "Valladolid", "ES"),
    ("LPA", "Gran Canaria", "Las Palmas", "ES"),
    ("TFS", "Tenerife Sur", "Tenerife", "ES"),
    ("ALC", "Alicante-Elche", "Alicante", "ES"),
    ("MAN", "Mánchester", "Mánchester", "GB"),
    ("EDI", "Edimburgo", "Edimburgo", "GB"),
    ("DUB", "Dublín", "Dublín", "IE"),
    ("NCE", "Niza-Costa Azul", "Niza", "FR"),
    ("MUC", "Múnich", "Múnich", "DE"),
    ("BER", "Berlín-Brandeburgo", "Berlín", "DE"),
    ("MXP", "Milán-Malpensa", "Milán", "IT"),
    ("OPO", "Oporto-Francisco Sá Carneiro", "Oporto", "PT"),
    ("BRU", "Bruselas", "Bruselas", "BE"),
    ("ZRH", "Zúrich", "Zúrich", "CH"),
    ("GVA", "Ginebra", "Ginebra", "CH"),
    ("VIE", "Viena-Schwechat", "Viena", "AT"),
    ("ARN", "Estocolmo-Arlanda", "Estocolmo", "SE"),
    ("OSL", "Oslo-Gardermoen", "Oslo", "NO"),
    ("CPH", "Copenhague-Kastrup", "Copenhague", "DK"),
    ("HEL", "Helsinki-Vantaa", "Helsinki", "FI"),
    ("WAW", "Varsovia-Chopin", "Varsovia", "PL"),
    ("ATH", "Atenas-Elefterios Venizelos", "Atenas", "GR"),
    ("PRG", "Praga-Václav Havel", "Praga", "CZ"),
    ("BUD", "Budapest-Ferenc Liszt", "Budapest", "HU"),
    ("OTP", "Bucarest-Henri Coandă", "Bucarest", "RO"),
    ("PVG", "Shanghái-Pudong", "Shanghái", "CN"),
    ("CAN", "Cantón-Baiyun", "Cantón", "CN"),
    ("CTU", "Chengdú-Shuangliu", "Chengdú", "CN"),
    ("NRT", "Tokio-Narita", "Tokio", "JP"),
    ("HND", "Tokio-Haneda", "Tokio", "JP"),
    ("KIX", "Osaka-Kansai", "Osaka", "JP"),
    ("ICN", "Seúl-Incheon", "Seúl", "KR"),
    ("DEL", "Delhi-Indira Gandhi", "Delhi", "IN"),
    ("BOM", "Bombay-Chhatrapati Shivaji", "Bombay", "IN"),
    ("BKK", "Bangkok-Suvarnabhumi", "Bangkok", "TH"),
    ("DXB", "Dubái", "Dubái", "AE"),
    ("DOH", "Doha-Hamad", "Doha", "QA"),
    ("SIN", "Singapur-Changi", "Singapur", "SG"),
    ("CMN", "Casablanca-Mohammed V", "Casablanca", "MA"),
    ("RAK", "Marrakech-Menara", "Marrakech", "MA"),
    ("CAI", "El Cairo", "El Cairo", "EG"),
    ("JNB", "Johannesburgo-O. R. Tambo", "Johannesburgo", "ZA"),
    ("DSS", "Dakar-Blaise Diagne", "Dakar", "SN"),
    ("JFK", "Nueva York-John F. Kennedy", "Nueva York", "US"),
    ("LAX", "Los Ángeles", "Los Ángeles", "US"),
    ("MIA", "Miami", "Miami", "US"),
    ("ORD", "Chicago-O'Hare", "Chicago", "US"),
    ("ATL", "Atlanta-Hartsfield-Jackson", "Atlanta", "US"),
    ("SFO", "San Francisco", "San Francisco", "US"),
    ("YYZ", "Toronto-Pearson", "Toronto", "CA"),
    ("MEX", "Ciudad de México-Benito Juárez", "Ciudad de México", "MX"),
    ("CUN", "Cancún", "Cancún", "MX"),
    ("PUJ", "Punta Cana", "Punta Cana", "DO"),
    ("GRU", "São Paulo-Guarulhos", "São Paulo", "BR"),
    ("GIG", "Río de Janeiro-Galeão", "Río de Janeiro", "BR"),
    ("EZE", "Buenos Aires-Ezeiza", "Buenos Aires", "AR"),
    ("BOG", "Bogotá-El Dorado", "Bogotá", "CO"),
    ("SCL", "Santiago de Chile", "Santiago", "CL"),
    ("LIM", "Lima-Jorge Chávez", "Lima", "PE"),
    ("SYD", "Sídney-Kingsford Smith", "Sídney", "AU"),
    ("AKL", "Auckland", "Auckland", "NZ"),
]

# (IATA, nombre). VY y CA van los primeros: se usan en vuelos forzados.
AEROLINEAS_REALES = [
    ("VY", "Vueling"), ("CA", "Air China"), ("IB", "Iberia"), ("FR", "Ryanair"),
    ("UX", "Air Europa"), ("U2", "easyJet"), ("BA", "British Airways"),
    ("LH", "Lufthansa"), ("AF", "Air France"), ("KL", "KLM"),
    ("TP", "TAP Air Portugal"), ("AZ", "ITA Airways"), ("LX", "Swiss"),
    ("OS", "Austrian Airlines"), ("SK", "SAS Scandinavian Airlines"),
    ("AY", "Finnair"), ("EI", "Aer Lingus"), ("EK", "Emirates"),
    ("QR", "Qatar Airways"), ("MU", "China Eastern"), ("CZ", "China Southern"),
    ("DL", "Delta Air Lines"), ("AA", "American Airlines"),
    ("UA", "United Airlines"), ("AC", "Air Canada"), ("LA", "LATAM Airlines"),
    ("AR", "Aerolíneas Argentinas"), ("NH", "All Nippon Airways"),
    ("JL", "Japan Airlines"), ("SQ", "Singapore Airlines"),
    ("MS", "EgyptAir"), ("AT", "Royal Air Maroc"), ("W6", "Wizz Air"),
    ("TK", "Turkish Airlines"), ("VS", "Virgin Atlantic"), ("V7", "Volotea"),
    ("BT", "airBaltic"), ("KE", "Korean Air"), ("AI", "Air India"),
]

LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"
NIVELES_VF = ["Básico", "Plata", "Oro", "Platino", None]
OBS_RESERVA = [
    "Solicita asiento junto a ventana", "Menú vegetariano solicitado",
    "Viaja con mascota en cabina", "Facturación prioritaria",
    "Cambio de fecha solicitado por el cliente", "Reserva realizada por teléfono",
]
DESC_EQUIPAJE = [
    "Maleta facturada de 23 kg", "Maleta facturada de 32 kg",
    "Mochila y maleta de cabina", "Equipaje de mano adicional",
    "Funda de instrumento musical", "Bolsa de deporte", "Carrito de bebé",
    "Tabla de surf",
]
TABLAS_ORDEN_BORRADO = [
    "menor_no_acompanado", "pasaje", "billete", "pago", "reserva_pnr",
    "viajero_frecuente", "programa_viajero_frecuente", "tripulacion_vuelo",
    "tripulante", "persona", "vuelo_codeshare", "escala", "vuelo",
    "agencia_viaje", "aerolinea", "aeropuerto", "pais",
]


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------
def q(v):
    """Formatea un valor Python como literal SQL de MySQL."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, dt.datetime):
        return "'" + v.strftime("%Y-%m-%d %H:%M:%S") + "'"
    if isinstance(v, dt.date):
        return "'" + v.strftime("%Y-%m-%d") + "'"
    s = str(v).replace("\x00", "").replace("\\", "\\\\").replace("'", "''")
    return "'" + s + "'"


class SqlWriter:
    def __init__(self, fh, batch=500):
        self.fh = fh
        self.batch = batch
        self.contador = defaultdict(int)

    def raw(self, texto):
        self.fh.write(texto)

    def insert(self, tabla, columnas, filas):
        if not filas:
            return
        self.contador[tabla] += len(filas)
        cols = ", ".join(columnas)
        self.fh.write(f"\n-- {tabla}: {len(filas)} filas\n")
        for i in range(0, len(filas), self.batch):
            trozo = filas[i:i + self.batch]
            valores = ",\n".join("(" + ", ".join(q(c) for c in f) + ")" for f in trozo)
            self.fh.write(f"INSERT INTO {tabla} ({cols}) VALUES\n{valores};\n")


def redondea5(minutos):
    return int(round(minutos / 5.0) * 5)


def doc_dni():
    n = random.randint(10_000_000, 99_999_999)
    return f"{n:08d}{LETRAS_DNI[n % 23]}"


def doc_nie():
    pref = random.choice("XYZ")
    n = random.randint(0, 9_999_999)
    num = int(str("XYZ".index(pref)) + f"{n:07d}")
    return f"{pref}{n:07d}{LETRAS_DNI[num % 23]}"


def doc_pasaporte():
    letras = "".join(random.choices(string.ascii_uppercase, k=2))
    return f"{letras}{random.randint(0, 9_999_999):07d}"


# ----------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(
        description="Genera datos aleatorios (SQL) para la base de datos aeropuerto_pnr")
    p.add_argument("--salida", default="datos_aeropuerto.sql", help="fichero .sql de salida")
    p.add_argument("--seed", type=int, default=42, help="semilla (mismos datos si es la misma)")
    p.add_argument("--fecha-ref", default=None,
                   help="fecha de referencia AAAA-MM-DD (por defecto, hoy)")
    p.add_argument("--dias-pasados", type=int, default=60, help="ventana de vuelos ya realizados")
    p.add_argument("--dias-futuros", type=int, default=65,
                   help="ventana de vuelos planificados (debe cubrir el mes siguiente)")
    p.add_argument("--vuelos", type=int, default=600, help="numero total de vuelos")
    p.add_argument("--pax-medios", type=int, default=60, help="pasajeros medios por vuelo realizado")
    p.add_argument("--adultos", type=int, default=4000, help="adultos distintos en el pool de pasajeros")
    p.add_argument("--menores", type=int, default=60, help="menores no acompanados distintos")
    p.add_argument("--aerolineas", type=int, default=50)
    p.add_argument("--aeropuertos", type=int, default=210, help="aeropuertos (destinos) en el catalogo")
    p.add_argument("--agencias", type=int, default=40)
    p.add_argument("--tripulantes-por-aerolinea", type=int, default=30)
    p.add_argument("--hub", default="MAD", help="aeropuerto propio (IATA) que gestiona la BD")
    p.add_argument("--hub-ratio", type=float, default=0.8,
                   help="fraccion de vuelos que salen o llegan al hub")
    p.add_argument("--p-vuelta", type=float, default=0.3,
                   help="probabilidad de que una reserva incluya vuelo de vuelta")
    p.add_argument("--p-menor", type=float, default=0.015,
                   help="probabilidad de que un grupo sea un menor no acompanado")
    p.add_argument("--truncate", action="store_true",
                   help="vacia todas las tablas antes de insertar (TRUNCATE)")
    return p.parse_args()


def main():
    a = parse_args()
    if a.aerolineas < 3 or a.aeropuertos < 10:
        sys.exit("Se necesitan al menos 3 aerolineas y 10 aeropuertos")
    if a.dias_pasados < 6:
        sys.exit("--dias-pasados debe ser >= 6")

    random.seed(a.seed)
    Faker.seed(a.seed)
    fake = Faker("es_ES")

    ref_date = dt.date.fromisoformat(a.fecha_ref) if a.fecha_ref else dt.date.today()
    ref = dt.datetime.combine(ref_date, dt.time(0, 0))

    # ------------------------------------------------------------- paises
    pais_cont = {iso: cont for iso, _, cont in PAISES}

    # --------------------------------------------------------- aeropuertos
    aeropuertos = [NS(iata=i, nombre=n, ciudad=c, pais=p)
                   for i, n, c, p in AEROPUERTOS_REALES[:a.aeropuertos]]
    codigos_aer = {x.iata for x in aeropuertos}
    while len(aeropuertos) < a.aeropuertos:
        iata = "".join(random.choices(string.ascii_uppercase, k=3))
        if iata in codigos_aer:
            continue
        codigos_aer.add(iata)
        ciudad = fake.city()[:80]
        aeropuertos.append(NS(iata=iata, nombre=f"Aeropuerto de {ciudad}",
                              ciudad=ciudad, pais=random.choice(PAISES)[0]))
    por_iata = {x.iata: x for x in aeropuertos}
    if a.hub not in por_iata:
        sys.exit(f"El hub {a.hub} no esta entre los aeropuertos generados")
    w_aero = [1.0 / (i + 1) ** 0.8 for i in range(len(aeropuertos))]
    otros_hub = [x for x in aeropuertos if x.iata != a.hub]
    w_otros = [1.0 / (i + 1) ** 0.8 for i in range(len(otros_hub))]

    # ---------------------------------------------------------- aerolineas
    aerolineas = []
    nombres_aer = set()
    codigos_aerl = set()
    for iata, nombre in AEROLINEAS_REALES[:a.aerolineas]:
        aerolineas.append(NS(id=len(aerolineas) + 1, iata=iata, nombre=nombre))
        nombres_aer.add(nombre)
        codigos_aerl.add(iata)
    while len(aerolineas) < a.aerolineas:
        iata = "".join(random.choices(string.ascii_uppercase, k=2))
        nombre = f"{fake.city()} {random.choice(['Air', 'Airways', 'Airlines'])}"[:100]
        if iata in codigos_aerl or nombre in nombres_aer:
            continue
        codigos_aerl.add(iata)
        nombres_aer.add(nombre)
        aerolineas.append(NS(id=len(aerolineas) + 1, iata=iata, nombre=nombre))
    aer_por_iata = {x.iata: x for x in aerolineas}
    w_aerl = [1.0 / (i + 1) ** 0.7 for i in range(len(aerolineas))]

    # ------------------------------------------------------------- agencias
    agencias = []
    for i in range(1, a.agencias + 1):
        agencias.append((
            i, (fake.company() + " Viajes")[:100],
            random.choices(["AGENCIA_VIAJES", "OPERADOR_TURISTICO"], [75, 25])[0],
            fake.address().replace("\n", ", ")[:200], fake.phone_number()[:25],
            fake.company_email()[:120]))

    # -------------------------------------------- programas viajero frecuente
    programas = [(x.id, x.id, f"{x.nombre} Club"[:100]) for x in aerolineas]

    # --------------------------------------------------------------- vuelos
    vuelos = []
    usados = set()

    def tipo_ruta(o, d):
        if o.pais == d.pais:
            return "nacional"
        return "continental" if pais_cont[o.pais] == pais_cont[d.pais] else "intercontinental"

    def crea_vuelo(aer, o, d, salida, codigo=None, dur=None, cap=None):
        tipo = tipo_ruta(o, d)
        if dur is None:
            dur = redondea5(random.randint(60, 110) if tipo == "nacional" else
                            random.randint(120, 270) if tipo == "continental" else
                            random.randint(360, 780))
        if cap is None:
            cap = random.choice([220, 300] if tipo == "intercontinental" else [100, 150, 180])
        if codigo is None:
            while True:
                codigo = f"{aer.iata}{random.randint(100, 9999)}"
                if (codigo, salida) not in usados:
                    break
        usados.add((codigo, salida))
        llegada = salida + dt.timedelta(minutes=dur)
        v = NS(id=0, codigo=codigo, aer=aer, o=o, d=d, tipo=tipo, salida=salida,
               llegada=llegada, dur=dur, cap=cap, pasado=llegada <= ref,
               npax=0, pax=set(), asientos=None, target=0)
        vuelos.append(v)
        return v

    def elige_ruta():
        if random.random() < a.hub_ratio:
            otro = random.choices(otros_hub, w_otros)[0]
            hub = por_iata[a.hub]
            return (hub, otro) if random.random() < 0.5 else (otro, hub)
        o = random.choices(aeropuertos, w_aero)[0]
        d = o
        while d is o:
            d = random.choices(aeropuertos, w_aero)[0]
        return o, d

    # Vuelos forzados para las consultas de TDBD
    forzados_pax = defaultdict(list)       # codigo vuelo -> [pid]
    f_v3469 = crea_vuelo(aer_por_iata["VY"], por_iata["MAD"], por_iata["LHR"],
                         ref - dt.timedelta(days=max(1, a.dias_pasados // 6)) + dt.timedelta(hours=9, minutes=15),
                         codigo="V3469", dur=140, cap=180)
    f_v3469.target = min(180, max(60, a.pax_medios))
    f_pek = crea_vuelo(aer_por_iata["CA"], por_iata["MAD"], por_iata["PEK"],
                       ref - dt.timedelta(days=max(2, a.dias_pasados // 3)) + dt.timedelta(hours=12, minutes=30),
                       codigo="CA0906", dur=600, cap=300)
    n_especiales = len(vuelos)

    dia0 = ref_date - dt.timedelta(days=a.dias_pasados)
    ndias = a.dias_pasados + a.dias_futuros
    for _ in range(max(0, a.vuelos - n_especiales)):
        aer = random.choices(aerolineas, w_aerl)[0]
        o, d = elige_ruta()
        dia = dia0 + dt.timedelta(days=random.randrange(ndias))
        salida = dt.datetime.combine(dia, dt.time(random.randint(6, 23), random.randrange(0, 60, 5)))
        crea_vuelo(aer, o, d, salida)

    vuelos.sort(key=lambda v: (v.salida, v.codigo))
    for i, v in enumerate(vuelos, 1):
        v.id = i
        if v.target == 0:
            base = round(a.pax_medios * random.uniform(0.5, 1.5))
            v.target = max(1, min(v.cap, base))

    # --------------------------------------------- horarios reales / escalas
    filas_vuelo, filas_escala, filas_codeshare = [], [], []
    for v in vuelos:
        s_real = l_real = None
        if v.pasado:
            retraso = random.choice([0, 0, 0, random.randint(5, 90)])
            s_real = v.salida + dt.timedelta(minutes=retraso)
            l_real = v.llegada + dt.timedelta(minutes=retraso + random.randint(-10, 20))
        filas_vuelo.append((v.id, v.codigo, v.aer.id, v.o.iata, v.d.iata,
                            v.salida, v.llegada, s_real, l_real))
        if v.dur >= 300 and random.random() < 0.12:
            fr = [0.5] if random.random() < 0.7 else [0.3, 0.65]
            candidatos = [x for x in aeropuertos if x.iata not in (v.o.iata, v.d.iata)]
            for orden, f in enumerate(fr, 1):
                lleg = v.salida + dt.timedelta(minutes=redondea5(v.dur * f))
                sal = lleg + dt.timedelta(minutes=random.choice([45, 60, 75, 90]))
                if sal < v.llegada - dt.timedelta(minutes=30):
                    filas_escala.append((v.id, orden, random.choice(candidatos).iata, lleg, sal))
        if random.random() < 0.10:
            otra = random.choice([x for x in aerolineas if x.id != v.aer.id])
            filas_codeshare.append((v.id, otra.id, f"{otra.iata}{random.randint(100, 9999)}"))

    # ------------------------------------------------------------- personas
    personas = {}          # id -> dict
    docs = {"9993333X"}

    def nueva_persona(edad_min, edad_max, nac=None):
        pid = len(personas) + 1
        sexo = random.choices(["M", "F", "X"], [48, 48, 4])[0]
        nombre = (fake.first_name_male() if sexo == "M" else
                  fake.first_name_female() if sexo == "F" else fake.first_name())
        nac = nac or (random.choice(PAISES)[0] if random.random() > 0.45 else "ES")
        while True:
            if nac == "ES":
                tipo = random.choices(["DNI", "PASAPORTE"], [90, 10])[0]
            else:
                tipo = random.choices(["PASAPORTE", "NIE", "OTRO"], [84, 15, 1])[0]
            num = (doc_dni() if tipo == "DNI" else doc_nie() if tipo == "NIE" else
                   doc_pasaporte() if tipo == "PASAPORTE" else
                   "".join(random.choices(string.ascii_uppercase + string.digits, k=9)))
            if num not in docs:
                docs.add(num)
                break
        nac_dt = ref_date - dt.timedelta(days=random.randint(edad_min * 365, edad_max * 365 + 364))
        personas[pid] = dict(
            id=pid, tipo=tipo, num=num, nombre=nombre[:60],
            apellidos=f"{fake.last_name()} {fake.last_name()}"[:100], sexo=sexo,
            nac=nac_dt, nacionalidad=nac,
            direccion=fake.address().replace("\n", ", ")[:200],
            telefono=fake.phone_number()[:25], email=fake.email()[:120])
        return pid

    # Persona de las consultas de TDBD (id 1)
    personas[1] = dict(id=1, tipo="DNI", num="9993333X", nombre="Lucía",
                       apellidos="Martín Herrero", sexo="F", nac=dt.date(1990, 5, 17),
                       nacionalidad="ES", direccion="Calle Mayor 12, 47001 Valladolid",
                       telefono="+34 600 123 456", email="lucia.martin@example.com")
    forzados_pax[f_pek.codigo].append(1)
    adultos = [1] + [nueva_persona(18, 85) for _ in range(max(0, a.adultos - 1))]
    menores = [nueva_persona(5, 17) for _ in range(a.menores)]

    # Tripulacion
    crew_pool = {}
    tripulantes = []
    for aer in aerolineas:
        ids = []
        for _ in range(a.tripulantes_por_aerolinea):
            pid = nueva_persona(22, 60)
            ids.append(pid)
            tripulantes.append((pid, aer.id))
        crew_pool[aer.id] = ids

    # ------------------------------- viajeros frecuentes (solo adultos)
    filas_vf = []
    socios = set()
    for pid in adultos:
        if random.random() < 0.15:
            for prog in random.sample(programas, random.choice([1, 1, 2])):
                while True:
                    num = f"{aerolineas[prog[1] - 1].iata}{random.randint(10**7, 10**8 - 1)}"
                    if (prog[0], num) not in socios:
                        socios.add((prog[0], num))
                        break
                filas_vf.append((pid, prog[0], num, random.choice(NIVELES_VF)))

    # ----------------------------------------------- ocupacion (anti-solape)
    ocupado = defaultdict(list)
    BUF = dt.timedelta(hours=6)

    def libre(pid, ini, fin):
        for (x, y) in ocupado[pid]:
            if ini - BUF < y and x < fin + BUF:
                return False
        return True

    # ------------------------------------------------- tripulacion por vuelo
    filas_tripvuelo = []
    for v in vuelos:
        if not v.pasado:
            continue
        pool = crew_pool[v.aer.id][:]
        random.shuffle(pool)
        roles = (["PILOTO", "COPILOTO", "JEFE_CABINA"] +
                 ["AUXILIAR_VUELO"] * random.randint(2, 5))
        for rol in roles:
            for k, pid in enumerate(pool):
                if libre(pid, v.salida, v.llegada):
                    ocupado[pid].append((v.salida, v.llegada))
                    filas_tripvuelo.append((v.id, pid, rol))
                    pool.pop(k)
                    break

    # ---------------------------------------------- reservas y pasajes
    por_ruta = defaultdict(list)             # (origen, destino) -> vuelos pasados
    for v in vuelos:
        if v.pasado:
            por_ruta[(v.o.iata, v.d.iata)].append(v)

    filas_reserva, filas_pago, filas_billete, filas_pasaje, filas_menor = [], [], [], [], []
    localizadores = set()
    cont_billete = defaultdict(int)
    id_pasaje = [0]
    ALFA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

    def nuevo_localizador():
        while True:
            loc = "".join(random.choices(ALFA, k=6))
            if loc not in localizadores:
                localizadores.add(loc)
                return loc

    def asigna_asiento(v):
        if v.asientos is None:
            filas = -(-v.cap // 6)
            v.asientos = [f"{r}{l}" for r in range(1, filas + 1) for l in "ABCDEF"]
            random.shuffle(v.asientos)
        return v.asientos.pop()

    def elige_personas(pool, n, v, excluir=()):
        elegidos = []
        intentos = 0
        while len(elegidos) < n and intentos < n * 40:
            intentos += 1
            pid = random.choice(pool)
            if pid in v.pax or pid in elegidos or pid in excluir:
                continue
            if not libre(pid, v.salida, v.llegada):
                continue
            elegidos.append(pid)
        return elegidos

    def reserva(v, pids, menor=False):
        """Crea una reserva PNR con un billete por persona sobre el vuelo v
        (y, a veces, un vuelo de vuelta)."""
        tramos = [v]
        if random.random() < a.p_vuelta:
            cands = [x for x in por_ruta[(v.d.iata, v.o.iata)]
                     if v.llegada + dt.timedelta(hours=12) < x.salida < v.salida + dt.timedelta(days=21)
                     and x.npax + len(pids) <= x.cap
                     and all(p not in x.pax and libre(p, x.salida, x.llegada) for p in pids)]
            if cands:
                tramos.append(random.choice(cands))

        primero = tramos[0]
        f_reserva = primero.salida - dt.timedelta(days=random.randint(2, 90),
                                                  minutes=random.randint(0, 1439))
        loc = nuevo_localizador()
        filas_reserva.append((
            loc, primero.aer.id,
            random.randint(1, a.agencias) if random.random() < 0.6 else None,
            f_reserva, primero.salida.date(), tramos[-1].salida.date(),
            random.choice(OBS_RESERVA) if random.random() < 0.08 else None))

        importe = 0.0
        for pid in pids:
            cont_billete[primero.aer.id] += 1
            nb = f"{primero.aer.id:03d}{cont_billete[primero.aer.id]:010d}"
            filas_billete.append((
                nb, loc, pid, f_reserva + dt.timedelta(minutes=random.randint(0, 720)),
                len(tramos) == 1,
                f"{random.choice('YMKLQ')}{random.randint(1, 9)}-EUR{random.uniform(30, 900):.2f}"))
            for orden, t in enumerate(tramos, 1):
                id_pasaje[0] += 1
                situ = random.choices(["FACTURADO", "CONFIRMADO", "ULTIMA_HORA_SIN_RESERVA"],
                                      [92, 5, 3])[0]
                asiento = None if situ == "ULTIMA_HORA_SIN_RESERVA" else asigna_asiento(t)
                bultos = random.choices([0, 1, 2, 3], [25, 45, 22, 8])[0]
                desc = (random.choice(DESC_EQUIPAJE)
                        if bultos and random.random() < 0.35 else None)
                filas_pasaje.append((id_pasaje[0], nb, t.id, orden, asiento, situ, bultos, desc))
                if menor:
                    filas_menor.append((
                        id_pasaje[0], random.choice(["Español", "Español, Inglés", "Español, Francés"]),
                        fake.name()[:150], fake.phone_number()[:150], fake.name()[:150],
                        fake.name()[:150], fake.phone_number()[:150], fake.name()[:150]))
                t.pax.add(pid)
                t.npax += 1
                ocupado[pid].append((t.salida, t.llegada))
                importe += (random.uniform(300, 1200) if t.tipo == "intercontinental" else
                            random.uniform(40, 300) if t.tipo == "continental" else
                            random.uniform(30, 150))

        titular = personas[pids[0]]
        forma = random.choices(["TARJETA", "TRANSFERENCIA", "EFECTIVO", "OTRO"], [80, 10, 5, 5])[0]
        filas_pago.append((
            loc, forma, round(importe, 2), "EUR", f_reserva,
            (fake.name() if menor else f"{titular['nombre']} {titular['apellidos']}")[:150],
            f"{random.randint(0, 9999):04d}" if forma == "TARJETA" else None,
            titular["direccion"][:250]))

    # Reservas forzadas primero: asi nadie las bloquea por solape de horarios
    for v in vuelos:
        if v.pasado:
            for pid in forzados_pax.get(v.codigo, []):
                reserva(v, [pid])

    for v in vuelos:
        if not v.pasado:
            continue
        intentos_vacios = 0
        while v.npax < v.target and v.npax < v.cap and intentos_vacios < 5:
            if menores and random.random() < a.p_menor:
                pids = elige_personas(menores, 1, v)
                es_menor = bool(pids)
            else:
                pids, es_menor = [], False
            if not pids:
                n = random.choices([1, 2, 3, 4], [50, 25, 15, 10])[0]
                n = max(1, min(n, v.target - v.npax, v.cap - v.npax))
                pids = elige_personas(adultos, n, v)
            if not pids:
                intentos_vacios += 1
                continue
            reserva(v, pids, es_menor)

    # Los pagos necesitan localizador -> id; en el esquema la PK es id_pago.
    filas_pago = [(i,) + f for i, f in enumerate(filas_pago, 1)]

    # --------------------------------------------------------- escritura
    with open(a.salida, "w", encoding="utf-8") as fh:
        w = SqlWriter(fh)
        w.raw("-- =============================================================\n"
              "-- Datos sinteticos para aeropuerto_pnr (generar_datos.py)\n"
              f"-- Semilla: {a.seed} | Fecha de referencia: {ref_date}\n"
              "-- Generado con Faker: NO contiene datos reales.\n"
              "-- =============================================================\n"
              "USE aeropuerto_pnr;\nSET NAMES utf8mb4;\n")
        if a.truncate:
            w.raw("\nSET FOREIGN_KEY_CHECKS = 0;\n")
            for t in TABLAS_ORDEN_BORRADO:
                w.raw(f"TRUNCATE TABLE {t};\n")
            w.raw("SET FOREIGN_KEY_CHECKS = 1;\n")
        w.raw("\nSTART TRANSACTION;\n")

        w.insert("pais", ["codigo_iso", "nombre", "continente"], PAISES)
        w.insert("aeropuerto", ["codigo_iata", "nombre", "ciudad", "codigo_pais"],
                 [(x.iata, x.nombre, x.ciudad, x.pais) for x in aeropuertos])
        w.insert("aerolinea", ["id_aerolinea", "codigo_iata", "nombre"],
                 [(x.id, x.iata, x.nombre) for x in aerolineas])
        w.insert("agencia_viaje",
                 ["id_agencia", "nombre", "tipo", "direccion", "telefono", "email"], agencias)
        w.insert("programa_viajero_frecuente", ["id_programa", "id_aerolinea", "nombre"], programas)
        w.insert("vuelo",
                 ["id_vuelo", "codigo_vuelo", "id_aerolinea", "id_origen", "id_destino",
                  "salida_prevista", "llegada_prevista", "salida_real", "llegada_real"],
                 filas_vuelo)
        w.insert("escala", ["id_vuelo", "orden", "codigo_aeropuerto", "llegada_prevista",
                            "salida_prevista"], filas_escala)
        w.insert("vuelo_codeshare", ["id_vuelo", "id_aerolinea", "codigo_vuelo_comercial"],
                 filas_codeshare)
        w.insert("persona",
                 ["id_persona", "tipo_documento", "num_documento", "nombre", "apellidos", "sexo",
                  "fecha_nacimiento", "nacionalidad", "direccion", "telefono", "email"],
                 [(p["id"], p["tipo"], p["num"], p["nombre"], p["apellidos"], p["sexo"], p["nac"],
                   p["nacionalidad"], p["direccion"], p["telefono"], p["email"])
                  for p in personas.values()])
        w.insert("tripulante", ["id_persona", "id_aerolinea"], tripulantes)
        w.insert("tripulacion_vuelo", ["id_vuelo", "id_persona", "funcion"], filas_tripvuelo)
        w.insert("viajero_frecuente", ["id_persona", "id_programa", "numero_socio", "nivel"], filas_vf)
        w.insert("reserva_pnr",
                 ["localizador", "id_aerolinea", "id_agencia", "fecha_reserva",
                  "fecha_viaje_inicio", "fecha_viaje_fin", "observaciones"], filas_reserva)
        w.insert("pago",
                 ["id_pago", "localizador", "forma_pago", "importe", "moneda", "fecha_pago",
                  "titular", "tarjeta_ultimos4", "direccion_facturacion"], filas_pago)
        w.insert("billete",
                 ["numero_billete", "localizador", "id_persona", "fecha_emision", "solo_ida", "atfq"],
                 filas_billete)
        w.insert("pasaje",
                 ["id_pasaje", "numero_billete", "id_vuelo", "orden_itinerario", "asiento",
                  "situacion", "num_bultos", "descripcion_equipaje"], filas_pasaje)
        w.insert("menor_no_acompanado",
                 ["id_pasaje", "idiomas", "acompanante_salida", "contacto_salida", "agente_salida",
                  "acompanante_llegada", "contacto_llegada", "agente_llegada"], filas_menor)
        w.raw("\nCOMMIT;\n")

    print(f"Fichero generado: {a.salida}")
    for t, n in w.contador.items():
        print(f"  {t:<28}{n:>9}")
    pasados = sum(1 for v in vuelos if v.pasado)
    print(f"  (vuelos realizados: {pasados}, planificados: {len(vuelos) - pasados})")


if __name__ == "__main__":
    main()
