from pulp import *
import os


def optimize_energy_flux(data,Hydrogen_price):
 # %%################################################################## UNPACK DATA FROM DATA ###############################################################################################################
        
    ### Simulation Data ###
    time_resolution  = data.Simulation_Data["time_resolution"] 
    time_horizon     = data.Simulation_Data["time_horizon"]
    timesteps        = time_resolution*time_horizon
    timestep_hours   = 1 / time_resolution if time_resolution else 1

    # Conversion factor from electrical energy [kWh] to produced hydrogen [kg].
    # If available, it can be overridden from Simulation_Data.
    electrolyzer_kg_per_kwh = data.Simulation_Data.get("electrolyzer_kg_per_kwh",0.015)
    El_nom = data.EL_Data["Nominal_Power"]
    ### Energy Data ###    
    Energy_forecast   = data.Energy_Data

    ### Prices Data ###
    Market_Price_sell   = data.Prices
    Hydrogen_price = Hydrogen_price
 
    Market_Price_Aquire = []
    Access_tarif_day = 0.018
    Access_tarif_night = 0.014
    tax = 1.2
    for t in range(timesteps):
        if t<=7 or t >=21:
            Market_Price_Aquire.append((Market_Price_sell[t]+Access_tarif_night)*(tax))
        else:
            Market_Price_Aquire.append((Market_Price_sell[t]+Access_tarif_day)*(tax))


    # %%################################################################### OPTIMIZATION PROBLEM #####################################################################################################################
    ### problem creation ###
    # Stiamo ottimizzando ricavi/profitti, quindi il problema va massimizzato.
    prob = LpProblem("Energy_Flux_Optimization", LpMaximize)
    # %%####################################################################  VARIABLES  #######################################################################################################################
    ### energy fluxes variables ###
    x_Energy_Market      = LpVariable.dicts("x_Energy_Market", range(timesteps), lowBound=0, cat='Continuous')    # From Energy to Market
    x_Energy_H2     = LpVariable.dicts("x_Energy_H2", range(timesteps), lowBound=0, upBound = El_nom, cat='Continuous')         # From Energy to hydrogen
    h2_flow         = LpVariable.dicts("h2_flow", range(timesteps), lowBound=0, cat='Continuous')             # Hydrogen production flow [kg/timestep]


       
    # %%#################################################################  GENERIC CONSTRAINTS  #######################################################################################################################
    ### Energy and Demands flow balances ###
    for t in range(timesteps):
        prob += x_Energy_H2[t] + x_Energy_Market[t] == Energy_forecast[t], f"Energy_Generation_t{t:02d}"

    ### EL Constraints ###
    for t in range(timesteps):
        prob += (
            h2_flow[t] == electrolyzer_kg_per_kwh * timestep_hours * x_Energy_H2[t]
        ), f"Electrolyzer_H2_Production_t{t:02d}"

   # %%#################################################################  OBJECTIVE FUNCTION  ########################################

    prob += sum(Market_Price_sell[t]*x_Energy_Market[t] + Hydrogen_price*h2_flow[t] for t in range(timesteps))

# %%######################################################      SOLUTION        #################################################################################################################################### 
    unique_id = f"{os.getpid()}_{id(prob)}"
    prob.name = f"Problem_{unique_id}"
    solution = prob.solve(PULP_CBC_CMD(msg=False, keepFiles=False))

    if LpStatus[solution] == "Optimal":
       # Costs = value(prob.objective)                       # Storing of the optimized cost value
        #print("Optimized Results")
        # below it consider only money exchange with grid
        Profit_day = sum(Market_Price_sell[t]*x_Energy_Market[t].varValue + Hydrogen_price*h2_flow[t].varValue for t in range(timesteps))
        Profit_hourly=[]
        for t in range(timesteps):
            Profit_hourly.append(Market_Price_sell[t]*x_Energy_Market[t].varValue + Hydrogen_price*h2_flow[t].varValue)
        #prob.writeLP("energy_flux_opt.lp")                  # Creation of a LP file with the whole formulation
    else:
        Profit_day = -1e6                                         # giving an infeasible value of cost if the solution is infeasible
        print("\033[31mNo optimal solution found!\033[0m")
        prob.writeLP("energy_flux_Error.lp")                # Creation of a LP file with the whole formulation
# %%#################################################################    RESULTS STORE      ###################
    
    
    h2_produced = []
    Energy_Market = []
    Energy_H2 = []
    for t in range(timesteps):
        Energy_H2.append(x_Energy_H2[t].varValue)
        Energy_Market.append(x_Energy_Market[t].varValue)
        h2_produced.append(h2_flow[t].varValue)
    h2_produced_day = sum(h2_produced)
    
    return Profit_day,h2_produced_day,Energy_H2,Energy_Market,h2_produced
