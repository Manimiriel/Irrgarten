#!/usr/bin/env python3
import sys
import time
import random
from operator import itemgetter
from maps import bild_des_labyrinths, karte
#from colorama import Fore, Back, Style

runagain_1 = "y"  # ganz von Vorne
runagain_2 = "y"  # walking through the labyrinth
runagain_4 = ""   # locked doors

max:int = 0
weg:list = []

map:dict = {}
inventory:list = [ ]

rooms:list = []
empty_rooms:list = []

winning_room:list = []
flower_rooms:list = []
key_rooms:dict = {}
locked_doors:dict = {}
all_trinket_rooms:dict =  {}

locks_and_keys:dict = {"goldenes Schloss": "goldener Schlüssel",
                    "silbernes Schloss": "silberner Schlüssel",
                    "kupfernes Schloss": "kupferner Schlüssel",
                    "eisernes Schloss": "eiserner Schlüssel",
                    "hölzernes Schloss": "hölzerner Schlüssel",
                    "gläsernes Schloss": "gläserner Schlüssel",

                    "schwarzes Schloss": "schwarzer Schlüssel",

                    "großes Schloss": "großer Schlüssel",
                    "kleines Schloss": "kleiner Schlüssel",
                    "riesiges Schloss": "riesiger Schlüssel",
                    "winziges Schloss": "winziger Schlüssel",
                    "verbogenes Schloss": "verbogener Schlüssel",

                    "Jade Schloss": "Jade Schlüssel",
                    "Rubin Schloss": "Rubin Schlüssel",
                    "Smaragt Schloss": " Smaragt Schlüssel",
                    "Saphir Schloss": "Saphir Schlüssel",
                    "Diamant Schloss": "Diamant Schlüssel",
                    "Amethyst Schloss": "Amethyst Schlüssel",
                    "Topaz Schloss": "Topaz Schlüssel",
}
trinkets_f:list = ["alte verstaubte Münze","kleine Spieluhr","Karte von einem dir unbekannten Kontinent",\
                    "kaputte Taschenuhr","Handvoll Zeit", "Pfütze Blut"]
trinkets_m:list = ["Saphir Ring","Smaragt Ring","Rubin Ring","Diamant Ring","kleiner Drache",\
                    "Juwelenbesetzter Dolch","Stein","Schachspiel","stück Mondschein","Sonnenstrahl","Schmetterling","altes Buch",\
                    "funkelnder Stern","Fetzen Magie","Stück buntes Glas"]
all_trinkets:list = trinkets_f + trinkets_m
#---------------------------------------------------------------------------------------------------------|
class equipment:
    def __init__(self, name:str, slot:str) -> None:
        self.name = name
        self.slot = slot

class weapon(equipment):
    def __init__(self, name:str, slot, damage:int, damage_type:str):
        super().__init__(name, slot)
        self.damage = damage
        self.damage_type = damage_type

    def status(self):
        print()
        print(self.name)
        print(self.damage)
        print(self.damage_type)
weapons:dict[str, weapon] = {
    "hands": weapon("Hände","hand", 1, "physical"),
    "sword": weapon("Schwert", "hand", 3, "cutting"),
    "wand of fire": weapon("Stab des Feuers", "hand", 2, "fire"),
    "wand of ice": weapon("Stab des Eises", "hand", 2, "ice"),
}
class magic_ring(equipment): # gives resistance to damage of the element
    def __init__(self, name: str, slot: str, element:str) -> None:
        super().__init__(name, slot)
        self.element = element
