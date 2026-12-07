--
--  La base de datos tiene tres tablas:
--
--    tbl0                tbl1                tbl2
--    ---------------     ---------------     ---------------
--    K0  CHAR(1)         K0  CHAR(1)         K1  INT
--    c01 INT             K1  INT             c21 FLOAT
--    c02 INT             c12 FLOAT           c22 INT
--    c03 CHAR(4)         c13 INT             c23 DATE
--    c04 FLOAT           c14 DATE            c24 FLOAT
--                        c15 FLOAT           c25 CHAR(5)
--                        c16 CHAR(4)
--
--  Combine las tablas `tbl1` y `tbl2` usando la columna `K1`, que ambas
--  comparten. Escriba una consulta que retorne, para cada letra de la
--  columna `K0`, el promedio de la columna `c21`, considerando solamente
--  los registros en los que `c13` es mayor que 400.
--
--  Resultado esperado:
--
--  K0    avg(c21)
--  0  A  593.495000
--  1  B  575.470000
--  2  C  530.753000
--  3  D  655.612500
--  4  E  555.323077
--
--  Escriba su consulta debajo de esta línea.
--
-- uno las dos tablas por K1 antes de agrupar
SELECT a.K0,
       AVG(b.c21) AS "avg(c21)"
FROM tbl1 AS a
INNER JOIN tbl2 AS b ON a.K1 = b.K1
WHERE a.c13 > 400
GROUP BY a.K0
ORDER BY a.K0;
