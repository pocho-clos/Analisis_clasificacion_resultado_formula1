import pandas as pd
import numpy as np
import duckdb as db






base_completa=db.query("""
                          SELECT
                          p.driverRef,
                          p.number,
                          p.code,
                          ca.year,
                          ci.location,
                          ci.TipoCircuitoId,
                          
                          sub.*,
                          ABS(sub.Zona_llegada_num-sub.Zona_largada_num) as Desviacion_zona
                          FROM(
                              SELECT *, 
                              CASE
                                  WHEN CAST(grid AS INTEGER) BETWEEN 1 AND 5 THEN 1
                                  WHEN CAST(grid AS INTEGER) BETWEEN 6 AND 10 THEN 2
                                  WHEN CAST(grid AS INTEGER) BETWEEN 11 AND 15 THEN 3
                                  WHEN CAST(grid AS INTEGER) BETWEEN 16 AND 20 THEN 4
                              END AS Zona_largada_num,
                              CASE
                                  WHEN CAST(position AS INTEGER) BETWEEN 1 AND 5 THEN 1
                                  WHEN CAST(position AS INTEGER) BETWEEN 6 AND 10 THEN 2
                                  WHEN CAST(position AS INTEGER) BETWEEN 11 AND 15 THEN 3
                                  WHEN CAST(position AS INTEGER) BETWEEN 16 AND 20 THEN 4
                              END AS Zona_llegada_num,
                              CASE
                                  WHEN CAST(grid AS INTEGER) BETWEEN 1 AND 5 THEN 'lar.Alta'
                                  WHEN CAST(grid AS INTEGER) BETWEEN 6 AND 10 THEN 'lar.Media_alta'
                                  WHEN CAST(grid AS INTEGER) BETWEEN 11 AND 15 THEN 'lar.Media_baja'
                                  WHEN CAST(grid AS INTEGER) BETWEEN 16 AND 20 THEN 'lar.Baja'
                              END AS Zona_largada,
                              CASE
                                  WHEN CAST(position AS INTEGER) BETWEEN 1 AND 5 THEN 'lle.Alta'
                                  WHEN CAST(position AS INTEGER) BETWEEN 6 AND 10 THEN 'lle.Media_alta'
                                  WHEN CAST(position AS INTEGER) BETWEEN 11 AND 15 THEN 'lle.Media_baja'
                                  WHEN CAST(position AS INTEGER) BETWEEN 16 AND 20 THEN 'lle.Baja'
                              END AS Zona_llegada
                          FROM resultados r
                                  )AS sub
                              
                          JOIN pilotos p on p.driverId=sub.driverId
                          JOIN carreras ca on ca.raceId=sub.raceId
                          JOIN circuitos ci on ci.circuitId=ca.circuitId
                          
                          """)