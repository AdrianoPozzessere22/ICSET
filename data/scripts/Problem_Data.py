import numpy as np
import pandas as pd
from io import StringIO
class Problem_Data:
    def __init__(self,EL_Data,Simulation_Data,Prices,Energy_Data):
      
        self.EL_Data = EL_Data
        self.Simulation_Data = Simulation_Data
    
        self.Energy_Data = Energy_Data
       
        self.Prices = Prices

     