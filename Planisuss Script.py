import random
import time
import matplotlib.pyplot as plt
import numpy as np
import pickle
import os

class Settings: 
    """The Setting class holds all configurable simulation parameters. Changing constants that ends with "INIT" mid simulation will not be effective,
        until the reset of the simulation, since they are constants for initialization."""
    
    # SEED_INIT = None will result in stocastic events, while SEED_INIT = int(n) will result in determinitstic events.
    SEED_INIT = None 

    # NUMCELLS_INIT modifies the size of the Planisuss world. Hence, the grid will be NUMCELLS_INIT x NUMCELLS_INIT.
    NUMCELLS_INIT = 32

    # NUMDAYS results in the lenght (in "DAYS") of the simulation.
    NUMDAYS = 1000

    # WATER_PROB_INIT is the probability of a cell to be water.
    WATER_PROB_INIT = 0.2

    # MIN_HERD_INIT, MIN_PRIDE_INIT and MIN_VEGETOB_INIT and MAX_HERD_INIT, MAX_PRIDE_INIT and MAX_VEGETOB_INIT are the number indicating minimum and maximum 
    # Erbasts / Carvizs / Vegetob density for each cell when the world is populated at the beginning of the simulation.
    MIN_HERD_INIT = 15
    MIN_PRIDE_INIT = 1
    MIN_VEGETOB_INIT = 60
    MAX_HERD_INIT = 25
    MAX_PRIDE_INIT = 3
    MAX_VEGETOB_INIT = 80
    
    # SPAWN_PROB_INIT indicates the probability of a ground cell to be populated at the beginning of the simulation.
    SPAWN_PROB_INIT = 0.7

    # MAX_HERD and MAX_PRIDE are the maximum number of Erbasts / Carvizs that can form a Herd or a Pride.
    MAX_HERD = 100
    MAX_PRIDE = 100

    # NEIGHBORHOOD indicates how much far an Animal can see / go (in cells)
    NEIGHBORHOOD = 1

    # NUM_GRAZE is the number of times that Erbasts will graze during the Grazing Phase.
    NUM_GRAZE = 5

    # PRIDE_CONJ_LIKELIHOOD is the likelihood of two Prides to became one Pride during the Struggle Phase.
    PRIDE_CONJ_LIKELIHOOD = 0.5

    # HUNTED_ERBASTS is the number of Erbasts that will be hunted from a Pride during the Struggle Phase.
    HUNTED_ERBASTS = 1

    # MAX_ENERGY_E and MAX_ENERGY_C are the maximum value of energy that and Erbast / Carviz can have.
    MAX_ENERGY_E = 50
    MAX_ENERGY_C = 50

    # MIN_LIFE_E_INIT and MIN_LIFE_C_INIT and MAX_LIFE_E_INIT and MAX_LIFE_C_INIT indicate the minimum and the maximum of lifetime in days of an Erbast / Carviz.
    MIN_LIFE_E_INIT = 5
    MIN_LIFE_C_INIT = 5
    MAX_LIFE_E_INIT = 15
    MAX_LIFE_C_INIT = 15

    # AGING_E and AGING_C are the quantities of energy lost by an Erbast / Carviz when it ages (i.e. reaches a Planisuss month, that is 10 days).
    AGING_E = 3
    AGING_C = 3

    # SUSCEPTIBILITY_E and SUSCEPTIBILITY_C indicate the emotional flexibility (how much the social attitude changes) of the Erbasts / Carvizs
    SOCIAL_FLEXIBILITY_E = 0.2
    SOCIAL_FLEXIBILITY_C = 0.2

    # GROWING indicates how much the vegetob density in a ground cell increases each day.
    GROWING = 10

    # REFRESH_TIME indicates the length of a day on Planisuss in real time (seconds)
    REFRESH_TIME = 1

    # DOTS_SIZE is the size of the dots that maps Erbasts and Carvizs in the grid display.
    DOTS_SIZE = 1.0

class Animal:
    """General class for Erbasts and Carvizs, since they have some properties in common."""
    def __init__(self, x, y, energy, lifetime, social_attitude):
        self.x = x # x cordinate on the grid
        self.y = y # y cordinate on the grid
        self.energy = energy # energy value of the animal: energy is used to move between cells
        self.age = 0 # age of the animal in days
        self.lifetime = lifetime # lifetime of the animal (when the age value reaches the lifetime value, an animal dies)
        self.social_attitude = social_attitude # social attitude of the animal (i.e. likelihood to join a herd or a pride)

class Erbast(Animal): 
    """Erbasts on Planisuss are erbivores. They can form Herds."""
    def __init__(self, x, y, energy=None, lifetime=None, social_attitude=None):
        self.energy = energy if energy is not None else random.randint(20, Settings.MAX_ENERGY_E) # energy initialization
        self.lifetime = lifetime if lifetime is not None else random.randint(Settings.MIN_LIFE_E_INIT, Settings.MAX_LIFE_E_INIT) #lifetime initialization
        self.social_attitude = social_attitude if social_attitude is not None else random.random() # social_attitude intialization
        super().__init__(x, y, self.energy, self.lifetime, self.social_attitude) # calling the __init__ function from the class Animal

class Carviz(Animal):
    """Carviz on Planisuss are carnivores. They can form Prides."""
    def __init__(self, x, y, energy=None, lifetime=None, social_attitude=None):
        self.energy = energy if energy is not None else random.randint(25, Settings.MAX_ENERGY_C) # energy initialization
        self.lifetime = lifetime if lifetime is not None else random.randint(Settings.MIN_LIFE_C_INIT, Settings.MAX_LIFE_C_INIT) #lifetime initialization 
        self.social_attitude = social_attitude if social_attitude is not None else random.random() # social_attitude initialization
        super().__init__(x, y, self.energy, self.lifetime, self.social_attitude) # calling the __init__ function from the class Animal

