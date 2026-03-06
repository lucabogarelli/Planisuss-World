# Planisuss Ecosystem Simulation

Planisuss is a Python script that simulates the population dynamics of an artificial ecosystem. The simulation models ecological interactions including vegetation growth, animal movement, grazing, fighting, hunting, aging, and reproduction. 

## Entities
The simulation includes three primary types of entities:
* **Erbasts**: Herbivores that form herds and graze on vegetation.
* **Carvizs**: Carnivores that form prides and prey on Erbasts.
* **Vegetob**: Vegetation that grows on land cells and acts as a food source for Erbasts.

## Daily Cycle Phases
The core of the ecosystem revolves around a daily cycle, executed via the `simulate_day()` function, which is divided into five sequential phases:
* **Growing Phase**: Vegetob density naturally increases in each ground cell.
* **Movement Phase**: Animals move based on local conditions, their energy levels, and their social behavior.
* **Grazing Phase**: Erbasts feed on Vegetob to gain energy, increasing their social attitude if successful.
* **Struggle Phase**: Prides may merge or fight for dominance, and the remaining Carvizs hunt Erbasts for energy.
* **Spawning Phase**: Animals age, expend energy over time, and reproduce by generating offspring if they reach the end of their lifetime.

## Requirements & Built With
The code is written in **Python 3.11.4**. 

Dependencies include:
* **matplotlib (3.10.1)**: Used for real-time grid and trend visualization, as well as user interaction via keyboard.
* **numpy (2.1.3)**: Handles mathematical operations and display functions.
* **Standard Libraries**: `random` (for stochastic behavior), `pickle` (to save/load world states), `os` (for file handling), and `time` (to pace iterations).

## Controls & Interaction
Users can interact with the simulation in real-time using the keyboard while the `matplotlib` image window is active. The available commands are:
* **b**: Start the simulation.
* **p**: Pause the simulation.
* **r**: Resume the simulation.
* **q**: Stop the simulation.
* **o**: Reset the simulation (initializes a new World object).
* **w**: Save the current world state to a file.
* **l**: Load a saved world state from a file.
* **e**: Display or stop displaying a specific cell on the grid.
* **c**: Change a customizable parameter (changes to `INIT` constants require a restart).
* **d**: Print the list of all parameters and their current values.
* **h**: Print the help menu with the list of possible commands.

## Architecture & Logic
The system is implemented using an Object-Oriented approach to effectively model behavior across different entities. The primary classes include `Animal` (a base class), `Erbast`, `Carviz`, `Cell`, `World`, and `Settings`. 

The project dynamics draw inspiration from Conway’s Game of Life and natural predator-prey mathematical models, such as the Lotka-Volterra equations, adjusting variables to ensure realistic ecosystem stability.
