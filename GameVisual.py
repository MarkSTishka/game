import sys
import time
import tkinter as tk

knight_kills=0
medic_kills=0
necromancer_kills=0
class Unit:
    def __init__(self,health,damage,weapon):
        self._health=health
        self.max_health=health
        self.__balance=0
        self.damage=damage
        self.weapon=weapon
        self.isAlive=True
        self.kill_counter=0
        self.level_counter=1
        self.inventory=[]
    def get_health(self):
        return self._health
    def set_health(self,new_health):
        self._health=new_health
    def get_balance(self):
        print(self.__balance)
        return self.__balance
    @property
    def balance(self):
        return self.__balance
    def set_balance(self,new_balance):
        self.__balance=new_balance
    def atacks(self,opponent,damage_dealt):
        if not self.isAlive or not opponent.isAlive:
            return 0
        damage = max(0, damage_dealt)
        opponent._health = max(0, opponent._health - damage)
        if opponent._health == 0:
            opponent.isAlive = False
            self.kill_counter+=1
            self.__balance+=50
        return damage
    def level_up(self):
        if self.kill_counter%5==0:
            self.level_counter+=1
    def Buy(self):
        if self.__balance<min(list(Test_object.armory.values())):
            print("you cant buy anything here")
            return
        a=input("what would you like to buy :")
        if a=="Helmet" or a=="helmet":
            if self.__balance>=20:
                b=input("are you sure you want to buy a Helmet :")
                if b=="yes" or b=="Yes":
                    self.__balance-=20
                    print("you have bought a Helmet")
                    self.inventory.append("Helmet")
            else:
                print("you dont have enoguh money")
                return
        elif a=="Chestplate" or a=="chestplate":
                if self.__balance>=25:
                    b=input("are you sure you want to buy a Chestplate :")
                    if b=="yes" or b=="Yes":
                        self.__balance-=25
                        print("you have bought a Chestplate")
                        self.inventory.append("Chestplate")
                else:
                    print("you dont have enoguh money")
                    return
        elif a=="Leggings" or a=="leggings":
            if self.__balance>=20:
                b=input("are you sure you want to buy a Leggings :")
                if b=="yes" or b=="Yes":
                    self.__balance-=20
                    print("you have bought a Leggings")
                    self.inventory.append("Leggings")
            else:
                print("you dont have enoguh money")
                return
        elif a=="Boots" or a=="boots":
            if self.__balance>=15:
                b=input("are you sure you want to buy a Boots :")
                if b=="yes" or b=="Yes":
                    self.__balance-=15
                    print("you have bought a Boots")
                    self.inventory.append("Boots")
            else:
                print("you dont have enoguh money")
                return
    # def unlock_characters(self):
    #     if self.level_counter==3:
    #         print("new character unlocked")
class Knight(Unit):
    def __init__(self,weapon,armor,health,damage):
        self.__balance=0
        self.armor=armor
        self.kight_max_damage=100
        self.inventory=[]
        super().__init__(health,damage,weapon)
    def weapons(self):
        if self.damage>=self.knight_max_damage:
            self.damage=self.knight_max_damage
        else :
            if knight_kills%10==0:
                self.damage+=5    
    def buy(self,balance,item):
        print("would you like to buy anything?")
        if item.cost>self.__balance:
            print("you dont have enough money to buy this")
        elif item.cost<=self.__balance:
            print("item succe")
