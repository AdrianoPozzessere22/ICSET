### Script per mopdificare i dati della simulazione crea grazie a problem data clas un json con dentro un dizionario con i dati


import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json



################################################## INPUTS AND DATA #############################################################
####### Simulation #######
Simulation= {"time_resolution": 1, # sec,min,h
              "time_horizon"  : 24, # hours
            }

####### ELectrolyzer ##########
Nominal_Power = 1000 #kW
EL_Data = {"Nominal_Power": Nominal_Power,  # [kWh]
                "eff_charge"      : 0.6,  #
                 }


####### energy and price Data ########

File_path_Energy           = "C:/Users/adria/Desktop/ICSET/code/data/Prod_SanSilvestro.xlsx"
df = pd.read_excel(File_path_Energy, engine='openpyxl')
df = df.drop(columns=[2019,2020,2021,2022,2023,"MEDIA"])
df.iloc[:, 0] = df.iloc[:, 0].str.replace('/AA', '/24')
df = df.iloc[1:-2]
df['timestamp'] = pd.to_datetime(df.iloc[:, 0], format='%d/%m/%y %H:%M:%S')

### day iteration ###
start_date = datetime(2024, 1, 1)#2024, 5, 1)
end_date = datetime(2024, 1, 1) #2024, 10, 22
date = start_date

while date <= end_date:
  mask = (df['timestamp'].dt.date == date.date())
  df_giorno = df.loc[mask]
  #df = pd.read_excel(File_Path_Prices_Imbalance)
  y = date.strftime('%Y')
  m = date.strftime('%m')
  d = date.strftime('%d')
  ymd = date.strftime('%Y%m%d')
########################################################################################################################
  File_Path_Prices           = f"C:/Users/adria/Desktop/ICSET/code/data/prices/DA_prices_{ymd}.csv"
  df = pd.read_csv(File_Path_Prices)#, sep=";", header=None, skiprows=1)
  prices = df.iloc[:,1]
  # np.where(condition, value_if_true, value_if_false)
  processed_prices = np.where(prices > 0, prices / 1000, 0.001)
  Market_Price = processed_prices.tolist()
       
  Energy_data = df_giorno.iloc[:,1].tolist()
  if len(Market_Price) != len(Energy_data):
     if len(Market_Price) < len(Energy_data):
        # Inseriamo in posizione 0 il valore che si trova attualmente in posizione 0
        Market_Price.insert(0, Market_Price[0])
        # Se l'Energia è meno dei Prezzi
     elif len(Energy_data) < len(Market_Price):
        Energy_data.insert(0, Energy_data[0])
     
  #excel = pd.read_excel(File_Path_Prices_Imbalance, engine='openpyxl')
  data = {"Simulation_Data":Simulation,
          "EL_Data": EL_Data,
          "Prices": Market_Price,
          "Energy_Data": Energy_data}
  #day = '2024-05-02' ############### walways check ---->number0 0 ----<'2024-05-01'
  day= f'{y}-{m}-{d}'
  


  name_file = f"data_{day}.json"
  file_path='C:/Users/adria/Desktop/ICSET/code/data/json_repository/SystemData'
  full_path = os.path.join(file_path, name_file)
# Scrittura fisica del file
  with open(full_path, 'w', encoding='utf-8') as f:
      json.dump(data, f, indent=4) # indent=4 lo rende leggibile agli umani
  
  print(f"Salvato: {name_file}")

  date+= timedelta(days=1)
