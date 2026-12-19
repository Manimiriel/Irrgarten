class weapon:
    def __init__(self, name:str, damage:int, damage_type:str):
        self.name = name
        self.damage = damage
        self.damage_type = damage_type

    def status(self):
        print()
        print(self.name)
        print(self.damage)
        print(self.damage_type)

class monster:
    def __init__(self, name:str, weapon, health:int, resistance:str|None, damage_multiplier:int):
        self.__name = name
        self.__weapon = weapon
        self.__health = health
        self.__resistance = resistance
        self.__damage_multiplier = damage_multiplier

    def status(self):
        print()
        print(f"Name:       {self.__name}")
        print(f"LP:         {self.__health}")
        print(f"Waffe:      {self.__weapon.name}")
        print(f"Resistenz:  {self.__resistance}")

    def get_hit(self, damage, type):
        end_damage = damage
        if type == self.__resistance:
            end_damage /= 2
        self.__health -= end_damage

    def hit(self, target):
        total_damage = self.__weapon.damage * self.__damage_multiplier
        target.get_hit(total_damage, self.__weapon.damage_type)

class player(monster):
    def __init__(self, name: str, weapon, health: int, resistance: str | None, damage_multiplier:int):
        super().__init__(name, weapon, health, resistance, damage_multiplier)


hands = weapon("Hände", 1, "keine")
sword = weapon("Schwert", 3, "keine")


skelleton = monster("Skellet", sword, 10, "physical", 1)

print("Wer bist du?")
choice = input()
choice = player(choice, hands, 20, "keine", 1)

choice.status()
skelleton.status()

choice.hit(skelleton)

skelleton.status()