# def armors(self):
#     if self.knight_kills
class Necromancer(Unit):
    def __init__(self,weapon,armor,health,damage):
        self.__balance=0
        self.armor=armor
        self.necromancer_max_damage=75
        self.summon_damage=5
        self.summon_max_capacity=5
        self.summon_time=5
        self.max_summon_time=10
        self.last_summon=0
        self.summons=[]
        self.inventory=[]
        super().__init__(health,damage,weapon)
    def weapons(self):
            if self.damage>=self.necromancer_max_damage:
                self.damage=self.necromancer_max_damage
            else :
                if necromancer_kills%10==0:
                    self.damage+=5
    def Arise(self,target):
        if target.isAlive or target.is_summon:
            return False, "Choose a defeated enemy to raise."
        active_summons = sum(summon.isAlive for summon in self.summons)
        if active_summons >= self.summon_max_capacity:
            return False, "Your undead team is already at full capacity."
        remaining = self.summon_time - (time.monotonic() - self.last_summon)
        if remaining > 0:
            return False, f"Necromancy recharges in {int(remaining) + 1} seconds."
        target.isAlive=True
        target._health=max(1,target.max_health//3)
        target.damage=self.summon_damage
        target.is_summon=True
        target.raised_by=self
        self.summons.append(target)
        self.last_summon=time.monotonic()
        return True, f"{target.name} rises as your undead ally!"
class Medic(Unit):
    def __init__(self,weapon,armor,health,damage):
        self.__balance=0
        self.armor=armor
        self.weapon=weapon
        self.heal=25
        self.heal_cooldown=5
        self.last_heal=0
        self.inventory=[]
        super().__init__(health,damage,weapon)
    def Healing(self,teamate):
        if not teamate.isAlive or time.monotonic() - self.last_heal < self.heal_cooldown:
            return False
        if teamate._health >= teamate.max_health:
            return False
        teamate._health=min(teamate.max_health,teamate._health+self.heal)
        self.last_heal=time.monotonic()
        return True
class ArmorShop:
    def __init__(self):
        self.armory={"Helmet":20,"Chestplate":25,"Leggings":20,"Boots":15}
        self.protection={"Helmet":2,"Chestplate":5,"Leggings":3,"Boots":1}
    def Shop(self):
        for keys,values in self.armory.items():
            print(f"Price of {keys} is {values} coins")
    def buy_item(self,unit,item):
        if item not in self.armory:
            return False, "That item isn't in the shop."
        if item in unit.inventory:
            return False, f"You already own {item}."
        price=self.armory[item]
        if unit.balance < price:
            return False, f"You need {price} coins to buy {item}."
        unit.set_balance(unit.balance-price)
        unit.inventory.append(item)
        return True, f"Bought {item} for {price} coins."

class Enemy(Unit):
    def __init__(self,name,health,damage,x,y,is_boss=False):
        super().__init__(health,damage,"claws")
        self.name=name
        self.max_health=health
        self.x=x
        self.y=y
        self.is_boss=is_boss
        self.is_summon=False
Test_object=ArmorShop()
Knight_Object=Knight("sword","none",100,20)
Medic_Object=Medic("none","none",500,10)
Necromancer_Object=Necromancer("Soul_Scythe","none",500,20)
class TerminalGame:
    width = 36
    height = 14
    colors = sys.stdout.isatty()

    def __init__(self):
        self.characters = [
            {"unit": Knight_Object, "name": "Knight", "icon": "K", "color": "93", "x": 4, "y": 6,
             "talk": ("The meadow is peaceful today.", "I'll keep watch while we explore!")},
            {"unit": Medic_Object, "name": "Medic", "icon": "M", "color": "96", "x": 7, "y": 6,
             "talk": ("Everyone looking healthy?", "What a lovely place to rest.")},
            {"unit": Necromancer_Object, "name": "Necromancer", "icon": "N", "color": "95", "x": 10, "y": 6,
             "talk": ("Even the shadows feel calm here.", "The flowers are surprisingly nice.")},
        ]
        self.active = 0
        self.wave = 1
        self.focus_enemy = None
        self.facing = (1, 0)
        self.messages = ["Welcome to the meadow! Pick a hero and explore."]
        self.trees = {(3, 3), (14, 2), (25, 4), (32, 3), (5, 11), (30, 11)}
        self.rocks = {(17, 10), (18, 10), (27, 8)}
        self.water = {(22, 2), (23, 2), (21, 3), (22, 3), (23, 3), (24, 3), (22, 4), (23, 4)}
        self.flowers = {(8, 2), (9, 2), (12, 9), (24, 7), (15, 12)}
        self.enemies = [
            Enemy("Slime", 40, 7, 19, 6),
            Enemy("Goblin", 55, 9, 28, 8),
            Enemy("Wolf", 45, 8, 32, 5),
        ]
        Necromancer_Object.summons.clear()
        Necromancer_Object.last_summon = 0

    @property
    def player(self):
        return self.characters[self.active]

    def color(self, text, code):
        if self.colors:
            return f"\033[{code}m{text}\033[0m"
        return text

    def blocked(self, x, y):
        return (x < 0 or x >= self.width or y < 0 or y >= self.height
                or (x, y) in self.trees or (x, y) in self.rocks or (x, y) in self.water)

    def occupied(self, x, y, moving):
        return (
            any(person is not moving and person["x"] == x and person["y"] == y
                for person in self.characters)
            or any(enemy is not moving and enemy.isAlive and enemy.x == x and enemy.y == y
                   for enemy in self.enemies)
        )

    def say(self, message):
        self.messages.append(message)
        self.messages = self.messages[-3:]

    def move(self, dx, dy):
        person = self.player
        self.facing = (dx, dy)
        x, y = person["x"] + dx, person["y"] + dy
        if self.blocked(x, y) or self.occupied(x, y, person):
            self.say("You can't walk there.")
            return False
        person["x"], person["y"] = x, y
        return True

    def jump(self):
        dx, dy = self.facing
        person = self.player
        middle = (person["x"] + dx, person["y"] + dy)
        landing = (person["x"] + 2 * dx, person["y"] + 2 * dy)
        if (self.blocked(*middle) or self.blocked(*landing)
                or self.occupied(*middle, person) or self.occupied(*landing, person)):
            self.say("There's no room to jump that way.")
            return False
        person["x"], person["y"] = middle
        self.draw(jumping=True)
        time.sleep(0.12)
        person["x"], person["y"] = landing
        self.say(f"{person['name']} jumped!")
        return True

    def chat(self, text):
        text = "".join(char for char in text if char.isprintable())[:48].strip()
        if not text:
            return
        self.say(f"You: {text}")
        friends = [person for person in self.characters if person is not self.player
                   and abs(person["x"] - self.player["x"])
                   + abs(person["y"] - self.player["y"]) <= 5]
        if friends:
            friend = min(friends, key=lambda person: abs(person["x"] - self.player["x"])
                         + abs(person["y"] - self.player["y"]))
            line = friend["talk"][len(self.messages) % len(friend["talk"])]
            self.say(f"{friend['name']}: {line}")
        else:
            self.say("Your voice carries across the meadow.")

    def move_toward(self, mover, target):
        if isinstance(mover, dict):
            x, y = mover["x"], mover["y"]
        else:
            x, y = mover.x, mover.y
        target_x = target["x"] if isinstance(target, dict) else target.x
        target_y = target["y"] if isinstance(target, dict) else target.y
        options = sorted(
            ((x + dx, y + dy) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))),
            key=lambda point: abs(point[0] - target_x) + abs(point[1] - target_y),
        )
        for next_x, next_y in options:
            if not self.blocked(next_x, next_y) and not self.occupied(next_x, next_y, mover):
                if isinstance(mover, dict):
                    mover["x"], mover["y"] = next_x, next_y
                else:
                    mover.x, mover.y = next_x, next_y
                return True
        return False

    def target_enemy(self, hostiles):
        if not hostiles:
            return None
        if self.focus_enemy in hostiles:
            return self.focus_enemy
        target = self.player
        if not target["unit"].isAlive:
            living = [person for person in self.characters if person["unit"].isAlive]
            if not living:
                return None
            target = living[0]
        return min(
            hostiles,
            key=lambda enemy: abs(enemy.x - target["x"]) + abs(enemy.y - target["y"]),
        )

    def allies_act(self):
        hostiles = [enemy for enemy in self.enemies if enemy.isAlive and not enemy.is_summon]

        for person in self.characters:
            unit = person["unit"]
            if person is self.player or not unit.isAlive:
                continue
            if person["name"] == "Medic" and self.player["name"] != "Medic":
                living = [teammate for teammate in self.characters if teammate["unit"].isAlive]
                wounded = [
                    teammate for teammate in living
                    if teammate["unit"]._health < teammate["unit"].max_health
                ]
                if wounded:
                    target = min(
                        wounded,
                        key=lambda teammate: teammate["unit"]._health / teammate["unit"].max_health,
                    )
                    if unit.Healing(target["unit"]):
                        self.say(f"Medic healed {target['name']} for {unit.heal} HP.")
                        continue
                if self.player["unit"].isAlive:
                    self.move_toward(person, self.player)
                continue
            if not hostiles:
                continue
            enemy = self.target_enemy(hostiles)
            if enemy is None:
                continue
            distance = abs(enemy.x - person["x"]) + abs(enemy.y - person["y"])
            reach = {"Knight": 1, "Medic": 2, "Necromancer": 4}[person["name"]]
            if distance <= reach:
                damage = unit.atacks(enemy, unit.damage)
                self.say(f"{person['name']} hit {enemy.name} for {damage} damage.")
                if not enemy.isAlive:
                    hostiles.remove(enemy)
                    self.say(f"{enemy.name} defeated by {person['name']}!")
                    if self.focus_enemy is enemy:
                        self.focus_enemy = None
            else:
                self.move_toward(person, enemy)

        for summon in Necromancer_Object.summons:
            if not summon.isAlive or not hostiles:
                continue
            enemy = self.target_enemy(hostiles)
            if enemy is None:
                continue
            distance = abs(enemy.x - summon.x) + abs(enemy.y - summon.y)
            if distance <= 1:
                damage = Necromancer_Object.atacks(enemy, summon.damage)
                self.say(f"Undead {summon.name} hit {enemy.name} for {damage} damage.")
                if not enemy.isAlive:
                    hostiles.remove(enemy)
                    self.say(f"{enemy.name} defeated by your undead ally!")
                    if self.focus_enemy is enemy:
                        self.focus_enemy = None
            else:
                self.move_toward(summon, enemy)

    def advance_wave_if_cleared(self):
        if any(enemy.isAlive and not enemy.is_summon for enemy in self.enemies):
            return False
        if not any(person["unit"].isAlive for person in self.characters):
            return False

        self.wave += 1
        self.focus_enemy = None
        spawn_points = (
            [(x, 0) for x in range(self.width)]
            + [(x, self.height - 1) for x in range(self.width)]
            + [(0, y) for y in range(1, self.height - 1)]
            + [(self.width - 1, y) for y in range(1, self.height - 1)]
        )
        player = self.player
        spawn_points.sort(
            key=lambda point: abs(point[0] - player["x"]) + abs(point[1] - player["y"]),
            reverse=True,
        )

        def find_spawn():
            for x, y in spawn_points:
                if not self.blocked(x, y) and not self.occupied(x, y, None):
                    spawn_points.remove((x, y))
                    return x, y
            raise RuntimeError("No clear tiles are available for the next enemy wave.")

        enemy_count = 4 + min(self.wave, 6)
        names = ("Slime", "Goblin", "Wolf", "Shade")
        for index in range(enemy_count):
            x, y = find_spawn()
            name = names[(self.wave + index) % len(names)]
            self.enemies.append(Enemy(
                name,
                30 + self.wave * 8,
                5 + self.wave // 2,
                x,
                y,
            ))

        if self.wave % 5 == 0:
            x, y = find_spawn()
            self.enemies.append(Enemy(
                f"Wave {self.wave} Boss",
                150 + self.wave * 18,
                12 + self.wave,
                x,
                y,
                is_boss=True,
            ))
            self.say(f"Wave {self.wave}: BOSS INCOMING!")
        else:
            self.say(f"Wave {self.wave} begins! {enemy_count} enemies are approaching.")
        return True

    def enemies_act(self):
        living = [person for person in self.characters if person["unit"].isAlive]
        if not living:
            self.say("Your whole team has been defeated.")
            return

        for enemy in self.enemies:
            if not enemy.isAlive or enemy.is_summon:
                continue
            target = self.player if self.player["unit"].isAlive else living[0]
            distance = abs(target["x"] - enemy.x) + abs(target["y"] - enemy.y)
            if distance <= 1:
                protection = sum(
                    Test_object.protection[item]
                    for item in target["unit"].inventory
                )
                damage = max(1, enemy.damage - protection)
                target["unit"]._health = max(0, target["unit"]._health - damage)
                if target["unit"]._health == 0:
                    target["unit"].isAlive = False
                    living.remove(target)
                    self.say(f"{target['name']} was knocked out!")
                    if not living:
                        self.say("Your whole team has been defeated.")
                        return
                else:
                    self.say(f"{enemy.name} hit {target['name']} for {damage} damage.")
                continue

            self.move_toward(enemy, target)

    def draw(self, jumping=False):
        if self.colors:
            print("\033[2J\033[H", end="")
        print(self.color("  GREEN MEADOW", "1;92"))
        print("  +" + "-" * self.width + "+")
        for y in range(self.height):
            row = []
            for x in range(self.width):
                person = next((p for p in self.characters if (p["x"], p["y"]) == (x, y)), None)
                enemy = next((e for e in self.enemies if e.isAlive and (e.x, e.y) == (x, y)), None)
                if person:
                    icon = "^" if jumping and person is self.player else person["icon"]
                    row.append(self.color(icon, "1;" + person["color"]))
                elif enemy:
                    row.append(self.color("!", "1;91"))
                elif (x, y) in self.trees:
                    row.append(self.color("T", "33"))
                elif (x, y) in self.rocks:
                    row.append(self.color("o", "37"))
                elif (x, y) in self.water:
                    row.append(self.color("~", "94"))
                elif (x, y) in self.flowers:
                    row.append(self.color("*", "93"))
                else:
                    row.append(self.color("," if (x * 7 + y * 11) % 13 == 0 else ".", "32"))
            print("  |" + "".join(row) + "|")
        print("  +" + "-" * self.width + "+")
        print("  Heroes: " + "   ".join(
            self.color(person["icon"] + " " + person["name"], "1;" + person["color"])
            for person in self.characters))
        print("  Playing as: " + self.player["name"])
        for message in self.messages:
            print("  " + message)
        print("  Move: W/A/S/D   Jump: J   Chat: C   Switch: 1/2/3   Quit: Q")

    def run(self):
        directions = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}
        while True:
            self.draw()
            try:
                command = input("  > ").strip().lower()
            except EOFError:
                return
            if command in ("q", "quit"):
                return
            if command in directions:
                self.move(*directions[command])
            elif command in ("j", "jump"):
                self.jump()
            elif command in ("c", "chat"):
                try:
                    self.chat(input("  Say something: "))
                except EOFError:
                    return
            elif command in ("1", "2", "3"):
                self.active = int(command) - 1
            else:
                self.say("Use W/A/S/D to walk, J to jump, C to chat, or Q to quit.")


