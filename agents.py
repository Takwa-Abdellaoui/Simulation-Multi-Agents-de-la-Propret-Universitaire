from mesa import Agent
import random

class PersonAgent(Agent):
    
    def __init__(self, unique_id, model, agent_type="student"):
        super().__init__(model)
        self.agent_type = agent_type
        
        if agent_type == "student":
            self.civism = random.uniform(0.3, 0.7)
            self.cleanliness_preference = random.uniform(0.5, 0.8)
        elif agent_type == "teacher":
            self.civism = random.uniform(0.6, 0.9)
            self.cleanliness_preference = random.uniform(0.7, 0.9)
        elif agent_type == "staff":
            self.civism = random.uniform(0.5, 0.8)
            self.cleanliness_preference = random.uniform(0.6, 0.85)
        
        self.has_trash = random.random() < 0.3
        self.last_action = None
        
    def step(self):
        cleanliness = self.model.grid_cleanliness[self.pos]
        neighbors = self.model.grid.get_neighbors(
            self.pos,
            moore=True,
            include_center=True,
            radius=1
        )
        
        neighbors_littering = sum(1 for n in neighbors if isinstance(n, PersonAgent) and 
                                  hasattr(n, 'last_action') and n.last_action == 'litter')
        neighbors_cleaning = sum(1 for n in neighbors if isinstance(n, PersonAgent) and 
                                hasattr(n, 'last_action') and n.last_action == 'clean')
        total_neighbors = len([n for n in neighbors if isinstance(n, PersonAgent)])
        
        social_influence = 0
        if total_neighbors > 0:
            social_influence = (neighbors_cleaning - neighbors_littering) / total_neighbors
        
        action = self.decide_action(cleanliness, social_influence)
        
        if action == "move":
            self.move()
        elif action == "litter":
            self.litter()
        elif action == "clean":
            self.clean()
        
        self.last_action = action
    
    def decide_action(self, cleanliness, social_influence):
        prob_move = 0.6
        prob_litter = 0.0
        prob_clean = 0.0
        
        if self.has_trash:
            prob_litter = (1 - cleanliness) * (1 - self.civism) * 0.5
            
            if social_influence < -0.3:
                prob_litter *= 1.5
            elif social_influence > 0.3:
                prob_litter *= 0.5
        
        if cleanliness > 0.7:
            prob_clean = self.civism * 0.3
        else:
            prob_clean = self.civism * (1 - cleanliness) * 0.2
        
        if social_influence > 0.3:
            prob_clean *= 1.5
        
        prob_move = 1 - prob_litter - prob_clean
        
        total = prob_move + prob_litter + prob_clean
        if total > 0:
            prob_move /= total
            prob_litter /= total
            prob_clean /= total
        
        rand = random.random()
        if rand < prob_move:
            return "move"
        elif rand < prob_move + prob_litter:
            return "litter"
        else:
            return "clean"
    
    def move(self):
        possible_steps = self.model.grid.get_neighborhood(
            self.pos,
            moore=True,
            include_center=False
        )
        
        if possible_steps:
            scores = []
            for pos in possible_steps:
                cleanliness = self.model.grid_cleanliness[pos]
                score = cleanliness * self.cleanliness_preference + random.random() * 0.3
                scores.append(score)
            
            if random.random() < 0.8:
                new_position = possible_steps[scores.index(max(scores))]
            else:
                new_position = random.choice(possible_steps)
            
            self.model.grid.move_agent(self, new_position)
    
    def litter(self):
        if self.has_trash:
            current_cleanliness = self.model.grid_cleanliness[self.pos]
            self.model.grid_cleanliness[self.pos] = max(0, current_cleanliness - 0.15)
            self.has_trash = False
            
            if random.random() < 0.2:
                self.has_trash = True
    
    def clean(self):
        current_cleanliness = self.model.grid_cleanliness[self.pos]
        if current_cleanliness < 1.0:
            self.model.grid_cleanliness[self.pos] = 1.0


class CleanerAgent(Agent):
    
    def __init__(self, unique_id, model):
        super().__init__(model)
        self.agent_type = "cleaner"
        self.cleaning_efficiency = 0.3
    
    def step(self):
        possible_steps = self.model.grid.get_neighborhood(
            self.pos,
            moore=True,
            include_center=True,
            radius=2
        )
        
        dirtiest_pos = min(possible_steps, 
                          key=lambda pos: self.model.grid_cleanliness[pos])
        
        if dirtiest_pos != self.pos:
            next_pos = self.get_next_step_towards(dirtiest_pos)
            if next_pos:
                self.model.grid.move_agent(self, next_pos)
        
        self.clean()
    
    def get_next_step_towards(self, target):
        possible_steps = self.model.grid.get_neighborhood(
            self.pos,
            moore=True,
            include_center=False
        )
        
        if not possible_steps:
            return None
        
        def distance(pos1, pos2):
            return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        
        return min(possible_steps, key=lambda pos: distance(pos, target))
    
    def clean(self):
        current_cleanliness = self.model.grid_cleanliness[self.pos]
        if current_cleanliness < 1.0:
            self.model.grid_cleanliness[self.pos] = min(1.0, 
                                                        current_cleanliness + self.cleaning_efficiency)