magic_rings:dict[str, magic_ring] = {
     "Saphir Ring": magic_ring("Saphir Ring", "ring", "ice"),
     "Rubin Ring": magic_ring("Rubin Ring", "ring", "fire")
}
#---------------------------------------------------------------------------------------------------------|
class monster:
    def __init__(self, name:str, weapon:weapon, health:int, resistance:str|None, damage_multiplier:int):
        self._name = name
        self._weapon = weapon
        self._health = health
        self._resistance = resistance
        self._damage_multiplier = damage_multiplier

    def status(self):
        print()
        print(f"Name:       {self._name}")
        print(f"LP:         {self._health}")
        print(f"Waffe:      {self._weapon.name}")
        print(f"Resistenz:  {self._resistance}")

    def get_hit(self, damage, type):
        end_damage = damage
        if type == self._resistance:
            end_damage /= 2
        self.__health -= end_damage

    def hit(self, target):
        total_damage = self._weapon.damage * self._damage_multiplier
        target.get_hit(total_damage, self._weapon.damage_type)
class player_creation(monster):
    def __init__(self, name: str, weapon, health: int, resistance: str | None, damage_multiplier: int):
        super().__init__(name, weapon, health, resistance, damage_multiplier)
        self.__player_gear:dict = {
            "ring": None,
            "head": None,
            "armor": None,
            "aura": None
        }

    def equip(self, item:equipment | weapon):
        if isinstance(item, weapon):
            self._weapon = item
        elif isinstance(item, magic_ring):
            self.__player_gear[item.slot] = item
            self._resistance = item.element


#---------------------------------------------------------------------------------------------------------|
def character_creation():
    global player
    print("Wer bist du?")
    choice = input()
    player = player_creation(choice, weapons["hands"], 10, " ", 1)

#----------------------------------|
def creating_labyrinth():
    global max
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        try:
            max = int(input())
        except Exception as e:
            print("Bitte gib eine Zahl an.")
            runagain = "y"

        weg.clear()
        inventory.clear()
        define_rooms()
        place_prize()
        spielmodus_wählen()

def spielmodus_wählen():
    print("Es gibt zwei Spielmodi:")
    print("Normal: Es gibt einen Schatz und ein paar nette Kleinigkeiten im Labyrinth versteckt. Zu jeder Tür kannst du irgendwo den Schlüssel finden.")
    print("Schnitzeljagt: Du kannst im Labyrinth nur einen Schlüssel finden. Hinter der dazugehörigen Tür findest du dann den Schlüssel zum nächsten Schloss und ganz am Ende liegt der Schatz.")
    print()
    print("Welchen Spielmodus hättest du gerne?")
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        choice = input()
        if choice == "Normal" or choice == "normal":
            spielmodus_normal()
        elif choice == "Schnitzeljagt" or choice == "schnitzeljagt" or choice == "x":
            spielmodus_schnitzeljagt()
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"

def spielmodus_normal():
        if max == 1:
            lock_doors_normal(1)
        elif max == 2:
            place_flowers(2)
            place_trinkets(1)
            lock_doors_normal(2)
        elif max == 3:
            place_flowers(3)
            place_trinkets(4)
            lock_doors_normal(5)
        elif max == 4:
            place_flowers(5)
            place_trinkets(10)
            lock_doors_normal(11)
        else:
       #     place_flowers(3)
            place_trinkets(len(locks_and_keys)-1)
            lock_doors_normal(len(locks_and_keys))
def spielmodus_schnitzeljagt():
    lock_doors_schnitzeljagt()

def define_rooms():
    iterant = 0
    while iterant < (3 ** max):
        iterant +=1
        rooms.append(iterant)
        empty_rooms.append(iterant)
def place_prize():
    global winning_room
    winning_room = random.choices(empty_rooms, k=1)
    for i in winning_room:
        empty_rooms.remove(i)
def place_flowers(x:int):
    global flower_rooms
    flower_rooms = random.sample(empty_rooms, k=x)
    for i in flower_rooms:
        empty_rooms.remove(i)
def place_trinkets(x:int):
    trinket_roomnumbers = random.sample(empty_rooms, k=x)
    for i in trinket_roomnumbers:
        empty_rooms.remove(i)
    current_trinkets = random.sample(all_trinkets, k=x)
    for i, number in enumerate(trinket_roomnumbers):
        all_trinket_rooms[number] = current_trinkets[i]
