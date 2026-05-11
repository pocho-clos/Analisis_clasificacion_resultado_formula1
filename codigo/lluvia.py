import pandas as pd
import numpy as np
import fastf1 as f1

#schedule=pd.DataFrame(f1.get_event_schedule(2021))

#%%




def porcentaje_inter_wet_piloto(piloto,vueltas):
    vueltas_piloto=vueltas[vueltas['Driver']==piloto]
    cant_vueltas=len(vueltas_piloto)
    
    
    
    
    cant_inter=0
    cant_wet=0
    
    for i in vueltas_piloto['Compound']:
        if i=="INTERMEDIATE":
            cant_inter=cant_inter+1
        elif i=="WET":
            cant_wet=cant_wet+1
    
    suma_neumaticos=cant_inter+cant_wet
    porcentaje_lluvia=suma_neumaticos/cant_vueltas
    porcentaje_inter=cant_inter/cant_vueltas
    porcentaje_wet=cant_wet/cant_vueltas
    
    return porcentaje_lluvia, porcentaje_inter, porcentaje_wet    



def carrera_con_lluvia(anio,gp):

    sesion=f1.get_session(anio, gp , 'R')
    sesion.load()
    
    vueltas=pd.DataFrame(sesion.laps)
    
    pilotos=vueltas['Driver'].unique()
    
    cant_inter=[]
    cant_wet=[]
    cant_lluvia=[]
    
    for i in pilotos:
        lluvia_inter_wet=porcentaje_inter_wet_piloto(i,vueltas)
        cant_inter.append(lluvia_inter_wet[1])
        cant_wet.append(lluvia_inter_wet[2])
        cant_lluvia.append(lluvia_inter_wet[0])
    
    if np.mean(cant_lluvia)>0.3:
        if np.mean(cant_inter)>=np.mean(cant_wet):
            return 1
        else:
            return 2
    else:
        return 0
    
    
    
    
    

def temporada_lluvia():
    df_temporadas={#"2021":f1.get_event_schedule(2021)['EventName'],
      #             "2022":f1.get_event_schedule(2022)['EventName'],
      #             "2023":f1.get_event_schedule(2023)['EventName'],
      #            "2024":f1.get_event_schedule(2024)['EventName'],
                   "2025":f1.get_event_schedule(2025)['EventName']
                  }
    
    df_resumen={"año":[],
                "gp":[],
                "lluvia":[],
                }
    for i in df_temporadas:
        for j in df_temporadas[i]:
                df_resumen["año"].append(i)
                df_resumen["gp"].append(j)
                df_resumen["lluvia"].append(carrera_con_lluvia(int(i), j))
            
            
            
    return pd.DataFrame(df_resumen)
      
    
    

prueba_2022=temporada_lluvia()
    
#%%

prueba_2022.to_csv("lluvia_2024.csv", index=False)


