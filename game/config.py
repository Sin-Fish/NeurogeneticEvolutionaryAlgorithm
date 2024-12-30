class Config:
    def __init__(self, map_config=None, generations=50, population_size=100, render_every_n_individuals=10,
                 vision_flag=False, num_games=30, flag3D=False):
        self.map_config = map_config or {}
        self.generations = generations
        self.population_size = population_size
        self.render_every_n_individuals = render_every_n_individuals
        self.vision_flag = vision_flag
        self.num_games = num_games
        self.flag3D = flag3D

    
    def from_dict(cls, config_dict):
        return cls(**config_dict)