def lock_doors_normal(x:int):
    lock_key_pairs = random.sample(list(locks_and_keys.items()), k=x)
    key_roomnumbers:list = random.sample(empty_rooms, k=x)
    lock_roomnumbers:list = random.sample(list(all_trinket_rooms.keys()), k=x-1) + winning_room
    for i, key_roomnumber in enumerate(key_roomnumbers):
        locked_doors[lock_roomnumbers[i]] = lock_key_pairs[i][0]
        key_rooms[key_roomnumber] = lock_key_pairs[i][1]
        empty_rooms.remove(key_roomnumber)
def lock_doors_schnitzeljagt():
    lock_key_pairs:list[tuple[str,str]] = random.sample(list(locks_and_keys.items()), k=max+1)
    key_roomnumber:int = random.choice(empty_rooms)
    lock_roomnumber:int = int(winning_room[0])
    for lock, key in lock_key_pairs:
        locked_doors[lock_roomnumber] = lock
        key_rooms[key_roomnumber] = key
        empty_rooms.remove(key_roomnumber)
        if len(empty_rooms) > 0:
            lock_roomnumber = key_roomnumber
            key_roomnumber = random.choice(empty_rooms)
#----------------------------------|
def introduction_1():
    print("--------------------------------------------------------------------------------------------------------------------------------------- ")
    print()
    print()
    print("Willkommen in diesem Labyrinth:")
    bild_des_labyrinths()
    print("Wie oft soll es sich für dich verzweigen?               (2=klein, 3=mittel, 4=groß)   ")

def introduction_2():
    print()
    print("So soll es geschehen.")
    print()
    print()
    print("Du kannst dich mit W/A/S/D durch die Gänge bewegen. (Wobei S immer in richtung Zentrum zurückgeht)")
    print("Am Ende jeden Ganges befindet sich ein Raum und in einem davon liegt der Schatz. Viel Erfolg bei der Suche danach!")
    print()
    print()
    print("----------------------------------------------------------------------------------------------------------------------------------------")
    time.sleep(2)
    print()
    print()
    print()
    print()
#----------------------------------|
def weg_wahl():
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        choice = input()
        if choice == "a":
            weg.append(1)
        elif choice == "w":
            weg.append(2)
        elif choice == "d":
            weg.append(3)
        elif choice == "s":
            zurück()
        elif choice == "Karte" or choice == "karte":
            open_map()
        elif choice == "Inventar" or choice == "inventar":
            open_inventory()
        # für mich:
        elif choice == "exit":
           sys.exit()
        else:
            runagain = "n"
            print("Das ist keine Valide Eingabe.")
#..................................
def zurück():
    if len(weg)== 0:
        if len(winning_room) == 0:
            print()
            print("Mit dem Schatz in Händen tut sich vor dir eine neue Tür auf. Die letzte Tür. Der Ausgang...")
            ask_to_stay()
        else:
            print("Du bist schon am Zentrum des Labyrinths.")
    if len(weg) >= 1:
        weg.pop()

def ask_to_stay():
    global runagain_1, runagain_2
    print()
    print()
    time.sleep(4)
    print("Willst do noch im Labyrinth bleiben, ein neues starten, oder gehen?            (bleiben/neu/gehen)")
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        choice = input()
        if choice == "bleiben":
            print("okay, viel Spaß noch ^^")
            print()
            time.sleep(2)
        elif choice == "neu":
            print("okay, viel Spaß dabei ^^")
            weg.clear()
            leaving_message()
            runagain_2 = "n"
            runagain_1 = "y"
        elif choice == "gehen":
            print("okay, ich hoffe du hattest Spaß ^^")
            leaving_message()
            sys.exit()
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"
def leaving_message():
    print()
    print()
    print(f"Du bist in (oder vor) {len(map)} Räumen gewesen")
    print("Dabei hast du gefunden:")
    print()
    for i in inventory:
        print(i)
    print()
    print()
    print()
    time.sleep(4)
    print("-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------")
    print()
    print()