class Cell:
    """Cells will then form the World, that will be displayed as a grid of Cells."""
    def __init__(self, x, y):
        self.x = x # x cordinate on the grid
        self.y = y # y cordinate on the grid
        if self.x == 0 or self.y == 0 or self.x == Settings.NUMCELLS_INIT - 1 or self.y == Settings.NUMCELLS_INIT - 1: 
            self.is_water = True # setting border cells as water
        self.vegetob_density = 0 # vegetob_density of the cell
        self.herd = [] # n Erbasts in the cell, that form a Herd
        self.pride = [] # n Carvizs in the cell, that form a Pride
        self.new_herds = [] # auxiliary list to handle new Herds in the cell
        self.new_prides = [] # auxiliary list to handle new Prides in the cell

    def populate_cell(self):
        """Function to populate a Cell."""
        # A random number of Erbasts between MIN_HERD_INIT and MAX_HERD_INIT is placed in the Cell
        n_erbasts = max(0, min(Settings.MAX_HERD, random.randint(Settings.MIN_HERD_INIT, Settings.MAX_HERD_INIT)))
        # A random number of Carvizs between MIN_PRIDE_INIT and MAX_PRIDE_INIT is placed in the Cell
        n_carvizs = max(0, min(Settings.MAX_PRIDE, random.randint(Settings.MIN_PRIDE_INIT, Settings.MAX_PRIDE_INIT)))
        # Only Animal.x and Animal.y are defined, the rest of the attributes (energy, lifetime, social_attitude) are initialized randomly
        for _ in range(n_erbasts):
            self.herd.append(Erbast(x=self.x, y=self.y)) # Erbasts in the same cell at initialization form a Herd
        for _ in range(n_carvizs):
            self.pride.append(Carviz(x=self.x, y=self.y)) # Carvizs in the same cell at initialization form a Pride

    def fight(self):
        """The fight function will be implemented in the Struggle Phase."""
        if not self.new_prides: # if there are no new arrived Prides, no fight occurs
            return
        for new_pride in self.new_prides[:]:
            if not new_pride:
                self.new_prides.remove(new_pride) # sanity removal of empty Prides
                continue
            if not self.pride:
                self.pride = new_pride # if there's no cell Pride, the first new Pride becomes the cell Pride
                self.new_prides.remove(new_pride)
                continue # go to the next one
            ogs_attitudes = [c.social_attitude for c in self.pride] # list of social attitudes of the Carvizs in the cell's Pride
            newbies_attitudes = [c.social_attitude for c in new_pride] # list of social attitudes of the Carvizs in the new Pride
            mean_attitude_ogs = np.mean(ogs_attitudes) # mean social attitude of the cell's Pride
            mean_attitude_newbies = np.mean(newbies_attitudes) # mean social attitude of the new Pride
            if abs(mean_attitude_ogs - mean_attitude_newbies) < Settings.PRIDE_CONJ_LIKELIHOOD:
                self.pride.extend(new_pride) # if the absolute value of the difference of the means is less then PRIDE_CONJ_LIKELIHOOD, the new Pride will join the cell's Pride
                self.new_prides.remove(new_pride) # remove the new Pride from the list
                continue # go to the next one
            # the Pride are sorted starting from the Carviz with the most energy to the one with less energy
            self.pride.sort(key=lambda c: c.energy, reverse=True)
            new_pride.sort(key=lambda c: c.energy, reverse=True)
            while self.pride and new_pride: # last blood fight
                # first Carvizs of the Prides
                og = self.pride[0] 
                newbie = new_pride[0]
                og_success_prob = og.energy / (og.energy + newbie.energy) # success probability of the first Carviz of the cell's Pride calculated in function of their energies
                if random.random() < og_success_prob:
                    new_pride.remove(newbie) # the Carviz of the cell's Pride won
                else:
                    self.pride.remove(og) # the Carviz of the new Pride won
            if not self.pride and new_pride:
                self.pride = new_pride # if cell Pride loses, new Pride becomes cell Pride
            self.new_prides.remove(new_pride)
    
    def hunt(self):
        """The hunt function will be implemented in the Struggle Phase."""
        if not self.herd or not self.pride:
            return # sanity check: if there's no Pride / no Herd there will be no hunt
        for _ in range(Settings.HUNTED_ERBASTS): # there will be HUNTED_ERBASTS hunted Erbasts
            best_erbast = max(self.herd, key=lambda e: e.energy) # strongest Erbast in terms of energy
            best_carviz = max(self.pride, key=lambda c: c.energy) # strongest Carviz in terms of energy
            success_prob = best_carviz.energy / (best_carviz.energy + best_erbast.energy) # success prob with the same logic as before
            if random.random() < success_prob: 
                self.pride.sort(key=lambda c: c.energy, reverse=True) # the best Carviz won, the Carvizs that will eat first will be the ones with highest energy (alpha style)
                has_eaten = set() # check set
                while best_erbast.energy > 0: # while there's "food"
                    for carviz in self.pride:
                        carviz.energy = max(0, min(Settings.MAX_ENERGY_C, carviz.energy + 1)) # "feed" the Carviz
                        carviz.social_attitude = max(0, min(1, carviz.social_attitude + random.uniform(0, Settings.SOCIAL_FLEXIBILITY_C))) # raise social attitude
                        best_erbast.energy = min(Settings.MAX_ENERGY_E, max(0, best_erbast.energy - 1)) # decrease "food"
                        has_eaten.add(carviz) # Carviz has eaten
                for carviz in self.pride:
                    if carviz not in has_eaten:
                        carviz.social_attitude = min(1, max(0, carviz.social_attitude - random.uniform(0, Settings.SOCIAL_FLEXIBILITY_C))) # if a Carviz doesn't eat, its social attitude decreases
            else:
                for carviz in self.pride:
                    carviz.social_attitude = min(1, max(0, carviz.social_attitude - random.uniform(0, Settings.SOCIAL_FLEXIBILITY_C))) # the strongest Erbast has escaped: Carvizs social attitude decreases since they didn't eat
                for erbast in self.herd:
                    erbast.social_attitude = max(0, min(1, erbast.social_attitude + random.uniform(0, Settings.SOCIAL_FLEXIBILITY_E))) # while Erbasts social attitude increases
        
