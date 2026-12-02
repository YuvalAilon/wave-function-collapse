import math
import random
import numpy as np

class Rule:
    tile1: str
    tile2: str
    # (row offset, col offset)
    direction: tuple[int,int]

    def __init__(self, tile1, tile2, direction, weight = 1):
        self.tile1 = tile1
        self.tile2 = tile2
        self.direction = direction
        self.weight = weight

    def __str__(self):
        return(f"{self.tile1} | {self.tile2} | {self.direction}")

    def inverse(self): # For testing, will be deprecated with auto rulemaking later
        return Rule(
            self.tile2, 
            self.tile1, 
            (self.direction[0] * -1, self.direction[1] * -1)
            )

class Tile:
    possible_tiles = dict[str, int]

    def __init__(self, tileset):
        self.possible_tiles = tileset

    def __str__(self):
        return_string = "{"
        for tile, weight in self.possible_tiles.items(): 
            return_string += f"({tile}:{weight}) "
        return(return_string + "}")

    def __repr__(self):
        return self.__str__()

    def shannon_entropy(self):
        # Higher entropy -> more possible choices for the tile
        # The lowest possible entropy is -1, when the tile only has one choice
        sum_of_weights = 0
        sum_of_weights_times_log = 0
        if len(self.possible_tiles) == 0:
            return 0
        for _, weight in self.possible_tiles.items():
            sum_of_weights += weight
            sum_of_weights_times_log += weight + (weight * math.log(weight))

        return (
            math.log(sum_of_weights) - 
            ((sum_of_weights_times_log) 
             / sum_of_weights) 
        )

    def collapse(self):
            self.possible_tiles = {random.choices(
                list(self.possible_tiles.keys()),
                weights=list(self.possible_tiles.values()),
            )[0] : 1}

    def is_collapsed(self):
        return len(self.possible_tiles) == 1

    def can_be(self, tile):
        return tile in self.possible_tiles

    def update_possibilites(self, possibilities):
        new_possibilities = {}
        for tile, _ in self.possible_tiles.items():
            if tile in possibilities:
                new_possibilities[tile] = self.possible_tiles.get(tile)
        self.possible_tiles = new_possibilities

    def pretty_print(self):
        if len(self.possible_tiles) > 1:
            return "?"
        else:
            return list(self.possible_tiles.keys())[0]

    def all_possiblities(self):
        return list(self.possible_tiles.keys())

def next_to(tile1, tile2):
    rules = []
    for i in range(-1,2):
        for j in range(-1,2):
            if not (i == 0 and j == 0): 
                rules.append(Rule(tile1, tile2, (i,j)))
    return rules

class TileMap:
    map: list[list[Tile]]

    def __init__(self, rows, cols):
        map = []
        for i in range(0,rows):
            map.append([])
            for j in range(0,cols):
                map[i].append(Tile(ALL_TILES))
        self.map = map
    
    def __str__(self):
        return_str = ""
        for row in self.map:
            return_str += str(row) + "\n"
        return return_str


    def __repr__(self):
        self.__str__()

    def lowest_entropy_coords(self):
        coords = []
        entropy = math.inf

        for i in range(0,len(self.map)):
            for j in range(0,len(self.map[0])):
                if self.map[i][j].shannon_entropy() == entropy and not self.map[i][j].is_collapsed():
                    entropy = self.map[i][j].shannon_entropy()
                    coords.append((i,j))
                elif self.map[i][j].shannon_entropy() < entropy and not self.map[i][j].is_collapsed():
                    entropy = self.map[i][j].shannon_entropy()
                    coords = [(i,j)]
        return random.choice(coords)

    def collapse_lowest_entropy(self):
        coord = self.lowest_entropy_coords()
        self.map[coord[0]][coord[1]].collapse()

    def has_uncollapsed_tiles(self):
        for row in self.map:
            for tile in row:
                if not tile.is_collapsed():
                    return True
        return False

    def update_tiles(self, rules: list[Rule]):
        for row_coord in range(0,len(self.map)):
            for col_coord in range(0,len(self.map[0])):
                if not self.map[row_coord][col_coord].is_collapsed():
                    self.update_tile(row_coord, col_coord, rules)

    def update_tile(self,row_coord, col_coord, rules):
        possibilities_update = self.map[row_coord][col_coord].all_possiblities() 
        for row_offset in range(-1,2):
            for col_offset in range(-1,2):
                if (
                    (not (row_offset == 0 and col_offset == 0)) and 
                    self.in_bounds(row_coord + row_offset, col_coord + col_offset)
                    ):
                    current_possibilities_update = []
                    applicable_rules = self.find_applicable_rules(rules, row_offset, col_offset)       
                    for rule in applicable_rules:
                        if self.is_rule_satified(row_coord, col_coord, rule):
                            current_possibilities_update.append(rule.tile1)
                    possibilities_update = list(set(possibilities_update) & set(current_possibilities_update))
        self.map[row_coord][col_coord].update_possibilites(possibilities_update)

    def find_applicable_rules(self, rules, row_offset, col_offset):
        applicable_rules = []
        for rule in rules:
            #print(f"({rule.direction[0]},{rule.direction[1]}), {row_offset},{col_offset}")
            if rule.direction[0] == row_offset and rule.direction[1] == col_offset:
                applicable_rules.append(rule)
        return applicable_rules

    def is_rule_satified(self, row_coord, col_coord, rule):
        if self.map[row_coord][col_coord].can_be(rule.tile1):
            offset_row = row_coord + rule.direction[0]
            offset_col = col_coord + rule.direction[1]
            return (
                self.in_bounds(offset_row, offset_col) and
                self.map[offset_row][offset_col].can_be(rule.tile2)
            )

    def in_bounds(self, row, col):
        return (row >= 0 and col >= 0 and row < len(self.map) and col < len(self.map[0]))
    
    def wave_function_collapse(self, rules: list[Rule], do_print=True):
        step = 0
        while self.has_uncollapsed_tiles():
            if do_print:
                print(f"=== Step {step} ===")
                print(self)
                step += 1
            self.collapse_lowest_entropy()
            self.update_tiles(rules)
        print("=== Done ===")
        print(self.pretty_print())

    def pretty_print(self):
        return_str = ""
        for row in self.map:
            for tile in row:
                return_str += tile.pretty_print()
            return_str += "\n"
        return return_str
#-----------------

RULES = (
    next_to("░", "░") + 
    next_to("▒", "▒") +
    next_to("█", "█") +
    next_to("▓", "▓") +
    next_to("█", "▓") +
    next_to("▓", "▒") +
    next_to("░", "▒")
    ) # sample ruleset. Any tile may neighbor itself, and *+. are also allowed

RULES = RULES + list(map(lambda x: x.inverse(), RULES))

# for rule in RULES:
#     print(rule)

ALL_TILES = {
    "░" : 1,
    "▒" : 1,
    "▓" : 1,
    "█" : 1
}

#-----------------


t = TileMap(10,15)
t.wave_function_collapse(rules=RULES, do_print=False)