#----------------------------------|
def open_map():
    global map
    print()
    sortet_map = dict(sorted(map.items(), key=itemgetter(0)))
    map = sortet_map
    try:
        karte(map, locked_doors, max)
    except Exception as e:
        print(f"Leider hat die Karte folgendes Problem: {e}")
#----------------------------------|
def open_inventory():
    print()
    print("Du hast:")
    print(inventory)
    print()
#----------------------------------|
def walking_through_the_labyrinth():
    global runagain_2
    runagain_2 = "y"
    while runagain_2 == "y":
        if max != 1 and len(weg) != max-1:
            try:
                kreuzung()
            except Exception as e:
                print(f"Die Kreuzung hat folgendes Problem: {e}")

        elif len(weg) == max-1:
            try:
                türen()
            except Exception as e:
                print(f"Die Türen haben folgendes Problem: {e}")

            if len(weg) == max:
                try:
                    schloss_prüfung()
                except Exception as e:
                    print(f"Die Schloss-Prüfung hat folgendes Problem: {e}")

def kreuzung():
    print("Du stehst vor einer abzweigung. Wähle deinen Weg.      (W/A/S/D) (Karte) (Inventar)")
    weg_wahl()
def türen():
    print("Drei Türen erheben sich vor dir.                       (W/A/S/D) (Karte) (Inventar)")
    weg_wahl()
def schloss_prüfung():

    nummer = 0
    nummer:int = raumnummer()
    weg.pop()

    if nummer in locked_doors:
        global runagain_4
        map[nummer] = f"vor diesem Raum ist noch ein {locked_doors[nummer]}"
        runagain_4 = "n"
        locked_door_message(nummer)
        if runagain_4 == "y":
            lock = locked_doors[nummer]
            if locks_and_keys[lock] in inventory:
                unlock_message(nummer)
                raum_prüfung(nummer)
            else:
                locked_message(nummer)
    else:
        print(f"Du betrittst Raum Nr. {nummer}.")
        raum_prüfung(nummer)
#----------------------------------|
def raum_prüfung(nummer):
    if nummer in winning_room:
        win_message(nummer)
    elif nummer in flower_rooms:
        flower_found(nummer)
    elif nummer in key_rooms:
        key_found(nummer)
    elif nummer in all_trinket_rooms:
        trinket_found(nummer)
    elif nummer in empty_rooms:
        nothing_found(nummer)
    else:
        print("Irgendetwas ist schief gelaufen. Dieser Raum sollte sich nicht in diesem Labyrinth befinden.")
def raumnummer():
    länge:int = max
    weg_expendable = weg.copy()
    nummer = 0
    while länge > 1:
        nummer += (weg_expendable[0]-1)*(3**(länge-1))
        weg_expendable.pop(0)
        länge = len(weg_expendable)
    nummer += weg_expendable[0]
    return nummer
def win_message(nummer):
    winning_room.remove(nummer)
    empty_rooms.append(nummer)
    map[nummer] ="            Hier war der Schatz! :D"
    inventory.append("Der Schatz")
    print()
  #  print(Fore.YELLOW)
    print("             DER SCHATZ!")
    print("             DU HAST IHN GEFUNDEN!")
    print()
    print("             du hast gewonnen :)")
  #  print(Style.RESET_ALL)
    print()
    print()
    time.sleep(4)
    print("             Auf dem Schatz sind kleine Runen und Muster eingraviert.")
    print("             Irgendwo hast du sie schonmal gesehen...")
    print()
  #  time.sleep(4)
    print("             Am Anfang! Ganz in der Mitte des Labyrinths!")
    print("             Ob es damit wohl etwas auf sich hat?")
    print()
    print()
    time.sleep(4)