class World:
    """World class encapsulates the entire simulation environment and logic, including the visualization of the grid and the plots.
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue
        will be used often, to act on all the ground cells and "ignore" all the water cells"""
    def __init__(self):
        self.size = Settings.NUMCELLS_INIT # length of the side of the grid
        self.grid = [[Cell(i, j) for j in range(self.size)] for i in range(self.size)] # the class Cell is called for each cell in the grid
        self.day = 0 # initialize days
        self.avg_erbasts = [] # list of average Erbasts per cell per day
        self.avg_carvizs = [] # list of average Carvizs per cell per day
        self.avg_vegetob = [] # list of average Vegetob density per cell per day
        self.running = False # initialize running attribute for interaction
        self.paused = False # initialize pause attribute for interaction
        self.settings_snapshot = self.get_settings() # dictionary of constants for the World
        self.show_cell = [] # attribute to allow Cell display

    def get_settings(self):
        """Function to get a dictionary {Constant: current Value} for each constant in the class Settings."""
        settings = {}
        for name in dir(Settings): # for each method in Settings directory
            if not name.startswith("__"): # skip built-in Python methods, so what remains are constants
                value = getattr(Settings, name)
                settings[name] = value # adding to the dictionary the constant and its value
        return settings

    def populate_world(self):
        """Function used to set ground and water cells, and after that to call the populate_cell() function in all the ground cells of the world and to 
            initialize vegetation."""
        # (1, self.size - 1) will skip the cells in the borders, that are already water
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1): 
                cell = self.grid[i][j] # self.grid[i][j] correspond to the object Cell in the cell i, j of the grid, cell will be the auxiliary variable referring to it
                cell.is_water = random.random() < Settings.WATER_PROB_INIT # setting water cells with probability WATER_PROB_INIT
                if cell.is_water:
                    continue # skip the cells that are water
                cell.vegetob_density = random.randint(Settings.MIN_VEGETOB_INIT, Settings.MAX_VEGETOB_INIT) # initialize Vegetob density in each ground cell
                if random.random() < Settings.SPAWN_PROB_INIT: # populate each ground cell with a probability SPAWN_PROB_INIT
                    cell.populate_cell()
                

    def remove_exhausted_animals(self):
        """Auxilary function to remove all the exhausted animals (i.e. with animal.energy = 0) after each phase is concluded."""
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue # ignore water cells
                # replace the current lists of animals with a list of the animals with energy > 0 
                cell.herd = [erbast for erbast in cell.herd if erbast.energy > 0] 
                cell.pride = [carviz for carviz in cell.pride if carviz.energy > 0]
        
    def growing_phase(self):
        """Growing phase is the first phase of the day:
            - Vegetob density in each ground cell will be increased by GROWING.
            - If a cell is surrounded by cells with a vegetob density = 100, all the animals in that cell will be terminated."""
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue # skip water cells
                cell.vegetob_density = min(100, cell.vegetob_density + Settings.GROWING) # increase Vegetob density by GROWING
        for i in range(1, self.size -1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue # different loop
                # if same loop is used, no cell will be surrounded by cells having Vegetob density = 100
                neighbors = [self.grid[x][y]
                             for x in range(i - 1, i + 2)
                             for y in range(j - 1, j + 2)
                             if (x, y) != (i, j)] # auxiliary variable to refer to ground cells surrounding the cell in the current cycle of the loop
                # terminating animals in the cell if all the neighbors have Vegetob density = 100
                if all(n.vegetob_density == 100 for n in neighbors):
                    cell.herd = []
                    cell.pride = []
        self.remove_exhausted_animals() # no animals should have lost energy, but it is for safety
         

    def find_best_cell(self, x, y, specie, include_current_cell=True):
        """Auxiliary function that aims to find the most optimal cell for a Herd or a Pride.
            This function will be used in the Movement Phase.
            It is called on a certain cell x, y for a certain specie (Erbast or Carviz)."""
        # defining options, that are ground cells around the cell x, y
        options = [self.grid[i][j]
                    for i in range(x - Settings.NEIGHBORHOOD, x + Settings.NEIGHBORHOOD + 1)
                    for j in range(y - Settings.NEIGHBORHOOD, y + Settings.NEIGHBORHOOD + 1)
                    if (i, j) != (x, y)
                    and 1 <= i < self.size - 1
                    and 1 <= j < self.size - 1
                    and not self.grid[i][j].is_water]
        if include_current_cell == True: # to include the current cell
            best_cell = self.grid[x][y] # the variable best_cell is initialized as the current_cell
            best_score = 0 # the score of the current cell is initialized
            # score for both Erbasts and Carvizs will is defined as: 
            # amount of "preys" (Vegetob for Erbasts, Erbasts for Carvizs) - amount of "similars"
            if specie == "erbast":
                best_score = best_cell.vegetob_density - len(best_cell.herd)
            elif specie == "carviz":
                best_score = len(best_cell.herd) - len(best_cell.pride)
        else:
            best_cell = None # initializing the best cell 
            best_score = float('-inf') # initializing the score of the best cell to -infinite
        for option in options:
            if specie == "erbast":
                score = option.vegetob_density - len(option.herd) # score for Erbast specie
            elif specie == "carviz":
                score = len(option.herd) - len(option.pride) # score for Carviz specie
            # if the score is greater than the best (that at the beginning is the score of the cell x, y), 
            # then the option (cell) of the current cycle becomes the best cell
            if score > best_score:
                best_score = score
                best_cell = option
            elif score == best_score and random.random() < 0.5:
                best_cell = option  # one is equal to the other so let's flip a coin
        return best_cell

    def movement_phase(self):
        """Movement Phase is the second phase of the day:
            - Herds and Prides decide whether to move or not, using the decision logic in the function find_best_cell().
            - Each Erbast in the Herd decides whether to follow the Herd or Not, relying on its social attitude. 
            - Each Carviz in the Pride decides whether to follow the Pride or Not, relying on its social attitude. """
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water or (not cell.herd and not cell.pride): # skip water cells and cells without animals
                    continue
                if cell.herd:
                    target = self.find_best_cell(i, j, 'erbast') # find the best cell for the Herd
                    new_herd = [] # auxiliary variable used to modify the Herd
                    if target != cell: # if the target is not the current cell
                        for erbast in cell.herd[:]: # using the list copy to avoid errors, since we're acting on the list while iterating on the list
                            # energy > 1 avoids suicide, then with probability "social_attitude", the Erbast follows the Herd
                            if erbast.energy > 1 and random.random() < erbast.social_attitude:
                                erbast.energy -= 1 # since the Erbast moves, its energy is decreased
                                erbast.x, erbast.y = target.x, target.y # Erbast changes position: from its current position to the best cell position
                                new_herd.append(erbast) # append the Erbast (that will move) to the auxiliary variable 
                                cell.herd.remove(erbast) # remove the Erbast from the current cell (it just moved)
                                # the ones with not enough energy / social attitude won't move, and in fact they will remain in the current cell
                    else: # else, if the target is the current cell
                        target = self.find_best_cell(i, j, 'erbast', include_current_cell=False) # Find the second best cell for the Herd
                        for erbast in cell.herd[:]: # using the list copy to avoid errors, since we're acting on the list while iterating on the list
                            if erbast.energy > 1 and random.random() >= erbast.social_attitude: # the Erbast doesn't like this Herd so it goes away
                                erbast.energy -= 1 # energy decreases cause the Erbast is moving
                                erbast.x, erbast.y = target.x, target.y # Erbast changes position: from its current position to the second best cell position
                                new_herd.append(erbast) # append the Erbast (that will move) to the auxiliary variable 
                                cell.herd.remove(erbast) # remove the Erbast from the current cell (it just moved)
                                # the ones with enough social attitude won't move, remaining in the current cell
                    target.new_herds.append(new_herd) # append the moving Herd to the new herds of the target cell
                # same logic is used for the Prides of each ground cell
                if cell.pride:
                    target = self.find_best_cell(i, j, 'carviz')
                    new_pride = []
                    if target != cell:
                        for carviz in cell.pride[:]:
                            if carviz.energy > 1 and random.random() < carviz.social_attitude:
                                carviz.energy -= 1
                                carviz.x, carviz.y = target.x, target.y
                                new_pride.append(carviz)
                                cell.pride.remove(carviz)
                    else:
                        target = self.find_best_cell(i, j, 'carviz', include_current_cell=False)
                        for carviz in cell.pride[:]:
                            if carviz.energy > 1 and random.random() >= carviz.social_attitude:
                                carviz.energy -= 1
                                carviz.x, carviz.y = target.x, target.y
                                new_pride.append(carviz)
                                cell.pride.remove(carviz)
                    target.new_prides.append(new_pride)
        self.remove_exhausted_animals() # remove exhausted animals

    def grazing_phase(self):
        """Grazing Phase is the third phase of the day:
            - Erbasts that hasn't moved can graze to increase their energy."""
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water or not cell.herd:
                    continue # skip cells that are water cells or that have no Herd
                cell.herd.sort(key=lambda e: e.energy) # sort Erbasts by energy, so that the first to eat will be the ones with less energy
                for erbast in cell.herd:
                    for _ in range(Settings.NUM_GRAZE): # repeat for NUM_GRAZE
                        if cell.vegetob_density <= 0:
                            erbast.social_attitude = min(1, max(0, erbast.social_attitude - random.uniform(0, Settings.SOCIAL_FLEXIBILITY_E))) # if there's no food for the Erbast, its social attitude will decrease
                        else: 
                            erbast.energy = max(0, min(Settings.MAX_ENERGY_E, erbast.energy + 1))
                            cell.vegetob_density = min(100, max(0, cell.vegetob_density - 1))
                            erbast.social_attitude = max(0, min(1, erbast.social_attitude + random.uniform(0, Settings.SOCIAL_FLEXIBILITY_E))) # else, the Erbast will eat and its social attitude will increase 
        self.remove_exhausted_animals() # sanity removal of exhausted animals
        
    def struggle_phase(self):
        """Struggle Phase is the fourth phase of the day:
            - All the Erbast in the cell will join the same Herd.
            - For each new arrived Pride:
                - The new arrived Pride will decide, relying on its mean social attitude, if whether or not to join the Pride of the cell. 
                - If the new Pride won't join, a fight will occurr:
            FIGHT LOGIC:
                - The two fighting Prides will fight 1 vs 1 sorted by energy starting from the ones with the most energy.
                - There's also a lucky factor, it's not just who has the most energy.
            - When all the fights took place, an hunt will occurr:
            HUNTING LOGIC:
                - The strongest Carviz of the Pride (in terms of energy) will hunt the strongest Erbast of the Herd to feed (increase the energy) the members of its Pride.
                - This will happen HUNTED_ERBASTS times"""
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue # skip water cells
                for new_herd in cell.new_herds:
                    cell.herd.extend(new_herd) # all the Erbasts in the cell form a unique Herd
                cell.new_herds = [] # reset the auxiliary attribute
                # fight and hunt from class Cell are called
                cell.fight()
                cell.hunt()
        self.remove_exhausted_animals() # the Animals that died get removed

    def spawning_phase(self):
        """Spawning Phase is the fifth and last phase of the day:
            - When an Animal reaches a month (Planisuss month = 10 days), it loses energy equal to AGING_E / AGING_C.
            - When the ages of an Animal reaches its lifetime, the Animal is terminated by spawning two offsprings."""
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue # skip water cells
                # sort Herds and Prides by energy, to prioritize offsprings generation by strongest members
                cell.herd.sort(key=lambda e: e.energy, reverse=True)
                cell.pride.sort(key=lambda c: c.energy, reverse=True)
                e_newborns = [] # auxiliary list for Erbasts newborns
                c_newborns = [] # auxiliary list for Carvizs newborns
                for erbast in cell.herd[:]: # using the list copy, since we're modifing the list while iterating on it
                    erbast.age += 1 # age increases by one day
                    if erbast.age % 10 == 0 and erbast.age < erbast.lifetime:
                        erbast.energy = max(0, erbast.energy - Settings.AGING_E) # aging
                    if erbast.age == erbast.lifetime: 
                        if len(cell.herd) < Settings.MAX_HERD: # if there's space
                            delta = random.randint(-10, 10) # defining a random delta to avoid to much divergency of the offsprings propertiesnfrom the parent properties
                            lifetime_1 = erbast.lifetime + delta
                            lifetime_2 = 2*erbast.lifetime - lifetime_1 # the sum of the offsprings lifetimes is twice the parent lifetime
                            lifetime_1 = max(Settings.MIN_LIFE_E_INIT, min(Settings.MAX_LIFE_E_INIT, lifetime_1))
                            lifetime_2 = max(Settings.MIN_LIFE_E_INIT, min(Settings.MAX_LIFE_E_INIT, lifetime_2))
                            delta = random.uniform(-0.2, 0.2) # same thing for social attitude
                            social_attitude_1 = erbast.social_attitude + delta
                            social_attitude_2 = 2*erbast.social_attitude - social_attitude_1
                            social_attitude_1 = max(0, min(1, social_attitude_1))
                            social_attitude_2 = max(0, min(1, social_attitude_2))
                            energy = int(erbast.energy/2) # energy is divided equally
                            offspring_1 = Erbast(x=i, y=j, energy=energy, lifetime=lifetime_1, social_attitude=social_attitude_1)
                            offspring_2 = Erbast(x=i, y=j, energy=energy, lifetime=lifetime_2, social_attitude=social_attitude_2)
                            e_newborns.append(offspring_1)
                            e_newborns.append(offspring_2)
                        cell.herd.remove(erbast) # the Erbast generates two offsprings, then dies
                for carviz in cell.pride[:]: # same thing for Carvizs
                    carviz.age += 1
                    if carviz.age % 10 == 0 and carviz.age < carviz.lifetime:
                        carviz.energy = max(0, carviz.energy - Settings.AGING_C)
                    if carviz.age == carviz.lifetime:
                        if len(cell.pride) < Settings.MAX_PRIDE:
                            delta = random.randint(-10, 10)
                            lifetime_1 = carviz.lifetime + delta
                            lifetime_2 = 2*carviz.lifetime - lifetime_1
                            lifetime_1 = max(Settings.MIN_LIFE_C_INIT, min(Settings.MAX_LIFE_C_INIT, lifetime_1))
                            lifetime_2 = max(Settings.MIN_LIFE_C_INIT, min(Settings.MAX_LIFE_C_INIT, lifetime_2))
                            delta = random.uniform(-0.2, 0.2)
                            social_attitude_1 = carviz.social_attitude + delta
                            social_attitude_2 = 2*carviz.social_attitude - social_attitude_1
                            social_attitude_1 = max(0, min(1, social_attitude_1))
                            social_attitude_2 = max(0, min(1, social_attitude_2))
                            energy = int(carviz.energy/2)
                            offspring_1 = Carviz(x=i, y=j, energy=energy, lifetime=lifetime_1, social_attitude=social_attitude_1)
                            offspring_2 = Carviz(x=i, y=j, energy=energy, lifetime=lifetime_2, social_attitude=social_attitude_2)
                            c_newborns.append(offspring_1)
                            c_newborns.append(offspring_2)
                        cell.pride.remove(carviz) 
                # newborns get appended to their group
                cell.herd.extend(e_newborns)
                cell.pride.extend(c_newborns)
        self.remove_exhausted_animals()

    def simulate_day(self):
        """Simulation of the day: all the phases happen in sequence. The updates are displayed and plotted.
            This function uses the "time" library to display each day for a certain REFRESH_TIME."""
        phases = [self.growing_phase, 
                  self.movement_phase, 
                  self.grazing_phase, 
                  self.struggle_phase, 
                  self.spawning_phase] # phases functions
        start = time.time() # take the start time before processing
        for phase in phases:
            phase()
        elapsed = time.time() - start # calculate the time that the phases needed to be processed
        sleep_time = max(0, Settings.REFRESH_TIME - elapsed) # this results in how much a day lasts
        if sleep_time > 0:
            time.sleep(sleep_time) # if processing phases takes too long, don't time.sleep
        self.day += 1 
        # display the grid and plot the densities (functions later)
        self.display()
        self.plot_trends()
        if len(world.show_cell) == 2:
            x = world.show_cell[0]
            y = world.show_cell[1]
            world.display_cell(x, y)
        
    def erbasts_alive(self):
        """Function that returns how many Erbasts are alive."""
        erbasts_alive = 0
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue
                else: 
                    erbasts_alive += len(cell.herd)
        return erbasts_alive
    
    def carvizs_alive(self):
        """Function that returns how many Carvizs are alive."""
        carvizs_alive = 0
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue
                else: 
                    carvizs_alive += len(cell.pride)
        return carvizs_alive

    def n_ground_cells(self):
        """Function that returns the number of ground cells in the grid."""
        ground_cells = 0
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue
                else: 
                    ground_cells += 1
        return ground_cells
    
    def average_vegetob_density(self):
        """Function that returns the average Vegetob density of all the grid."""
        tot_veg = 0
        for i in range(1, self.size - 1):
            for j in range(1, self.size - 1):
                cell = self.grid[i][j]
                if cell.is_water:
                    continue
                else: 
                    tot_veg += cell.vegetob_density
        ground_cells = self.n_ground_cells()
        if ground_cells == 0:
            return 0
        return tot_veg / ground_cells

    def display(self):
        """Function that displays the grid representing all the cells and the respective entities.
            The function is called at the end of simulate_day()."""
        if not hasattr(self, "grid_display"):
            self.grid_display, self.grid_axes = plt.subplots(figsize=(10, 10)) # if there's no figure, initialize it: plt.subplots() returns a tuple (figure, axes)
        self.grid_axes.cla() # clear axes
        vegetation = np.zeros((self.size, self.size)) # initialize a matrix called vegetation of shape (self.size x self.size) with all cells having 0 as value
        # initialize position lists for Erbasts and Carvizs
        erbast_x, erbast_y = [], [] # x and y coordinates of Erbasts
        carviz_x, carviz_y = [], [] # x and y coordinates of Carvizs
        size_e, size_c = [], [] # initialize size lists for scatter plot dots
        for i in range(self.size):
            for j in range(self.size):
                cell = self.grid[i][j]
                if cell.is_water:
                    vegetation[i][j] = np.nan # if the cell is water, set the value on the matrix to NaN
                else: 
                    vegetation[i][j] = cell.vegetob_density # else set the value on the matrix to Vegetob density
                    # j are the columns of the grid (so in a graph, the x axis), i are the rows of the grid (so in a graph, the y axis) 
                    # to avoid points overlapping, add a random small delta
                    erbast_x.extend([j + random.uniform(-0.3, 0.3) for _ in cell.herd]) # append a point near j (to be used in the scatter plot) for each Erbast in the cell Herd
                    erbast_y.extend([i + random.uniform(-0.3, 0.3) for _ in cell.herd]) # append a point near i for each Erbast in the cell Herd
                    carviz_x.extend([j + random.uniform(-0.3, 0.3) for _ in cell.pride]) # append a point near j for each Carviz in the cell Pride
                    carviz_y.extend([i + random.uniform(-0.3, 0.3) for _ in cell.pride]) # append a point near i for each Carviz in the cell Pride
                    # in each cell i, j there will be a number of blue points equal to the number of Erbasts in the cell and a number of red points equal to the number of Carvizs in the cell
                    # the size that will be used for the points has to match the number of points (each point will have a size DOT_SIZE)
                    size_e.extend([Settings.DOTS_SIZE] * len(cell.herd)) 
                    size_c.extend([Settings.DOTS_SIZE] * len(cell.pride))
        cmap = plt.cm.YlGn.copy() # Yellow to Green color map copy (so that it can be customized)
        water_color = (0.05, 0.53, 0.80) 
        cmap.set_bad(color=water_color) # customize the NaN values to assume the color of water
        vegetation_masked = np.ma.masked_invalid(vegetation) # create the mask to display the water cells (in the matrix, the ones with NaN value)
        # vegetation is the base map: vmin = min Vegetob density will be light yellow, and that will fade to vmax = max Vegetob density, that will be dark green
        self.grid_axes.imshow(vegetation_masked, cmap=cmap, vmin=0, vmax=100) 
        self.grid_axes.scatter(erbast_x, erbast_y, color="blue", s=size_e, label=f'Erbasts: {self.erbasts_alive()}', alpha=0.6) # scatter plot of blue points indicating Erbasts in the grid
        self.grid_axes.scatter(carviz_x, carviz_y, color="red", s=size_c, label=f'Carvizs: {self.carvizs_alive()}', alpha=0.6) # scatter plot of red points indicating Carvizs in the grid
        self.grid_axes.scatter([], [], color="green", s=Settings.DOTS_SIZE, label=f'Average Vegetob density: {self.average_vegetob_density():.2f}') # empty scatter plot, just to add in the legend the current average Vegetob density 
        self.grid_axes.set_title(f"World State: Day {self.day}") # title of the grid, that displays also the number of days that passed
        self.grid_axes.legend(loc='upper right') # the legend is locked in the upper right corner
        self.grid_axes.axis('off') # hide the axis (only the vegetation_masked matrix will be displayed in this way)
        self.grid_display.tight_layout() # pad the figure elements, prventing overlapping
        self.grid_display.canvas.draw() # redraw the whole figure window, so any changes will appear
        self.grid_display.canvas.flush_events() # ensure that the figure refreshes immediately

    def plot_trends(self):
        """Function that displays the trends indicating the average quantity of Erbast, Carviz and Vegetob in a ground cell.
            The function is called at the end of simulate_day()."""
        if not hasattr(self, "trends_plots"):
            self.trends_plots, self.trends_axes = plt.subplots(figsize=(10, 5)) # if there's no figure, initialize it: plt.subplots() returns a tuple (figure, axes)
        self.trends_axes.cla() # clear axes
        ground_cells = self.n_ground_cells() 
        erbasts = self.erbasts_alive()
        carvizs = self.carvizs_alive()
        vegetob = self.average_vegetob_density()
        if ground_cells > 0: # for safety, since we're dividing by ground_cells
            self.avg_erbasts.append(erbasts / ground_cells) # mean Erbasts per ground cell: list to plot
            self.avg_carvizs.append(carvizs / ground_cells) # mean Carviz per ground cell: list to plot
        else:
            self.avg_erbasts.append(0) # if there are not ground cells
            self.avg_carvizs.append(0) # append 0, cause there will be no animals
        self.avg_vegetob.append(vegetob) # append avg vegetob density to the list that will be plotted
        self.trends_axes.plot(self.avg_erbasts, label="Erbasts density", color="blue") # plot Erbasts density 
        self.trends_axes.plot(self.avg_carvizs, label="Carvizs density", color="red") # plot Carvizs density 
        self.trends_axes.plot(self.avg_vegetob, label="Vegetob density", color="green") # plot Vegetob density
        self.trends_axes.set_xlabel("Day") # this function will be called in the simulate day function, so it iters over days
        self.trends_axes.set_ylabel("Average") # label for the y axis, we're plotting the average of the entities
        self.trends_axes.set_title("Trends Over Time") # title of the graph
        self.trends_axes.legend(loc='upper right') # the legend is locked in the upper right corner
        self.trends_axes.grid(True) # add the grid to the graph
        self.trends_plots.tight_layout() # pad the figure elements, prventing overlapping
        self.trends_plots.canvas.draw() # redraw the whole figure window, so any changes will appear
        self.trends_plots.canvas.flush_events() # ensure that the figure refreshes immediately

    def display_cell(self, x, y):
        """Function that displays the state of a cell x, y."""
        cell = self.grid[x][y]
        if not hasattr(cell, "cell_display"):
            cell.cell_display, cell.cell_axes = plt.subplots(figsize=(10, 10)) # if there's no figure, initialize it: plt.subplots() returns a tuple (figure, axes)
        cell.cell_axes.cla() # clear axes
        vegetation = np.zeros((1, 1)) # imshow() expects a 2D array
        erbast_x, erbast_y = [], [] # x and y coordinates of Erbasts
        carviz_x, carviz_y = [], [] # x and y coordinates of Carvizs
        size_e, size_c = [], [] # initialize size lists for scatter plot dots
        if cell.is_water:
            vegetation[0][0] = np.nan 
        else: 
            vegetation[0][0] = cell.vegetob_density
            # to avoid points overlapping, add a random small delta
            erbast_x.extend([random.uniform(-0.3, 0.3) for _ in cell.herd]) # append a point (to be used in the scatter plot) for each Erbast in the cell Herd
            erbast_y.extend([random.uniform(-0.3, 0.3) for _ in cell.herd]) # append a point for each Erbast in the cell Herd
            carviz_x.extend([random.uniform(-0.3, 0.3) for _ in cell.pride]) # append a point for each Carviz in the cell Pride
            carviz_y.extend([random.uniform(-0.3, 0.3) for _ in cell.pride]) # append a point for each Carviz in the cell Pride
            # there will be a number of blue points equal to the number of Erbasts in the cell and a number of red points equal to the number of Carvizs in the cell
            # the size that will be used for the points has to match the number of points (each point will have a size DOT_SIZE)
            size_e.extend([Settings.DOTS_SIZE] * len(cell.herd)) 
            size_c.extend([Settings.DOTS_SIZE] * len(cell.pride))
        cmap = plt.cm.YlGn.copy() # Yellow to Green color map copy (so that it can be customized)
        water_color = (0.05, 0.53, 0.80) 
        cmap.set_bad(color=water_color) # customize NaN values to assume the color of water
        vegetation_masked = np.ma.masked_invalid(vegetation) # if Cell is water (i.e. vegetation = np.nan), the cell will be "blue"
        # vegetation is the base map: vmin = min Vegetob density will be light yellow, and that will fade to vmax = max Vegetob density, that will be dark green
        cell.cell_axes.imshow(vegetation_masked, cmap=cmap, vmin=0, vmax=100) 
        cell.cell_axes.scatter(erbast_x, erbast_y, color="blue", s=size_e, label=f'Erbasts: {len(cell.herd)}', alpha=0.6) # scatter plot of blue points indicating Erbasts in the cell
        cell.cell_axes.scatter(carviz_x, carviz_y, color="red", s=size_c, label=f'Carvizs: {len(cell.pride)}', alpha=0.6) # scatter plot of red points indicating Carvizs in the cell
        cell.cell_axes.scatter([], [], color="green", s=Settings.DOTS_SIZE, label=f'Vegetob density: {cell.vegetob_density:.2f}') # empty scatter plot, just to add in the legend the current Vegetob density 
        cell.cell_axes.set_title(f"Cell ({x}, {y}) state: Day {self.day}") # title of the display, that displays also the number of days that passed
        cell.cell_axes.legend(loc='upper right') # the legend is locked in the upper right corner
        cell.cell_axes.axis('off') # hide the axis (only the cell will be displayed in this way)
        cell.cell_display.tight_layout() # pad the figure elements, prventing overlapping
        cell.cell_display.canvas.draw() # redraw the whole figure window, so any changes will appear
        cell.cell_display.canvas.flush_events() # ensure that the figure refreshes immediately

    def save_world(self, filename):
        """Function used to save the World in a pickle file."""
        script_dir = os.path.dirname(os.path.abspath(__file__)) # path of the script
        filepath = os.path.join(script_dir, filename) # join with the filename
        with open(filepath, "wb") as f:
            pickle.dump(self, f) # the file contains the World object with the current attributes values

    def load_world(self, filename):
        """Function used to load a pickle file and the respective World. It returns the World object."""
        script_dir = os.path.dirname(os.path.abspath(__file__)) # path of the script
        filepath = os.path.join(script_dir, filename) # join with the filename
        with open(filepath, "rb") as f:
            world = pickle.load(f)
        for key, value in world.settings_snapshot.items():
            setattr(Settings, key, value) # all the settings are changed to the one saved in the file
        return world

def on_key_press(event):
    """Function that allows the user to interact using the keyboard.
        The matplotlib library can be used to allow interactions by the user while the window image is opened.
        For certain commands, the world will need to be paused, to avoid bugs."""
    global world # calls the global variable, i.e. the variable outside the function
    # if event.key == "x" means if the key "x" is pressed
    if event.key == "b": 
        world.running = True
        print("Simulation started.")
    elif event.key == 'p':
        world.paused = True
        print("Simulation paused.")
    elif event.key == 'r':
        world.paused = False
        print("Simulation resumed.")
    elif event.key == 'q':
        world.running = False
        print("Quitting simulation...")
    elif event.key == 'o':
        if not world.paused and world.running:
            print("Pause simulation first.")
            return
        world.running = False # stop the previous simulation
        # close images of the previous simulation
        if hasattr(world, "grid_display"):
            plt.close(world.grid_display)
            del world.grid_display
            del world.grid_axes
        if hasattr(world, "trends_plots"):
            plt.close(world.trends_plots)
            del world.trends_plots
            del world.trends_axes
        world = World() # create a new World object
        print("Simulation reset.")
        run_simulation(world) # restart the simulation
    elif event.key == 'w':
        if not world.paused and world.running:
            print("Pause simulation first.")
            return
        filename = input("Enter filename to save the world (e.g., world.pkl): ") 
        world.save_world(filename)
        print(f"{filename} saved.")
    elif event.key == 'l':
        if not world.paused and world.running:
            print("Pause simulation first.")
            return
        filename = input("Enter filename to load world (e.g., world.pkl): ")
        new_world = world.load_world(filename)
        if new_world:
            # close images of the previous simulation
            if hasattr(world, "grid_display"):
                plt.close(world.grid_display)
                del world.grid_display
                del world.grid_axes
            if hasattr(world, "trends_plots"):
                plt.close(world.trends_plots)
                del world.trends_plots
                del world.trends_axes
            world = new_world 
            print(f"Loaded {filename}.")
            run_simulation(world)
    elif event.key == 'e':
        if len(world.show_cell) == 2: # if the list show_cell is of length 2 (i.e. is showing a cell) then close the cell
            x, y = world.show_cell
            world.show_cell = []
            cell = world.grid[x][y]
            print(f"Cell ({x}, {y}) is no longer being showed.")
            if hasattr(cell, "cell_display"):
                plt.close(cell.cell_display)
                del cell.cell_display
                del cell.cell_axes
        elif not world.show_cell: # if the list show_cell is empty (initial state), then ask for the coordinates
            try:
                x = int(input("Enter x coordinate: "))
                if x < 0 or x >= world.size:
                    print("x must be in the interval [0, size - 1]")
                    return
            except ValueError:
                print("x must be an integer.")
                return
            try:
                y = int(input("Enter y coordinate: "))
                if y < 0 or y >= world.size:
                    print("y must be in the interval [0, size - 1]")
                    return
            except ValueError:
                print("y must be an integer.")
                return
            world.show_cell = [x, y]
            print(f"Showing cell ({x}, {y})")
    elif event.key == 'c':
        if not world.paused and world.running:
            print("Pause simulation first.")
            return
        entry = input("Enter parameter change (e.g. REFRESH_TIME = 1 / ): ")
        if '=' in entry:
            # from key = value to KEY, value
            key, value = entry.split('=')
            key = key.strip().upper()
            value = value.strip()
            if hasattr(Settings, key): # if the constant exist
                current = getattr(Settings, key) # current value of the constant
                if key == "SEED_INIT": # treating SEED_INIT separately
                    if value.lower() == "none":
                        value = None 
                    # using try/except avoids the simulation to "crash" if the user enters wrong values, printing instead the error
                    else:
                        try:
                            value = int(value)
                            setattr(Settings, key, value)
                            print(f"Updated {key} to {value}.")
                        except ValueError:
                            print("SEED must be integer or 'None'.")
                            return
                else: 
                    try:
                        if isinstance(current, bool): # treating boolean constants
                            value = value.lower()
                            if value in ['true', '1', 'yes']:
                                value = True
                            elif value in ['false', '0', 'no']:
                                value = False
                            else:
                                raise ValueError("Invalid boolean value.")
                        elif isinstance(current, int): # treating int constants
                            value = int(value)
                        elif isinstance(current, float): # treating float constants
                            value = float(value)
                        else:
                            pass # if for example value is a text
                        setattr(Settings, key, value)
                        print(f"Updated {key} to {value}.")
                    except Exception as e:
                        print(f"Error updating {key}: {e}") # wrong domain
                world.settings_snapshot = world.get_settings() # change settings after changing the variable
            else:
                print(f"{key} doesn't exist. Press 'd' to view parameters.") 
        else:
            print("Syntax is 'PARAMETERS = VALUE'.")
    elif event.key == 'd': # print the current settings values
        print("PARAMETERS:\n")
        for name in dir(Settings):
            if not name.startswith("__"): # skip built-in Python methods, so what remains are constants
                value = getattr(Settings, name)
                print(f"{name} = {value}") 
        print("PARAM_INITs are parameters for initialization.\n   Hence, to see changes, press 'o' to reset the simulation.")
        print("Changing SEED into a number will make events deterministic.")
    elif event.key == 'h':
        print("KEYPROMPTS:\n" \
        "Press 'b' to start the simulation.\n" \
        "Press 'p' to pause the simulation.\n" \
        "Press 'r' to resume the simulation.\n" \
        "Press 'q' to quit the simulation.\n" \
        "Press 'o' to reset the simulation.\n" \
        "Press 'c' to change a parameter.\n" \
        "Press 'e' to display/stop displaying a certain cell (coordinates will be asked).\n" \
        "Press 'd' to display current parameters.\n" \
        "Press 'w' to save simulation status (filename will be asked).\n" \
        "Press 'l' to load simulation status (filename will be asked).\n")

def run_simulation(world):
    """Core function that starts the simulation of a World, it being new or uploaded.
        The function contains and processes all the previous built classes and functions."""
    if Settings.SEED_INIT is not None:
        random.seed(Settings.SEED_INIT) # set the seed if SEED_INIT is not None and hence is an integer
    if world.day == 0: # this condition avoid calling populate_world() if the day of the world is not 0, e.g. when you upload a World and then run the simulation
        world.populate_world()
    plt.ion() # allows the interactive mode on the image and the refreshing of single images (otherwise for each day it would return a new image every time instead of refreshing it)
    # call the display and trend functions
    world.display() 
    world.plot_trends() 
    if len(world.show_cell) == 2:
        x = world.show_cell[0]
        y = world.show_cell[1]
        world.display_cell(x, y)

    world.grid_display.canvas.mpl_connect('key_press_event', on_key_press) # the on_key_press() is called and connected to the grid display window
    world.trends_plots.canvas.mpl_connect('key_press_event', on_key_press) # the on_key_press() is called and connected to the trends window
    # to interact, the user has to select one of the images windows

    while not world.running: # wait until the user starts the simulation
        plt.pause(0.1)

    while world.running and world.day < Settings.NUMDAYS:
        if not world.paused:
            world.simulate_day() 
        else:
            plt.pause(0.1) # pause the world if the user pressed 'p' and hence the paused attribute is True

world = World()
print("Press 'h' to visualize all keyprompts.")
print("Press 'd' to visualize all constants.\n")
run_simulation(world) # run the simulation

# save the simulation final state and the trends plots
script_dir = os.path.dirname(os.path.abspath(__file__))
timestamp = time.strftime("%Y%m%d-%H%M%S")
if hasattr(world, "grid_display"):
    grid_path = os.path.join(script_dir, f"grid_{timestamp}.png")
    world.grid_display.savefig(grid_path)
if hasattr(world, "trends_plots"):
    trends_path = os.path.join(script_dir, f"trends_{timestamp}.png")
    world.trends_plots.savefig(trends_path)