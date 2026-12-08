(() => {
  "use strict";

  const TILE = 28;
  const MAP_TOP = 36;
  const WIDTH = 36;
  const HEIGHT = 14;
  const MAP_WIDTH = WIDTH * TILE;
  const MAP_HEIGHT = MAP_TOP + HEIGHT * TILE;
  const HEROES = [
    { name: "Knight", role: "Brave guardian", icon: "K", color: "#e5bd69", hp: 100, damage: 20, range: 1 },
    { name: "Medic", role: "Kind healer", icon: "M", color: "#70d5d0", hp: 500, damage: 10, range: 2 },
    { name: "Necromancer", role: "Quiet spellcaster", icon: "N", color: "#c29cec", hp: 500, damage: 20, range: 4 },
  ];
  const ARMOR = [
    { name: "Helmet", cost: 20, protection: 2 },
    { name: "Chestplate", cost: 25, protection: 5 },
    { name: "Leggings", cost: 20, protection: 3 },
    { name: "Boots", cost: 15, protection: 1 },
  ];
  const DIRECTION_KEYS = {
    w: [0, -1], arrowup: [0, -1],
    a: [-1, 0], arrowleft: [-1, 0],
    s: [0, 1], arrowdown: [0, 1],
    d: [1, 0], arrowright: [1, 0],
  };
  const TALK = {
    Knight: ["I'll keep watch while we explore.", "Ready when you are!"],
    Medic: ["Everyone looking healthy?", "I brought extra bandages!"],
    Necromancer: ["Even the shadows feel calm here.", "The flowers are surprisingly nice."],
  };

  class MeadowGame {
    constructor() {
      this.canvas = document.getElementById("world");
      this.ctx = this.canvas.getContext("2d");
      this.characters = HEROES.map((hero, index) => ({
        ...hero,
        x: [4, 7, 10][index],
        y: 6,
        health: hero.hp,
        maxHealth: hero.hp,
        coins: 0,
        armor: [],
        alive: true,
        facing: [1, 0],
        lastHeal: -Infinity,
      }));
      this.active = 0;
      this.wave = 1;
      this.focusEnemy = null;
      this.lastSummon = -Infinity;
      this.summonCooldown = 5000;
      this.summonLimit = 5;
      this.enemies = [
        this.makeEnemy("Slime", 40, 7, 19, 6),
        this.makeEnemy("Goblin", 55, 9, 28, 8),
        this.makeEnemy("Wolf", 45, 8, 32, 5),
      ];
      this.trees = new Set(["3,3", "14,2", "25,4", "32,3", "5,11", "30,11"]);
      this.rocks = new Set(["17,10", "18,10", "27,8"]);
      this.water = new Set([
        "22,2", "23,2", "21,3", "22,3", "23,3", "24,3", "22,4", "23,4",
      ]);
      this.flowers = new Set(["8,2", "9,2", "12,9", "24,7", "15,12"]);
      this.messages = [];
      this.over = false;
      this.jumpOffset = 0;
      this.toastTimer = null;
      this.lastTick = performance.now();

      this.cacheElements();
      this.bindEvents();
      this.say("Welcome to Greenhaven. Left-click an enemy to set your party's target.");
      this.render();
      this.timer = window.setInterval(() => this.tick(), 700);
      window.meadowGame = this;
    }

    cacheElements() {
      this.heroName = document.getElementById("hero-name");
      this.heroRole = document.getElementById("hero-role");
      this.heroEmblem = document.getElementById("hero-emblem");
      this.heroHealthText = document.getElementById("hero-health-text");
      this.heroHealthBar = document.getElementById("hero-health-bar");
      this.heroDamage = document.getElementById("hero-damage");
      this.heroCoins = document.getElementById("hero-coins");
      this.heroWave = document.getElementById("hero-wave");
      this.heroArmor = document.getElementById("hero-armor");
      this.partyList = document.getElementById("party-list");
      this.chatLog = document.getElementById("chat-log");
      this.chatInput = document.getElementById("chat-input");
      this.shopDialog = document.getElementById("shop-dialog");
      this.toast = document.getElementById("toast");
    }

    bindEvents() {
      this.canvas.addEventListener("click", (event) => this.onCanvasClick(event));
      document.getElementById("chat-form").addEventListener("submit", (event) => {
        event.preventDefault();
        this.sendChat();
      });
      document.getElementById("heal-button").addEventListener("click", () => this.healParty());
      document.getElementById("raise-button").addEventListener("click", () => this.raiseDead());
      document.getElementById("shop-button").addEventListener("click", () => this.openShop());
      document.getElementById("jump-button").addEventListener("click", () => this.jump());
      document.getElementById("close-shop").addEventListener("click", () => this.shopDialog.close());
      document.querySelectorAll("[data-move]").forEach((button) => {
        button.addEventListener("click", () => {
          const [dx, dy] = button.dataset.move.split(",").map(Number);
          this.movePlayer(dx, dy);
        });
      });
      window.addEventListener("keydown", (event) => this.onKeyDown(event));
      window.addEventListener("resize", () => this.drawWorld());
    }

    get player() {
      return this.characters[this.active];
    }

    get activeSummons() {
      return this.enemies.filter((enemy) => enemy.alive && enemy.isSummon);
    }

    makeEnemy(name, health, damage, x, y, isBoss = false) {
      return {
        name, health, maxHealth: health, damage, x, y,
        alive: true, isBoss, isSummon: false,
      };
    }

    key(x, y) {
      return `${x},${y}`;
    }

    blocked(x, y) {
      const tile = this.key(x, y);
      return x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT
        || this.trees.has(tile) || this.rocks.has(tile) || this.water.has(tile);
    }

    occupied(x, y, moving) {
      return this.characters.some((person) => person !== moving && person.alive && person.x === x && person.y === y)
        || this.enemies.some((enemy) => enemy !== moving && enemy.alive && enemy.x === x && enemy.y === y);
    }

    distance(a, b) {
      return Math.abs(a.x - b.x) + Math.abs(a.y - b.y);
    }

    say(message, speaker = "Meadow") {
      this.messages.push({ message, speaker });
      if (this.messages.length > 40) this.messages.shift();
      const line = document.createElement("p");
      const name = document.createElement("span");
      name.className = "speaker";
      name.textContent = `${speaker}: `;
      line.append(name, document.createTextNode(message));
      this.chatLog.append(line);
      while (this.chatLog.children.length > 18) this.chatLog.firstElementChild.remove();
      this.chatLog.scrollTop = this.chatLog.scrollHeight;
      this.showToast(message);
    }

    showToast(message) {
      this.toast.textContent = message;
      this.toast.classList.add("visible");
      window.clearTimeout(this.toastTimer);
      this.toastTimer = window.setTimeout(() => this.toast.classList.remove("visible"), 2100);
    }

    movePlayer(dx, dy) {
      if (this.over || !this.player.alive) return;
      const person = this.player;
      person.facing = [dx, dy];
      const x = person.x + dx;
      const y = person.y + dy;
      if (this.blocked(x, y) || this.occupied(x, y, person)) {
        this.showToast("There's something in the way.");
        return;
      }
      person.x = x;
      person.y = y;
      this.render();
    }

    jump() {
      if (this.over || !this.player.alive) return;
      const [dx, dy] = this.player.facing;
      const middle = { x: this.player.x + dx, y: this.player.y + dy };
      const landing = { x: this.player.x + 2 * dx, y: this.player.y + 2 * dy };
      if (this.blocked(middle.x, middle.y) || this.blocked(landing.x, landing.y)
        || this.occupied(middle.x, middle.y, this.player)
        || this.occupied(landing.x, landing.y, this.player)) {
        this.showToast("There's no room to jump that way.");
        return;
      }
      this.player.x = landing.x;
      this.player.y = landing.y;
      const started = performance.now();
      const animate = (now) => {
        const progress = Math.min(1, (now - started) / 260);
        this.jumpOffset = Math.sin(progress * Math.PI) * 15;
        this.drawWorld();
        if (progress < 1) window.requestAnimationFrame(animate);
        else this.jumpOffset = 0;
      };
      window.requestAnimationFrame(animate);
      this.updateUI();
    }

    moveToward(mover, target) {
      const steps = [[0, -1], [1, 0], [0, 1], [-1, 0]]
        .map(([dx, dy]) => ({ x: mover.x + dx, y: mover.y + dy }))
        .sort((a, b) => this.distance(a, target) - this.distance(b, target));
      const destination = steps.find((point) =>
        !this.blocked(point.x, point.y) && !this.occupied(point.x, point.y, mover));
      if (!destination) return false;
      mover.x = destination.x;
      mover.y = destination.y;
      return true;
    }

    aliveEnemies() {
      return this.enemies.filter((enemy) => enemy.alive && !enemy.isSummon);
    }

    focusedTarget(hostiles = this.aliveEnemies()) {
      if (!hostiles.length) return null;
      if (this.focusEnemy && hostiles.includes(this.focusEnemy)) return this.focusEnemy;
      const hero = this.player.alive
        ? this.player
        : this.characters.find((person) => person.alive);
      if (!hero) return hostiles[0];
      return hostiles.reduce((closest, enemy) =>
        this.distance(enemy, hero) < this.distance(closest, hero) ? enemy : closest);
    }

    attack(attacker, target, damage, rewardTo = attacker) {
      if (!attacker.alive || !target.alive) return false;
      target.health = Math.max(0, target.health - damage);
      if (target.health === 0) {
        target.alive = false;
        if (!target.isSummon) {
          rewardTo.coins += 50;
          this.say(`${target.name} defeated! +50 coins.`, rewardTo.name);
        }
        if (this.focusEnemy === target) this.focusEnemy = null;
        return true;
      }
      return false;
    }

    onCanvasClick(event) {
      const rect = this.canvas.getBoundingClientRect();
      const x = (event.clientX - rect.left) * this.canvas.width / rect.width;
      const y = (event.clientY - rect.top) * this.canvas.height / rect.height;
      const target = this.enemies
        .filter((enemy) => enemy.alive && !enemy.isSummon)
        .map((enemy) => ({
          enemy,
          distance: Math.hypot(
            x - (enemy.x * TILE + TILE / 2),
            y - (MAP_TOP + enemy.y * TILE + TILE / 2),
          ),
        }))
        .filter(({ enemy, distance }) => distance <= (enemy.isBoss ? 30 : 23))
        .sort((a, b) => a.distance - b.distance)[0]?.enemy;
      if (target) this.playerAttack(target);
    }

    playerAttack(target) {
      if (!this.player.alive) return;
      this.focusEnemy = target;
      const distance = this.distance(this.player, target);
      if (distance > this.player.range) {
        this.say(`Move closer to attack ${target.name}.`);
        return;
      }
      const killed = this.attack(this.player, target, this.player.damage);
      if (!killed) this.say(`You hit ${target.name} for ${this.player.damage} damage.`, this.player.name);
      this.afterCombatAction();
    }

    afterCombatAction() {
      if (!this.aliveEnemies().length) this.advanceWave();
      this.render();
    }

    switchHero(index) {
      const person = this.characters[index];
      if (!person || !person.alive) {
        this.showToast("That hero is knocked out.");
        return;
      }
      this.active = index;
      this.say(`Now playing as ${person.name}.`, "Party");
      this.render();
    }

    healParty() {
      if (!this.player.alive || this.player.name !== "Medic") {
        this.showToast("Switch to the Medic to heal your party.");
        return;
      }
      const now = performance.now();
      if (now - this.player.lastHeal < 5000) {
        this.showToast("The healing ability is recharging.");
        return;
      }
      const target = this.characters
        .filter((person) => person.alive && person.health < person.maxHealth)
        .sort((a, b) => a.health / a.maxHealth - b.health / b.maxHealth)[0];
      if (!target) {
        this.showToast("Everyone is already at full health.");
        return;
      }
      const healed = Math.min(25, target.maxHealth - target.health);
      target.health += healed;
      this.player.lastHeal = now;
      this.say(`${target.name} healed for ${healed} HP.`, "Medic");
      this.render();
    }

    raiseDead() {
      if (this.player.name !== "Necromancer" || !this.player.alive) {
        this.showToast("Switch to the Necromancer to raise the dead.");
        return;
      }
      const now = performance.now();
      const remaining = this.summonCooldown - (now - this.lastSummon);
      if (remaining > 0) {
        this.showToast(`Necromancy recharges in ${Math.ceil(remaining / 1000)} seconds.`);
        return;
      }
      if (this.activeSummons.length >= this.summonLimit) {
        this.showToast("Your undead team is at full capacity.");
        return;
      }
      const corpse = [...this.enemies].reverse().find((enemy) => !enemy.alive && !enemy.isSummon);
      if (!corpse) {
        this.showToast("There are no defeated enemies to raise.");
        return;
      }
      corpse.alive = true;
      corpse.isSummon = true;
      corpse.health = Math.max(1, Math.floor(corpse.maxHealth / 3));
      corpse.damage = 5;
      this.lastSummon = now;
      this.say(`${corpse.name} rises as your undead ally!`, "Necromancer");
      this.render();
    }

    openShop() {
      this.renderShop();
      if (!this.shopDialog.open) this.shopDialog.showModal();
    }

    renderShop() {
      const hero = this.player;
      document.getElementById("shop-coins").textContent = hero.coins;
      const items = document.getElementById("shop-items");
      items.replaceChildren();
      for (const item of ARMOR) {
        const row = document.createElement("div");
        row.className = "shop-item";
        const description = document.createElement("div");
        const name = document.createElement("strong");
        name.textContent = item.name;
        const detail = document.createElement("small");
        detail.textContent = `Reduces each hit by ${item.protection} · ${item.cost} coins`;
        description.append(name, detail);
        const button = document.createElement("button");
        const owned = hero.armor.includes(item.name);
        button.textContent = owned ? "Owned" : "Buy";
        button.disabled = owned || hero.coins < item.cost;
        button.addEventListener("click", () => this.buyArmor(item));
        row.append(description, button);
        items.append(row);
      }
    }

    buyArmor(item) {
      const hero = this.player;
      if (hero.armor.includes(item.name)) {
        this.showToast(`You already own ${item.name}.`);
      } else if (hero.coins < item.cost) {
        this.showToast(`You need ${item.cost} coins to buy ${item.name}.`);
      } else {
        hero.coins -= item.cost;
        hero.armor.push(item.name);
        this.say(`Bought ${item.name}.`, "Armory");
      }
      this.renderShop();
      this.render();
    }

    armorProtection(hero) {
      return hero.armor.reduce((total, name) =>
        total + (ARMOR.find((item) => item.name === name)?.protection || 0), 0);
    }

    sendChat() {
      const text = this.chatInput.value.trim();
      if (!text) return;
      this.chatInput.value = "";
      this.say(text.slice(0, 48), "You");
      const friends = this.characters
        .filter((person) => person !== this.player && person.alive && this.distance(person, this.player) <= 5)
        .sort((a, b) => this.distance(a, this.player) - this.distance(b, this.player));
      if (friends.length) {
        const friend = friends[0];
        const lines = TALK[friend.name];
        this.say(lines[Math.floor(Math.random() * lines.length)], friend.name);
      } else {
        this.say("Your voice carries softly across the meadow.", "Meadow");
      }
    }

    tick() {
      if (this.over) return;
      this.alliesAct();
      this.enemiesAct();
      if (!this.characters.some((person) => person.alive)) {
        this.over = true;
        this.say("Your party has fallen. Refresh the page to try again.", "Meadow");
        this.render();
        return;
      }
      if (!this.player.alive) {
        const next = this.characters.findIndex((person) => person.alive);
        if (next >= 0) {
          this.active = next;
          this.say(`${this.player.name} joins the fight.`, "Party");
        }
      }
      this.advanceWave();
      this.render();
    }

    alliesAct() {
      let hostiles = this.aliveEnemies();
      for (const ally of this.characters) {
        if (ally === this.player || !ally.alive) continue;

        if (ally.name === "Medic" && this.player.name !== "Medic") {
          const wounded = this.characters
            .filter((person) => person.alive && person.health < person.maxHealth)
            .sort((a, b) => a.health / a.maxHealth - b.health / b.maxHealth)[0];
          if (wounded && performance.now() - ally.lastHeal >= 5000) {
            const healed = Math.min(25, wounded.maxHealth - wounded.health);
            wounded.health += healed;
            ally.lastHeal = performance.now();
            this.say(`${wounded.name} healed for ${healed} HP.`, "Medic");
          } else {
            this.moveToward(ally, this.player);
          }
          continue;
        }

        hostiles = this.aliveEnemies();
        const target = this.focusedTarget(hostiles);
        if (!target) continue;
        if (this.distance(ally, target) <= ally.range) {
          const killed = this.attack(ally, target, ally.damage);
          if (!killed) this.say(`${ally.name} hit ${target.name} for ${ally.damage} damage.`, ally.name);
        } else {
          this.moveToward(ally, target);
        }
      }

      const necromancer = this.characters.find((person) => person.name === "Necromancer");
      for (const summon of this.activeSummons) {
        hostiles = this.aliveEnemies();
        const target = this.focusedTarget(hostiles);
        if (!target) break;
        if (this.distance(summon, target) <= 1) {
          const killed = this.attack(summon, target, summon.damage, necromancer);
          if (!killed) this.say(`Undead ${summon.name} hit ${target.name} for ${summon.damage} damage.`, "Undead");
        } else {
          this.moveToward(summon, target);
        }
      }
    }

    enemiesAct() {
      for (const enemy of this.aliveEnemies()) {
        const living = this.characters.filter((person) => person.alive);
        if (!living.length) return;
        const target = this.player.alive ? this.player : living[0];
        if (this.distance(enemy, target) <= 1) {
          const damage = Math.max(1, enemy.damage - this.armorProtection(target));
          target.health = Math.max(0, target.health - damage);
          this.say(`${enemy.name} hit ${target.name} for ${damage} damage.`, "Enemy");
          if (target.health === 0) {
            target.alive = false;
            this.say(`${target.name} was knocked out.`, "Meadow");
          }
        } else {
          this.moveToward(enemy, target);
        }
      }
    }

    advanceWave() {
      if (this.aliveEnemies().length || !this.characters.some((person) => person.alive)) return false;
      this.wave += 1;
      this.focusEnemy = null;
      const count = 4 + Math.min(this.wave, 6);
      const names = ["Slime", "Goblin", "Wolf", "Shade"];
      for (let index = 0; index < count; index += 1) {
        const point = this.spawnPoint();
        this.enemies.push(this.makeEnemy(
          names[(this.wave + index) % names.length],
          30 + this.wave * 8,
          5 + Math.floor(this.wave / 2),
          point.x,
          point.y,
        ));
      }
      if (this.wave % 5 === 0) {
        const point = this.spawnPoint();
        this.enemies.push(this.makeEnemy(
          `Wave ${this.wave} Boss`, 150 + this.wave * 18, 12 + this.wave,
          point.x, point.y, true,
        ));
        this.say(`Wave ${this.wave}: boss incoming!`, "Meadow");
      } else {
        this.say(`Wave ${this.wave} begins. ${count} enemies approach.`, "Meadow");
      }
      return true;
    }

    spawnPoint() {
      const points = [];
      for (let x = 0; x < WIDTH; x += 1) {
        points.push({ x, y: 0 }, { x, y: HEIGHT - 1 });
      }
      for (let y = 1; y < HEIGHT - 1; y += 1) {
        points.push({ x: 0, y }, { x: WIDTH - 1, y });
      }
      points.sort((a, b) => this.distance(b, this.player) - this.distance(a, this.player));
      const point = points.find((candidate) =>
        !this.blocked(candidate.x, candidate.y) && !this.occupied(candidate.x, candidate.y, null));
      if (!point) throw new Error("No clear tiles are available for the next enemy wave.");
      return point;
    }

    onKeyDown(event) {
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) return;
      const key = event.key.toLowerCase();
      if (DIRECTION_KEYS[key]) {
        event.preventDefault();
        this.movePlayer(...DIRECTION_KEYS[key]);
      } else if (key === " " || key === "spacebar") {
        event.preventDefault();
        this.jump();
      } else if (key === "e") {
        this.raiseDead();
      } else if (key === "h") {
        this.healParty();
      } else if (key === "b") {
        this.openShop();
      } else if (["1", "2", "3"].includes(key)) {
        this.switchHero(Number(key) - 1);
      } else if (["1", "2", "3"].includes(key)) {
        this.switchHero(Number(key) - 1);
      }
    }

    drawWorld() {
      const ctx = this.ctx;
      ctx.clearRect(0, 0, MAP_WIDTH, MAP_HEIGHT);
      ctx.fillStyle = "#75c75d";
      ctx.fillRect(0, 0, MAP_WIDTH, MAP_HEIGHT);
      ctx.fillStyle = "#23472d";
      ctx.font = "700 12px system-ui, sans-serif";
      ctx.fillText(`WAVE ${this.wave}`, 12, 23);
      ctx.fillStyle = "#346039";
      ctx.font = "11px system-ui, sans-serif";
      ctx.fillText("Walk the meadow. Stay together.", 91, 23);

      for (let y = 0; y < HEIGHT; y += 1) {
        for (let x = 0; x < WIDTH; x += 1) {
          const px = x * TILE;
          const py = MAP_TOP + y * TILE;
          ctx.fillStyle = (x * 7 + y * 11) % 4 ? "#78ca60" : "#73c15b";
          ctx.fillRect(px, py, TILE, TILE);
          if ((x * 7 + y * 11) % 13 === 0) {
            ctx.strokeStyle = "#5daa4b";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(px + 7, py + 20);
            ctx.lineTo(px + 10, py + 15);
            ctx.stroke();
          }
        }
      }

      for (const tile of this.water) this.drawWater(tile);
      for (const tile of this.flowers) this.drawFlower(tile);
      for (const tile of this.rocks) this.drawRock(tile);
      for (const tile of this.trees) this.drawTree(tile);

      for (const enemy of this.enemies) {
        if (enemy.alive) this.drawEnemy(enemy);
      }
      for (const person of this.characters) this.drawHero(person);

      if (this.over) {
        ctx.fillStyle = "#102017bb";
        ctx.fillRect(0, MAP_TOP, MAP_WIDTH, HEIGHT * TILE);
        ctx.fillStyle = "#fff0d0";
        ctx.textAlign = "center";
        ctx.font = "bold 30px Georgia, serif";
        ctx.fillText("Your party has fallen", MAP_WIDTH / 2, MAP_HEIGHT / 2);
        ctx.font = "14px system-ui, sans-serif";
        ctx.fillText("Refresh to try again", MAP_WIDTH / 2, MAP_HEIGHT / 2 + 28);
        ctx.textAlign = "left";
      }
    }

    center(x, y) {
      return { x: x * TILE + TILE / 2, y: MAP_TOP + y * TILE + TILE / 2 };
    }

    drawWater(key) {
      const [x, y] = key.split(",").map(Number);
      const point = this.center(x, y);
      const ctx = this.ctx;
      ctx.fillStyle = "#58afd0";
      ctx.fillRect(point.x - TILE / 2, point.y - TILE / 2, TILE, TILE);
      ctx.strokeStyle = "#a3e6e2";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(point.x - 7, point.y);
      ctx.quadraticCurveTo(point.x - 1, point.y - 5, point.x + 6, point.y);
      ctx.stroke();
    }

    drawFlower(key) {
      const [x, y] = key.split(",").map(Number);
      const point = this.center(x, y);
      const ctx = this.ctx;
      ctx.strokeStyle = "#39894a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(point.x, point.y + 9);
      ctx.lineTo(point.x, point.y + 1);
      ctx.stroke();
      ctx.fillStyle = "#df78b5";
      ctx.beginPath();
      ctx.arc(point.x, point.y - 2, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ffe36e";
      ctx.beginPath();
      ctx.arc(point.x, point.y - 2, 2, 0, Math.PI * 2);
      ctx.fill();
    }

    drawRock(key) {
      const [x, y] = key.split(",").map(Number);
      const point = this.center(x, y);
      const ctx = this.ctx;
      ctx.fillStyle = "#8b9991";
      ctx.strokeStyle = "#65746c";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.ellipse(point.x, point.y + 2, 10, 8, -.1, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.strokeStyle = "#c7d0ca";
      ctx.beginPath();
      ctx.moveTo(point.x - 5, point.y - 2);
      ctx.lineTo(point.x, point.y - 4);
      ctx.stroke();
    }

    drawTree(key) {
      const [x, y] = key.split(",").map(Number);
      const point = this.center(x, y);
      const ctx = this.ctx;
      ctx.fillStyle = "#805330";
      ctx.fillRect(point.x - 4, point.y, 8, 13);
      ctx.fillStyle = "#28794b";
      ctx.beginPath();
      ctx.arc(point.x, point.y - 3, 13, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#399653";
      ctx.beginPath();
      ctx.arc(point.x - 1, point.y - 7, 8, 0, Math.PI * 2);
      ctx.fill();
    }

    drawHero(person) {
      const ctx = this.ctx;
      const point = this.center(person.x, person.y);
      const jump = person === this.player ? this.jumpOffset : 0;
      const x = point.x;
      const y = point.y - jump;
      const colors = {
        Knight: { body: "#2862bd", skin: "#f0c79e", detail: "#dce5eb" },
        Medic: { body: "#f0f3e8", skin: "#e7b994", detail: "#d84e57" },
        Necromancer: { body: "#613b91", skin: "#d8c6b5", detail: "#252438" },
      }[person.name];

      ctx.fillStyle = "#528344";
      ctx.beginPath();
      ctx.ellipse(x, point.y + 10, 9, 4, 0, 0, Math.PI * 2);
      ctx.fill();
      if (person === this.player) {
        ctx.strokeStyle = "#fff5a8";
        ctx.lineWidth = 2;
        ctx.strokeRect(x - 13, y - 18, 26, 36);
      }
      if (!person.alive) {
        ctx.globalAlpha = .38;
      }

      ctx.strokeStyle = "#493b35";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(x - 4, y + 6);
      ctx.lineTo(x - 5, y + 12);
      ctx.moveTo(x + 4, y + 6);
      ctx.lineTo(x + 5, y + 12);
      ctx.stroke();
      ctx.fillStyle = colors.body;
      ctx.strokeStyle = "#344237";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.ellipse(x, y + 2, 8, 7, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = colors.skin;
      ctx.beginPath();
      ctx.arc(x, y - 8, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#29251f";
      ctx.fillRect(x - 3, y - 9, 2, 2);
      ctx.fillRect(x + 2, y - 9, 2, 2);

      if (person.name === "Knight") {
        ctx.fillStyle = colors.detail;
        ctx.beginPath();
        ctx.arc(x, y - 10, 7, Math.PI, 0);
        ctx.fill();
        ctx.strokeStyle = "#d9e2e8";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(x + 7, y - 3);
        ctx.lineTo(x + 13, y - 12);
        ctx.stroke();
      } else if (person.name === "Medic") {
        ctx.fillStyle = colors.detail;
        ctx.fillRect(x - 1, y, 3, 7);
        ctx.fillRect(x - 4, y + 2, 9, 3);
      } else {
        ctx.fillStyle = colors.detail;
        ctx.beginPath();
        ctx.arc(x, y - 10, 8, Math.PI, 0);
        ctx.fill();
        ctx.strokeStyle = "#513f36";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(x + 9, y + 8);
        ctx.lineTo(x + 9, y - 15);
        ctx.stroke();
        ctx.fillStyle = "#aa8be8";
        ctx.beginPath();
        ctx.arc(x + 9, y - 17, 4, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.globalAlpha = 1;
      ctx.fillStyle = "#173322";
      ctx.font = "bold 9px system-ui, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(person.name, x, y + 24);
      ctx.textAlign = "left";
    }

    drawEnemy(enemy) {
      const ctx = this.ctx;
      const point = this.center(enemy.x, enemy.y);
      const x = point.x;
      const y = point.y;
      const size = enemy.isBoss ? 16 : 11;
      let color = enemy.isSummon ? "#8c78b4" : "#bb5548";
      if (!enemy.isSummon && enemy.name === "Slime") color = "#55a94d";
      if (!enemy.isSummon && enemy.name === "Wolf") color = "#8a8d98";
      if (enemy.isBoss) color = "#572a35";

      ctx.fillStyle = color;
      ctx.strokeStyle = enemy.isBoss ? "#f0c674" : "#4a3834";
      ctx.lineWidth = enemy.isBoss ? 3 : 2;
      ctx.beginPath();
      ctx.ellipse(x, y + 3, size, 10, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(x, y - 7, size - 2, Math.PI, 0);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#f3d37a";
      ctx.beginPath();
      ctx.moveTo(x - 6, y - 10);
      ctx.lineTo(x - size - 2, y - 19);
      ctx.lineTo(x - 2, y - 13);
      ctx.moveTo(x + 6, y - 10);
      ctx.lineTo(x + size + 2, y - 19);
      ctx.lineTo(x + 2, y - 13);
      ctx.fill();
      ctx.fillStyle = enemy.isSummon ? "#a8e7ff" : "#fff";
      ctx.fillRect(x - 4, y - 8, 2, 2);
      ctx.fillRect(x + 2, y - 8, 2, 2);

      const barWidth = enemy.isBoss ? 34 : 24;
      ctx.fillStyle = "#552f32";
      ctx.fillRect(x - barWidth / 2, y - 24, barWidth, 4);
      ctx.fillStyle = enemy.isSummon ? "#bba7f1" : "#ed5048";
      ctx.fillRect(x - barWidth / 2, y - 24, barWidth * enemy.health / enemy.maxHealth, 4);
      ctx.fillStyle = "#482b2b";
      ctx.font = `${enemy.isBoss ? "bold 9px" : "bold 8px"} system-ui, sans-serif`;
      ctx.textAlign = "center";
      const name = enemy.isSummon ? `Undead ${enemy.name}` : enemy.name;
      ctx.fillText(name, x, y + 26);
      ctx.textAlign = "left";
    }

    renderParty() {
      this.partyList.replaceChildren();
      for (const [index, person] of this.characters.entries()) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = `party-member${index === this.active ? " active" : ""}${person.alive ? "" : " down"}`;
        button.addEventListener("click", () => this.switchHero(index));
        const icon = document.createElement("span");
        icon.className = "member-icon";
        icon.style.background = person.color;
        icon.textContent = person.icon;
        const info = document.createElement("span");
        info.className = "member-info";
        const name = document.createElement("strong");
        name.textContent = person.name;
        const role = document.createElement("small");
        role.textContent = person.alive ? person.role : "Knocked out";
        info.append(name, role);
        const health = document.createElement("span");
        health.className = "member-hp";
        health.textContent = `${person.health}/${person.maxHealth}`;
        button.append(icon, info, health);
        this.partyList.append(button);
      }
    }

    renderShop() {
      const hero = this.player;
      document.getElementById("shop-coins").textContent = hero.coins;
      const items = document.getElementById("shop-items");
      items.replaceChildren();
      for (const item of ARMOR) {
        const row = document.createElement("div");
        row.className = "shop-item";
        const description = document.createElement("div");
        const name = document.createElement("strong");
        name.textContent = item.name;
        const detail = document.createElement("small");
        detail.textContent = `Reduces each hit by ${item.protection} · ${item.cost} coins`;
        description.append(name, detail);
        const button = document.createElement("button");
        const owned = hero.armor.includes(item.name);
        button.textContent = owned ? "Owned" : "Buy";
        button.disabled = owned || hero.coins < item.cost;
        button.addEventListener("click", () => this.buyArmor(item));
        row.append(description, button);
        items.append(row);
      }
    }

    openShop() {
      this.renderShop();
      this.shopDialog.showModal();
    }

    updateUI() {
      const hero = this.player;
      this.heroName.textContent = hero.name;
      this.heroRole.textContent = hero.role;
      this.heroEmblem.textContent = hero.icon;
      this.heroEmblem.style.color = hero.color;
      this.heroHealthText.textContent = `${hero.health} / ${hero.maxHealth}`;
      this.heroHealthBar.style.width = `${100 * hero.health / hero.maxHealth}%`;
      this.heroHealthBar.style.background = hero.health / hero.maxHealth < .3
        ? "linear-gradient(90deg, #c44f48, #e99663)"
        : "linear-gradient(90deg, #79be6b, #b6df7b)";
      this.heroDamage.textContent = hero.damage;
      this.heroCoins.textContent = hero.coins;
      this.heroWave.textContent = this.wave;
      this.heroArmor.textContent = `Armor: ${hero.armor.join(", ") || "none"}`;
      document.getElementById("wave-label").textContent = `WAVE ${this.wave}`;
      const activeCount = this.aliveEnemies().length;
      document.getElementById("wave-label").title = `${activeCount} enemies remaining`;
      this.renderParty();
      document.getElementById("raise-button").disabled =
        hero.name !== "Necromancer" || !hero.alive
        || this.activeSummons.length >= this.summonLimit
        || !this.enemies.some((enemy) => !enemy.alive && !enemy.isSummon)
        || performance.now() - this.lastSummon < this.summonCooldown;
      document.getElementById("heal-button").disabled =
        hero.name !== "Medic"
        || performance.now() - hero.lastHeal < 5000
        || !this.characters.some((person) => person.alive && person.health < person.maxHealth);
      if (this.shopDialog.open) this.renderShop();
    }

    render() {
      this.drawWorld();
      this.updateUI();
    }
  }

  new MeadowGame();
})();