def locked_door_message(nummer):
    print(f"       Die Tür zu Raum nummer {nummer} wird durch ein {locked_doors[nummer]} verschlossen.")
    print("       Wilst du versuchen es zu öffnen?                     (j/n)")
    runagain = "y"
    while runagain == "y":
        global runagain_4
        runagain = "n"
        choice = input()
        if choice == "j":
            runagain_4 = "y"
        elif choice == "n":
            pass
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"
def unlock_message(nummer):
    print(f"       Du holst den {locks_and_keys[locked_doors[nummer]]} hervor und steckst ihn in das {locked_doors[nummer]}.")
    print("       Er lässt sich leicht drehen und mit einem leisen Klicken springt die Tür auf.")
    print()
    print("       Du gehst hinein und...")
    print()
    time.sleep(4)
    locked_doors.pop(nummer)
def locked_message(nummer):
    keys_in_possession = []
    for item in inventory:
        if item in locks_and_keys.values():
            keys_in_possession.append(item)
    if len(keys_in_possession) == 0:
        print(len(keys_in_possession))
        print("       Du rüttest vergeblich an der Tür. Ohne Schlüssel wirst du hier nicht reinkommen.")
    elif len(keys_in_possession) == 1:
        print(f"       Dein {keys_in_possession[0]} passt nicht. Du rüttelst vergeblich an der Tür.")
    else:
        print("       Keiner deiner Schlüssel lässt sich in dem Schloss drehen. Das wird nichts.")
    print()
    print()

def flower_found(nummer):
    print("                  Hier ist eine Blume")
    print()
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        print("      Willst du sie mitnehmen?               (j/n)")
        choice = input()
        if choice == "j":
            inventory.append("Blume")
            flower_rooms.remove(nummer)
            empty_rooms.append(nummer)
            map[nummer] = "                                             (hier hast du eine Blume gefunden)"
        elif choice == "n":
            map[nummer] = "Blume"
            break
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"
def key_found(nummer):
    print(f"                  Hier liegt ein {key_rooms[nummer]}")
    print()
    print("         Willst du ihn mitnehmen?               (j/n)")
    print()
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        choice = input()
        if choice == "j":
            inventory.append(key_rooms[nummer])
            map[nummer] =f"                                             (hier lag ein {key_rooms[nummer]})"
            key_rooms.pop(nummer)
            empty_rooms.append(nummer)
        elif choice == "n":
            map[nummer] = f"hier liegt ein {key_rooms[nummer]}"
            break
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"
def trinket_found(nummer):
    if all_trinket_rooms[nummer] in trinkets_f:
        print(f"                             hier ist eine {all_trinket_rooms[nummer]}")
        print()
        print("                Willst du sie mitnehmen?               (j/n)")
        print()
    elif all_trinket_rooms[nummer] in trinkets_m:
        print(f"                             hier ist ein {all_trinket_rooms[nummer]}")
        print()
        print("                Willst du ihn mitnehmen?               (j/n)")
        print()
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        choice = input()
        if choice == "j":
            inventory.append(all_trinket_rooms[nummer])
            if all_trinket_rooms[nummer] in trinkets_f:
                map[nummer] = f"                                             (hier hast du die {all_trinket_rooms[nummer]} gefunden)"
            elif all_trinket_rooms[nummer] in trinkets_m:
                map[nummer] = f"                                             (hier hast du den {all_trinket_rooms[nummer]} gefunden)"
            all_trinket_rooms.pop(nummer)
            empty_rooms.append(nummer)
        elif choice == "n":
            map[nummer] = all_trinket_rooms[nummer]
            break
        else:
            print("Das ist keine Valide Eingabe.")
            runagain = "y"
def nothing_found(nummer):
    print("                                   Hier ist nichts")
    map[nummer] = ""
#----------------------------------|










def start():
    global runagain_1
    while runagain_1 == "y":
        runagain_1 = "n"


        try:
            introduction_1()
        except Exception as e :
            print(f"this went wrong with the introduction: {e}")

        try:
            creating_labyrinth()
        except Exception as e:
            print(f"Labyrinth creation is fine except: {e}")


        introduction_2()

        try:
            walking_through_the_labyrinth()
        except Exception as e:
            print(f"everything in the labyrinth is fine except: {e}")


if __name__ == "__main__":
    runagain = "y"
    while runagain == "y":
        runagain = "n"
        start()
