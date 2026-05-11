import glob
import pandas as pd
import numpy as np
import duckdb as db
import matplotlib.pyplot as plt
from pathlib import Path
import os

ruta = "../base preparada"  

for archivo in os.listdir(ruta):
    if archivo.endswith(".csv"):
        nombre_variable = archivo.replace(".csv", "")
        globals()[nombre_variable] = pd.read_csv(os.path.join(ruta, archivo))


del archivo, nombre_variable, ruta




#%%  separo en zonas (baja, media-baja, media-alta, alta)


#este analisis permite luego separar y armar la matriz de probabilidad de salir en una posicion y llegar en otra


resultados_zonas = db.query(
"""
    SELECT 
        DriverId, 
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
    FROM resultados
    
    
"""
).df()


# aca lo que hacemos es crear la matriz de probabilidad de largar en una y terminar en otra. no se cuentan dnf ya que se evitan los 0
conteo_completo = pd.crosstab(resultados_zonas['Zona_largada'], resultados_zonas['Zona_llegada'])   # tabla de frecuencias
matriz_completo = conteo_completo.div(conteo_completo.sum(axis=1), axis=0)          # normalizacion por fila



#%% aca va a estar lo mismo pero con filtro por piloto

#usar el code para cada piloto

def matriz_por_piloto(piloto):
    
    resultados_zonas_filtro = db.query(
    f"""
        SELECT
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
        
    JOIN pilotos p on p.driverId=r.driverId
    WHERE p.code='{piloto}'    
        
        """).df()
    
    
    conteo_filtrado_piloto= pd.crosstab(resultados_zonas_filtro['Zona_largada'], resultados_zonas_filtro['Zona_llegada'])
    
    return conteo_filtrado_piloto



#%% en esta parte se hara la correlacion entre la clasificacion y la llegada por zonas



correlacion_zona=db.query("""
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
                          
                          """).df()





prueba=correlacion_zona[['year', 'location', 'grid', 'position']]

def coef_pear(grupo):
    return grupo['grid'].corr(grupo['position'], method='pearson')

tabla_pearson=prueba.groupby(['year', 'location']).apply(coef_pear).reset_index(name='correlacion_posiciones')

prueba2=correlacion_zona[['year', 'location', 'Zona_largada_num', 'Zona_llegada_num']]

def coef_pear_zona(grupo):
    return grupo['Zona_largada_num'].corr(grupo['Zona_llegada_num'])

tabla_pearson_zona=prueba2.groupby(['year', 'location']).apply(coef_pear_zona).reset_index(name='correlacion_zonas')

prueba3=correlacion_zona[['year', 'location', 'Desviacion_zona']]

tabla_desviacion_zona=prueba3.groupby(['year','location'])['Desviacion_zona'].mean().reset_index()

tabla_desviacion_zona=db.query("""
                               select year, location,avg(Desviacion_zona) as Desviacion_zona from correlacion_zona
                               group by year, location
                               order by year
                               """).df()
#%% Genero la tabla completa de carreras con pearson y desvios



#falta el clima para poder exportarlo

tabla_pearson_completa=db.query("""
                                SELECT DISTINCT
                                c.year,
                                c.location,
                                c.raceID,
                                tp.correlacion_posiciones,
                                tpz.correlacion_zonas,
                                tdz.Desviacion_zona,
                                c.TipoCircuitoId
                                FROM correlacion_zona c
                                
                                JOIN tabla_pearson tp on tp.year=c.year and tp.location=c.location
                                JOIN tabla_pearson_zona tpz on tpz.year=c.year and tpz.location=c.location
                                JOIN tabla_desviacion_zona tdz on tdz.year=c.year and tdz.location=c.location
                                
                                ORDER BY c.raceId asc
                                """).df()


tabla_resultados_completa=db.query("""
                                   SELECT
                                   c.year,
                                   c.location,
                                   c.raceId,
                                   c.driverRef,
                                   c.code,
                                   c.grid,
                                   c.position,
                                   c.zona_largada_num,
                                   c.zona_llegada_num,
                                   c.zona_largada,
                                   c.zona_llegada
                                  
                                    FROM correlacion_zona c
                                   """).df()
#%%
tabla_pearson_completa.to_csv("tabla_pearson_completa.csv", index=False)
tabla_resultados_completa.to_csv("tabla_resultados_completa.csv", index=False)
#%%

tabla_correlaciones=db.query("""
                             select tp.year, ca.raceId, c.circuitId, ROUND(correlacion_posiciones, 3) as correlacion_posiciones, ROUND(correlacion_zonas, 3) as correlacion_zonas from tabla_pearson tp
                             join tabla_pearson_zona tpz on tpz.year=tp.year and tpz.location=tp.location
                             join circuitos c on c.location=tpz.location
                             join carreras ca on ca.circuitId=c.circuitID and ca.year=tp.year
                             """).df()
                             
tabla_correlaciones.to_csv("tabla_correlaciones.csv", index=False)
#%%
tabla_pearson.to_csv("tabla_pearson.csv", index=False, float_format="%.6f")
tabla_pearson_zona.to_csv("tabla_pearson_zona.csv", index=False, float_format="%.6f")