class TkinterGame:
    cell_size = 26
    map_top = 30

    def __init__(self):
        self.game = TerminalGame()
        self.root = tk.Tk()
        self.root.title("Greenhaven Meadow")
        self.root.configure(bg="#193526")
        self.root.resizable(False, False)
        self.root.geometry("1000x650")
        self.jumping = False

        tk.Label(
            self.root, text="GREENHAVEN MEADOW",
            font=("Segoe UI", 19, "bold"), fg="#d8ffd1", bg="#193526",
        ).pack(pady=(10, 0))
        tk.Label(
            self.root, text="Explore the grasslands with your team",
            font=("Segoe UI", 10), fg="#a9c8ac", bg="#193526",
        ).pack(pady=(0, 5))

        canvas_width = self.game.width * self.cell_size
        canvas_height = self.game.height * self.cell_size + self.map_top
        self.canvas = tk.Canvas(
            self.root, width=canvas_width, height=canvas_height,
            bg="#75c75d", highlightthickness=0,
        )
        self.canvas.pack(padx=18, pady=4)
        self.canvas.bind("<Button-1>", self.canvas_click)

        self.status = tk.Label(
            self.root, font=("Segoe UI", 10, "bold"),
            fg="#efffe9", bg="#193526",
        )
        self.status.pack(pady=(3, 0))
        self.chat_log = tk.Label(
            self.root, font=("Segoe UI", 9), fg="#d2e6d3",
            bg="#193526", wraplength=950, justify="left",
        )
        self.chat_log.pack(pady=3)

        character_row = tk.Frame(self.root, bg="#193526")
        character_row.pack(pady=2)
        for index, person in enumerate(self.game.characters):
            tk.Button(
                character_row,
                text=f"{person['icon']}  {person['name']}",
                command=lambda selected=index: self.select_character(selected),
                bg="#315c40", fg="white", activebackground="#4a805b",
                activeforeground="white", relief="flat", padx=12,
            ).pack(side="left", padx=5)

        controls = tk.Frame(self.root, bg="#193526")
        controls.pack(pady=(2, 8))
        for label, direction in (
            ("UP", (0, -1)), ("LEFT", (-1, 0)),
            ("DOWN", (0, 1)), ("RIGHT", (1, 0)),
        ):
            tk.Button(
                controls, text=label, command=lambda move=direction: self.walk(*move),
                bg="#426b4c", fg="white", activebackground="#588761",
                activeforeground="white", relief="flat", padx=8,
            ).pack(side="left", padx=3)
        tk.Button(
            controls, text="JUMP", command=self.jump,
            bg="#7754a5", fg="white", activebackground="#9572c1",
            activeforeground="white", relief="flat", padx=12,
        ).pack(side="left", padx=8)
        tk.Button(
            controls, text="ARMORY", command=self.open_shop,
            bg="#9a713b", fg="white", activebackground="#bb8a4d",
            activeforeground="white", relief="flat", padx=10,
        ).pack(side="left", padx=3)
        tk.Button(
            controls, text="RAISE DEAD", command=self.raise_dead,
            bg="#63418c", fg="white", activebackground="#8060a9",
            activeforeground="white", relief="flat", padx=10,
        ).pack(side="left", padx=3)

        chat_row = tk.Frame(self.root, bg="#193526")
        chat_row.pack(pady=(0, 9))
        self.chat_entry = tk.Entry(
            chat_row, width=48, font=("Segoe UI", 10),
            bg="#eef6ed", fg="#193526",
        )
        self.chat_entry.pack(side="left", padx=4)
        self.chat_entry.bind("<Return>", self.send_chat)
        tk.Button(
            chat_row, text="Send chat", command=self.send_chat,
            bg="#317a70", fg="white", activebackground="#43998a",
            activeforeground="white", relief="flat", padx=10,
        ).pack(side="left", padx=4)

        self.root.bind("<KeyPress>", self.on_key)
        self.draw()
        self.root.after(650, self.enemy_turn)

    def tile_center(self, x, y):
        return (
            x * self.cell_size + self.cell_size / 2,
            self.map_top + y * self.cell_size + self.cell_size / 2,
        )

    def draw_terrain(self):
        for y in range(self.game.height):
            for x in range(self.game.width):
                left = x * self.cell_size
                top = self.map_top + y * self.cell_size
                green = "#78ca60" if (x * 7 + y * 11) % 4 else "#73c15b"
                self.canvas.create_rectangle(
                    left, top, left + self.cell_size, top + self.cell_size,
                    fill=green, outline="",
                )
                if (x * 7 + y * 11) % 13 == 0:
                    self.canvas.create_line(
                        left + 6, top + 18, left + 9, top + 13,
                        fill="#5daa4b", width=2,
                    )

        for x, y in self.game.water:
            cx, cy = self.tile_center(x, y)
            half = self.cell_size / 2
            self.canvas.create_rectangle(
                cx - half, cy - half, cx + half, cy + half,
                fill="#58afd0", outline="#72c4dc",
            )
            self.canvas.create_arc(
                cx - 8, cy - 3, cx + 7, cy + 5,
                start=15, extent=145, style="arc", outline="#c1f3eb", width=2,
            )

        for x, y in self.game.flowers:
            cx, cy = self.tile_center(x, y)
            self.canvas.create_line(cx, cy + 7, cx, cy, fill="#39894a", width=2)
            self.canvas.create_oval(
                cx - 4, cy - 5, cx + 4, cy + 3,
                fill="#ffe36e", outline="#fff4b1",
            )
            self.canvas.create_oval(
                cx - 2, cy - 3, cx + 2, cy + 1,
                fill="#df78b5", outline="",
            )

        for x, y in self.game.rocks:
            cx, cy = self.tile_center(x, y)
            self.canvas.create_oval(
                cx - 10, cy - 8, cx + 10, cy + 8,
                fill="#8b9991", outline="#65746c", width=2,
            )
            self.canvas.create_line(
                cx - 4, cy - 3, cx + 1, cy - 5,
                fill="#c7d0ca", width=2,
            )

        for x, y in self.game.trees:
            cx, cy = self.tile_center(x, y)
            self.canvas.create_rectangle(
                cx - 4, cy + 1, cx + 4, cy + 12,
                fill="#805330", outline="#684122",
            )
            self.canvas.create_oval(
                cx - 13, cy - 13, cx + 13, cy + 9,
                fill="#28794b", outline="#1c643b", width=2,
            )
            self.canvas.create_oval(
                cx - 8, cy - 15, cx + 8, cy + 1,
                fill="#399653", outline="",
            )

    def draw_character(self, person):
        cx, cy = self.tile_center(person["x"], person["y"])
        offset = 12 if self.jumping and person is self.game.player else 0
        cy -= offset
        palettes = {
            "Knight": ("#2862bd", "#f0c79e", "#dce5eb"),
            "Medic": ("#f0f3e8", "#e7b994", "#d84e57"),
            "Necromancer": ("#613b91", "#d8c6b5", "#252438"),
        }
        body, skin, detail = palettes[person["name"]]

        if person is self.game.player:
            self.canvas.create_rectangle(
                cx - 12, cy - 16, cx + 12, cy + 15,
                outline="#fff5a8", width=2,
            )
        self.canvas.create_oval(
            cx - 8, cy + 8 + offset, cx + 8, cy + 12 + offset,
            fill="#528344", outline="",
        )
        self.canvas.create_line(
            cx - 4, cy + 4, cx - 5, cy + 10,
            fill="#493b35", width=3,
        )
        self.canvas.create_line(
            cx + 4, cy + 4, cx + 5, cy + 10,
            fill="#493b35", width=3,
        )
        self.canvas.create_oval(
            cx - 7, cy - 4, cx + 7, cy + 8,
            fill=body, outline="#344237",
        )
        self.canvas.create_oval(
            cx - 6, cy - 14, cx + 6, cy - 2,
            fill=skin, outline="#604b42",
        )
        self.canvas.create_oval(
            cx - 4, cy - 10, cx - 2, cy - 8,
            fill="#29251f", outline="",
        )
        self.canvas.create_oval(
            cx + 2, cy - 10, cx + 4, cy - 8,
            fill="#29251f", outline="",
        )

        if person["name"] == "Knight":
            self.canvas.create_arc(
                cx - 7, cy - 17, cx + 7, cy - 4,
                start=0, extent=180, style="pieslice",
                fill=detail, outline="#87959e",
            )
            self.canvas.create_line(
                cx + 7, cy - 3, cx + 13, cy - 11,
                fill="#d9e2e8", width=3,
            )
        elif person["name"] == "Medic":
            self.canvas.create_rectangle(
                cx - 1, cy - 1, cx + 2, cy + 5,
                fill=detail, outline="",
            )
            self.canvas.create_rectangle(
                cx - 4, cy + 1, cx + 5, cy + 3,
                fill=detail, outline="",
            )
        else:
            self.canvas.create_arc(
                cx - 8, cy - 17, cx + 8, cy - 1,
                start=0, extent=180, style="pieslice",
                fill=detail, outline="#171522",
            )
            self.canvas.create_line(
                cx + 9, cy + 7, cx + 9, cy - 14,
                fill="#513f36", width=2,
            )
            self.canvas.create_oval(
                cx + 6, cy - 18, cx + 12, cy - 12,
                fill="#aa8be8", outline="#e0cfff",
            )

        self.canvas.create_text(
            cx, cy + 18, text=person["name"],
            font=("Segoe UI", 8, "bold"), fill="#173322",
        )

    def draw_enemy(self, enemy):
        cx, cy = self.tile_center(enemy.x, enemy.y)
        if enemy.is_summon:
            color = "#8c78b4"
        elif enemy.is_boss:
            color = "#572a35"
        else:
            colors = {"Slime": "#55a94d", "Goblin": "#bb5548", "Wolf": "#8a8d98"}
            color = colors.get(enemy.name, "#bb5548")
        size = 14 if enemy.is_boss else 10
        self.canvas.create_oval(
            cx - size, cy - 5, cx + size, cy + 11,
            fill=color, outline="#4a2635" if enemy.is_boss else "#4a3834", width=2,
        )
        self.canvas.create_oval(
            cx - size + 2, cy - 15, cx + size - 2, cy,
            fill=color, outline="#4a2635" if enemy.is_boss else "#4a3834", width=2,
        )
        self.canvas.create_polygon(
            cx - 6, cy - 10, cx - size - 1, cy - 18, cx - 3, cy - 13,
            fill="#f3d37a", outline="#59402d",
        )
        self.canvas.create_polygon(
            cx + 6, cy - 10, cx + size + 1, cy - 18, cx + 3, cy - 13,
            fill="#f3d37a", outline="#59402d",
        )
        self.canvas.create_oval(
            cx - 4, cy - 9, cx - 2, cy - 7,
            fill="#a8e7ff" if enemy.is_summon else "white", outline="",
        )
        self.canvas.create_oval(
            cx + 2, cy - 9, cx + 4, cy - 7,
            fill="#a8e7ff" if enemy.is_summon else "white", outline="",
        )
        bar_width = 32 if enemy.is_boss else 22
        self.canvas.create_rectangle(
            cx - bar_width / 2, cy - 22, cx + bar_width / 2, cy - 19,
            fill="#552f32", outline="",
        )
        health_width = bar_width * enemy._health / enemy.max_health
        self.canvas.create_rectangle(
            cx - bar_width / 2, cy - 22, cx - bar_width / 2 + health_width, cy - 19,
            fill="#bba7f1" if enemy.is_summon else "#ed5048", outline="",
        )
        self.canvas.create_text(
            cx, cy + 15, text=f"Undead {enemy.name}" if enemy.is_summon else enemy.name,
            font=("Segoe UI", 7, "bold"), fill="#482b2b",
        )

    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_text(
            12, 8, anchor="w",
            text=f"WAVE {self.game.wave}  |  WASD move  |  Space jump  |  Left-click enemy to attack",
            font=("Segoe UI", 10, "bold"), fill="#244b2c",
        )
        self.draw_terrain()
        for enemy in self.game.enemies:
            if enemy.isAlive:
                self.draw_enemy(enemy)
        for person in self.game.characters:
            self.draw_character(person)

        person = self.game.player
        unit = person["unit"]
        inventory = ", ".join(unit.inventory) if unit.inventory else "none"
        summons = sum(summon.isAlive for summon in Necromancer_Object.summons)
        self.status.config(
            text=f"Playing as {person['name']}   |   HP {unit.get_health()}"
                 f"   |   Damage {unit.damage}   |   Coins {unit.balance}"
                 f"   |   Armor: {inventory}   |   Undead {summons}/{Necromancer_Object.summon_max_capacity}"
        )
        self.chat_log.config(text="   ".join(self.game.messages[-3:]))

    def walk(self, dx, dy):
        if self.jumping:
            return
        if not self.game.player["unit"].isAlive:
            self.game.say("That hero is knocked out. Switch to a teammate.")
            self.draw()
            return
        self.game.move(dx, dy)
        self.draw()

    def jump(self):
        if self.jumping:
            return
        if not self.game.player["unit"].isAlive:
            self.game.say("That hero is knocked out. Switch to a teammate.")
            self.draw()
            return
        dx, dy = self.game.facing
        person = self.game.player
        middle = (person["x"] + dx, person["y"] + dy)
        landing = (person["x"] + 2 * dx, person["y"] + 2 * dy)
        if (self.game.blocked(*middle) or self.game.blocked(*landing)
                or self.game.occupied(*middle, person)
                or self.game.occupied(*landing, person)):
            self.game.say("There's no room to jump that way.")
            self.draw()
            return

        self.jumping = True
        person["x"], person["y"] = middle
        self.draw()
        self.root.after(110, lambda: self.finish_jump(person, landing))

    def finish_jump(self, person, landing):
        person["x"], person["y"] = landing
        self.draw()
        self.root.after(110, self.land_jump)

    def land_jump(self):
        self.jumping = False
        self.game.say(f"{self.game.player['name']} landed safely.")
        self.draw()

    def select_character(self, index):
        if not self.game.characters[index]["unit"].isAlive:
            self.game.say("That hero is knocked out.")
            self.draw()
            return
        self.game.active = index
        self.draw()
        self.refresh_shop()

    def canvas_click(self, event):
        self.canvas.focus_set()
        candidates = []
        for enemy in self.game.enemies:
            if not enemy.isAlive or enemy.is_summon:
                continue
            cx, cy = self.tile_center(enemy.x, enemy.y)
            dx, dy = abs(event.x - cx), abs(event.y - cy)
            if dx <= (19 if enemy.is_boss else 15) and dy <= 24:
                candidates.append((dx * dx + dy * dy, enemy))
        enemy = min(candidates, default=(None, None), key=lambda candidate: candidate[0])[1]
        if enemy is None:
            return
        self.attack(enemy)

    def attack(self, enemy):
        attacker = self.game.player["unit"]
        if not attacker.isAlive:
            self.game.say("That hero is knocked out. Switch to a teammate.")
            self.draw()
            return
        self.game.focus_enemy = enemy
        distance = abs(enemy.x - self.game.player["x"]) + abs(enemy.y - self.game.player["y"])
        attack_range = {"Knight": 1, "Medic": 2, "Necromancer": 4}
        reach = attack_range[self.game.player["name"]]
        if distance > reach:
            self.game.say(f"Move closer to attack {enemy.name}.")
            self.draw()
            return

        damage = attacker.atacks(enemy, attacker.damage)
        if enemy.isAlive:
            self.game.say(f"{self.game.player['name']} hit {enemy.name} for {damage} damage.")
        else:
            self.game.say(f"{enemy.name} defeated! +50 coins.")
            self.game.advance_wave_if_cleared()
        self.draw()

    def enemy_turn(self):
        if not self.root.winfo_exists():
            return
        self.game.allies_act()
        self.game.enemies_act()
        self.game.advance_wave_if_cleared()
        if not self.game.player["unit"].isAlive:
            next_hero = next(
                (index for index, person in enumerate(self.game.characters)
                 if person["unit"].isAlive),
                None,
            )
            if next_hero is not None:
                self.game.active = next_hero
                self.game.say(f"{self.game.player['name']} joins the fight!")
        self.draw()
        self.refresh_shop()
        self.root.title(f"Greenhaven Meadow - Wave {self.game.wave}")
        if (any(enemy.isAlive for enemy in self.game.enemies)
                and any(person["unit"].isAlive for person in self.game.characters)):
            self.root.after(650, self.enemy_turn)

    def raise_dead(self):
        if self.game.player["unit"] is not Necromancer_Object:
            self.game.say("Switch to the Necromancer to raise the dead.")
            self.draw()
            return
        if not Necromancer_Object.isAlive:
            self.game.say("The Necromancer is knocked out.")
            self.draw()
            return
        corpse = next(
            (enemy for enemy in reversed(self.game.enemies)
             if not enemy.isAlive and not enemy.is_summon),
            None,
        )
        if corpse is None:
            self.game.say("There are no defeated enemies to raise.")
            self.draw()
            return
        _, message = Necromancer_Object.Arise(corpse)
        self.game.say(message)
        self.draw()

    def open_shop(self):
        if getattr(self, "shop_window", None) is not None:
            if self.shop_window.winfo_exists():
                self.shop_window.lift()
                self.refresh_shop()
                return

        self.shop_window = tk.Toplevel(self.root)
        self.shop_window.title("Armor Shop")
        self.shop_window.configure(bg="#193526")
        self.shop_window.resizable(False, False)
        tk.Label(
            self.shop_window, text="ARMOR SHOP",
            font=("Segoe UI", 15, "bold"), fg="#fff0bd", bg="#193526",
        ).pack(padx=18, pady=(14, 4))
        self.shop_coins = tk.Label(
            self.shop_window, fg="#e1f4d8", bg="#193526",
            font=("Segoe UI", 10, "bold"),
        )
        self.shop_coins.pack(pady=4)
        self.shop_inventory = tk.Label(
            self.shop_window, fg="#c5dac4", bg="#193526",
            font=("Segoe UI", 9),
        )
        self.shop_inventory.pack(pady=3)
        self.shop_buttons = {}
        for item, price in Test_object.armory.items():
            button = tk.Button(
                self.shop_window,
                text=f"{item}  -  {price} coins  (+{Test_object.protection[item]} armor)",
                command=lambda selected=item: self.purchase_item(selected),
                bg="#426b4c", fg="white", activebackground="#588761",
                activeforeground="white", relief="flat", padx=10,
            )
            button.pack(fill="x", padx=14, pady=3)
            self.shop_buttons[item] = button
        self.refresh_shop()

    def refresh_shop(self):
        if not hasattr(self, "shop_window") or not self.shop_window.winfo_exists():
            return
        unit = self.game.player["unit"]
        self.shop_coins.config(text=f"{self.game.player['name']}'s coins: {unit.balance}")
        owned = ", ".join(unit.inventory) if unit.inventory else "none"
        self.shop_inventory.config(text=f"Owned armor: {owned}")
        for item, button in self.shop_buttons.items():
            disabled = item in unit.inventory or unit.balance < Test_object.armory[item]
            button.config(state="disabled" if disabled else "normal")

    def purchase_item(self, item):
        success, message = Test_object.buy_item(self.game.player["unit"], item)
        self.game.say(message)
        self.refresh_shop()
        self.draw()

    def send_chat(self, event=None):
        self.game.chat(self.chat_entry.get())
        self.chat_entry.delete(0, tk.END)
        self.draw()

    def on_key(self, event):
        if event.widget is self.chat_entry:
            return
        key = event.keysym.lower()
        directions = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}
        if key in directions:
            self.walk(*directions[key])
        elif key == "space":
            self.jump()
        elif key == "e":
            self.raise_dead()
        elif key in ("1", "2", "3"):
            self.select_character(int(key) - 1)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if "--terminal" in sys.argv:
        TerminalGame().run()
    else:
        TkinterGame().run()
