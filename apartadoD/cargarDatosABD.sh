#!/bin/bash
SECURE_DIR="/var/lib/mysql-files/"
NOMBRE_FICHERO="datosABD.txt"
NOMBRE_DB="aeropuerto_pnr"

sudo mv "$HOME/$NOMBRE_FICHERO" "$SECURE_DIR$NOMBRE_FICHERO";
sudo chown mysql:mysql "$SECURE_DIR$NOMBRE_FICHERO"
sudo chmod 640 "$SECURE_DIR$NOMBRE_FICHERO"
mysql --login-path=insertar_ficheros --database="$NOMBRE_DB" -e "
LOAD DATA INFILE '$SECURE_DIR$NOMBRE_FICHERO'
INTO TABLE vuelo
FIELDS TERMINATED BY '\t'
ENCLOSED BY '\"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(@iata, codigo_vuelo, id_origen, id_destino, salida_prevista, llegada_prevista)
SET id_aerolinea = (SELECT id_aerolinea FROM aerolinea WHERE codigo_iata = @iata);
"
if [ $? -eq 0 ]; then
        echo "Carga completada correctamente"
else
        echo "Error al cargar el fichero." >&2
        mv "$SECURE_DIR$NOMBRE_FICHERO" "$HOME"
        exit 1
fi
