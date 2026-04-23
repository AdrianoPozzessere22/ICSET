import os
import json
from datetime import datetime, timedelta
from data.scripts.Problem_Data import Problem_Data
from opt import optimize_energy_flux


# Directory path creation
#base_dir  = os.path.dirname(__file__)
base_dir  = os.path.dirname(os.path.abspath(__file__))

data_json_dir  =  os.path.join(base_dir, 'Data','json_repository','SystemData')
save_res_dir = os.path.join(base_dir,'postprocessing','results')  #resultJson
save_fig_dir = os.path.join(base_dir,'postprocessing','figures') #MILP result diectory

# %% ########################################################   SIMULATION CONTROL INPUTS  ######################################

start_date_data = datetime(2024,1,1) # Choice how many days you want to load as Data and to train
end_date_data = datetime(2024,1,1)

Hydrogen_price = 5 #eurokg
montlhy_delivery = 13312#kg
Scenario_Type = "Optimization"

# %% ################################################## IMPORT DATA FROM JSON AND DATA OBJECT CREATION  ##########################################

DATA = {}
date = start_date_data
data_json_files = [file for file in os.listdir(data_json_dir) if file.endswith('.json')]

while date <= end_date_data:
    y = date.strftime('%Y')
    m = date.strftime('%m')
    d = date.strftime('%d')
    day= f'{y}-{m}-{d}'
    data_found = False
    for filename in data_json_files:
        if filename.endswith(f"_{day}.json"):
            file_path = os.path.join(data_json_dir, filename)
            with open(file_path, 'r') as file:
                Data = json.load(file)
            data_found = True
    if data_found == True:
        print(f"[OK] {day} Loaded.")#✅
        # Creation of a Problem_Data OBJ for each day
        DATA[day] = Problem_Data(Data["EL_Data"],Data["Simulation_Data"],Data["Prices"],Data["Energy_Data"])
    else:
        print(f"[WARNING]  {day} Data not Found.") #⚠️

    date+=timedelta(days=1) 


# %% ##########################################################    SIMULATION SECTION     ############################################################
Profit = []
Total_H2 = []

# Reset del cursore temporale: il loop precedente ha gia' portato `date`
# oltre `end_date_data`, quindi la simulazione deve ripartire dall'inizio.
date = start_date_data

while date <= end_date_data:
    y = date.strftime('%Y')
    m = date.strftime('%m')
    d = date.strftime('%d')
    day= f'{y}-{m}-{d}'
    if day not in DATA:
        print(f"⚠️ ⚠️ ⚠️  {day} Data not Found. Loop Broken ⚠️ ⚠️ ⚠️")
        break 
    
    if date != start_date_data:
     # accumulo di informazioni 
        print(f"STATUS INIZIO GIORNO")

    Profit_day,h2_produced_day,Energy_H2,Energy_Market,h2_produced = optimize_energy_flux(DATA[day],Hydrogen_price)
      
   # APPEND VARI
    Profit.append(Profit_day)
    Total_H2.append(h2_produced_day)
    ## LOOG GIORNALIERO
    print("____________________________________________________________________________________________________________")
    print(f"DAY {day} --> Optimized Profits: {Profit_day} | produced hydrogen: {h2_produced_day} ")
    print("____________________________________________________________________________________________________________")  
    date += timedelta(days=1)

## Optimized reward Log for the whole timespan
print("\033[32m____________________________________________________________________________________________________________\033[0m")
print(f"\033[32mTOTAL --> ptimized Profits: {Profit} | produced hydrogen: {Total_H2} \033[0m")
print(f"\033[32mTOTAL --> marketflux {Energy_Market} \033[0m")
print(f"\033[32mTOTAL --> hydrogen {Energy_H2} \033[0m")
print("\033[32m____________________________________________________________________________________________________________\033[0m")  


# %% ########################  SAVE DATA FOR POST-PROCESSING  ########################
