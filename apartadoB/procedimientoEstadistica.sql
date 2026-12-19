use aeropuerto_pnr;
DELIMITER //
CREATE PROCEDURE destinos_mes(IN id_compania INT, OUT numDestinos INT) 
BEGIN
DECLARE numDestions INT DEFAULT 0;
SELECT COUNT(id_vuelo) INTO numDestinos from vuelo where id_aerolinea=id_compania;
UPDATE aerolinea SET dst_totales=numDestinos where id_aerolinea=id_compania;
END //
DELIMITER ;
