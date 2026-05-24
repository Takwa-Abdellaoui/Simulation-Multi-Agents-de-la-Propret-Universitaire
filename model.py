from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import numpy as np
from agents import PersonAgent, CleanerAgent

class UniversityModel(Model):
    
    def __init__(self, width=30, height=30, n_students=50, n_teachers=10, 
                 n_staff=5, n_cleaners=3):
        super().__init__()
        
        self.width = width
        self.height = height
        self.grid = MultiGrid(width, height, torus=False)
        self.space = self.grid
        
        self.grid_cleanliness = np.ones((width, height))
        
        self.initialize_dirty_zones()
        
        agent_id = 0
        for i in range(n_students):
            agent = PersonAgent(agent_id, self, agent_type="student")
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            agent_id += 1
        
        for i in range(n_teachers):
            agent = PersonAgent(agent_id, self, agent_type="teacher")
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            agent_id += 1
        
        for i in range(n_staff):
            agent = PersonAgent(agent_id, self, agent_type="staff")
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            agent_id += 1
        
        for i in range(n_cleaners):
            agent = CleanerAgent(agent_id, self)
            x = self.random.randrange(self.grid.width)
            y = self.random.randrange(self.grid.height)
            self.grid.place_agent(agent, (x, y))
            agent_id += 1
        
        self.datacollector = DataCollector(
            model_reporters={
                "Average Cleanliness": self.compute_average_cleanliness,
                "Dirty Cells": self.count_dirty_cells,
                "Very Clean Cells": self.count_very_clean_cells
            }
        )
        
        self.running = True
        self.datacollector.collect(self)
    
    def initialize_dirty_zones(self):
        for i in range(5, 10):
            for j in range(5, 10):
                if i < self.width and j < self.height:
                    self.grid_cleanliness[i, j] = np.random.uniform(0.3, 0.6)
        
        for i in range(min(15, self.width)):
            if 15 < self.height:
                self.grid_cleanliness[i, 15] = np.random.uniform(0.5, 0.7)
        
        for _ in range(10):
            x = self.random.randrange(self.width)
            y = self.random.randrange(self.height)
            self.grid_cleanliness[x, y] = np.random.uniform(0.4, 0.7)
    
    def step(self):
        agents = list(self.agents)
        self.random.shuffle(agents)
        for agent in agents:
            agent.step()
        
        self.natural_degradation()
        
        self.datacollector.collect(self)
    
    def natural_degradation(self):
        degradation = np.random.uniform(0, 0.001, (self.width, self.height))
        self.grid_cleanliness = np.maximum(0, self.grid_cleanliness - degradation)
    
    def compute_average_cleanliness(self):
        return np.mean(self.grid_cleanliness)
    
    def count_dirty_cells(self):
        return np.sum(self.grid_cleanliness < 0.4)
    
    def count_very_clean_cells(self):
        return np.sum(self.grid_cleanliness > 0.8)