const MONSTERS = [
  { name: "スライム", hpMin: 8, hpMax: 12, attack: 4, defense: 1, exp: 4, gold: 3 },
  { name: "ドラキー", hpMin: 10, hpMax: 14, attack: 5, defense: 2, exp: 6, gold: 4 },
  { name: "おおがらす", hpMin: 12, hpMax: 16, attack: 6, defense: 2, exp: 8, gold: 5 },
];

const state = {
  hero: {
    name: "勇者",
    level: 1,
    hp: 30,
    maxHp: 30,
    mp: 10,
    maxMp: 10,
    attack: 9,
    defense: 5,
    exp: 0,
    gold: 20,
  },
  phase: "travel",
  stepsToVillage: 12,
  arrived: false,
  gameOver: false,
  defending: false,
  currentMonster: null,
};

const statusPanel = document.getElementById("statusPanel");
const scenePanel = document.getElementById("scenePanel");
const logPanel = document.getElementById("logPanel");
const commandButtons = document.getElementById("commandButtons");
const menuTitle = document.getElementById("menuTitle");

function rand(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function log(text = "") {
  logPanel.textContent += (logPanel.textContent ? "\n" : "") + text;
  logPanel.scrollTop = logPanel.scrollHeight;
}

function updateStatus() {
  const h = state.hero;
  statusPanel.textContent =
    `[勇者] HP:${h.hp}/${h.maxHp} MP:${h.mp}/${h.maxMp} Lv:${h.level} EXP:${h.exp} G:${h.gold}\n` +
    `ミラ村まで あと ${state.stepsToVillage} マス`;
}

function setScene(text) {
  scenePanel.textContent = text;
}

function damage(attackerAtk, targetDef) {
  const base = attackerAtk - Math.floor(targetDef / 2);
  return Math.max(1, base + rand(-2, 2));
}

function createMonster() {
  const t = MONSTERS[rand(0, MONSTERS.length - 1)];
  return {
    name: t.name,
    hp: rand(t.hpMin, t.hpMax),
    attack: t.attack,
    defense: t.defense,
    exp: t.exp,
    gold: t.gold,
  };
}

function setCommands(title, commands) {
  menuTitle.textContent = title;
  commandButtons.innerHTML = "";
  for (const c of commands) {
    const btn = document.createElement("button");
    btn.textContent = c.label;
    btn.disabled = !!c.disabled;
    btn.addEventListener("click", c.onClick);
    commandButtons.appendChild(btn);
  }
}

function checkLevelUp() {
  const h = state.hero;
  while (h.exp >= h.level * 12) {
    h.level += 1;
    const hp = rand(4, 7);
    const mp = rand(2, 4);
    const atk = rand(1, 2);
    const def = rand(1, 2);
    h.maxHp += hp;
    h.maxMp += mp;
    h.attack += atk;
    h.defense += def;
    h.hp = h.maxHp;
    h.mp = h.maxMp;
    log(`*** レベルアップ！ 勇者は Lv${h.level} になった！ HP+${hp} MP+${mp} ちから+${atk} みのまもり+${def}`);
  }
}

function onHeroDefeated() {
  log("勇者は ちからつきた……。目の前が暗くなる。リュカの村へ戻されてしまった。");
  const h = state.hero;
  h.hp = h.maxHp;
  h.mp = h.maxMp;
  state.stepsToVillage = Math.max(1, state.stepsToVillage + 2);
  state.currentMonster = null;
  state.phase = "travel";
  render();
}

function enemyTurn() {
  const m = state.currentMonster;
  if (!m) return;
  const h = state.hero;
  const dmg = damage(m.attack, h.defense + (state.defending ? 3 : 0));
  state.defending = false;
  h.hp -= dmg;
  log(`${m.name}のこうげき！ 勇者は ${dmg} のダメージを受けた！`);
  if (h.hp <= 0) onHeroDefeated();
  updateStatus();
}

function finishBattleWin() {
  const m = state.currentMonster;
  if (!m) return;
  const h = state.hero;
  log(`${m.name}を たおした！`);
  h.exp += m.exp;
  h.gold += m.gold;
  log(`${m.exp} EXPと ${m.gold} G を手に入れた！`);
  state.currentMonster = null;
  state.phase = "travel";
  checkLevelUp();
  render();
}

function travelStep() {
  state.stepsToVillage -= 1;
  setScene("勇者は草原道を進んだ。");
  log("勇者は草原道を進んだ。");

  if (state.stepsToVillage <= 0) {
    state.arrived = true;
    state.phase = "arrived";
    render();
    return;
  }

  if (Math.random() < 0.45) {
    state.currentMonster = createMonster();
    state.phase = "battle";
    log(`${state.currentMonster.name} が あらわれた！`);
    render();
    return;
  }

  log("風が吹き抜ける……今は魔物の気配はない。");
  render();
}

function rest() {
  const h = state.hero;
  const hp = Math.min(5, h.maxHp - h.hp);
  const mp = Math.min(3, h.maxMp - h.mp);
  h.hp += hp;
  h.mp += mp;
  log(`道端で短く休んだ。HPが${hp}、MPが${mp}回復した。`);
  render();
}

function showInfo() {
  log("【旅のメモ】\n・魔王ゼルガード復活の鍵は『守り石』の破壊\n・ミラ村の賢者の末裔が“星導の地図”を持つ\n・地図は最終的に魔王城への道を示すらしい");
}

function renderTravelMenu() {
  setScene("リュカの村から東へ向かう草原道");
  setCommands("どうする？", [
    { label: "すすむ", onClick: travelStep },
    { label: "やすむ", onClick: rest },
    { label: "じょうほう", onClick: showInfo },
    {
      label: "おわる",
      onClick: () => {
        state.gameOver = true;
        state.phase = "end";
        render();
      },
    },
  ]);
}

function renderBattleMenu() {
  const m = state.currentMonster;
  if (!m) return;
  setScene(`${m.name} HP:${m.hp}`);
  setCommands("コマンド？", [
    {
      label: "たたかう",
      onClick: () => {
        const dmg = damage(state.hero.attack, m.defense);
        m.hp -= dmg;
        log(`勇者のこうげき！ ${m.name}に ${dmg} のダメージ！`);
        if (m.hp <= 0) {
          finishBattleWin();
          return;
        }
        enemyTurn();
      },
    },
    {
      label: "じゅもん(ホイミ)",
      onClick: () => {
        const h = state.hero;
        if (h.mp < 3) {
          log("MPがたりない！");
          return;
        }
        h.mp -= 3;
        const heal = rand(8, 14);
        const before = h.hp;
        h.hp = Math.min(h.maxHp, h.hp + heal);
        log(`勇者は ホイミをとなえた！ HPが ${h.hp - before} 回復した。`);
        enemyTurn();
      },
    },
    {
      label: "ぼうぎょ",
      onClick: () => {
        state.defending = true;
        log("勇者は みをまもっている。");
        enemyTurn();
      },
    },
    {
      label: "にげる",
      onClick: () => {
        if (Math.random() < 0.5) {
          log("勇者は うまくにげだした！");
          state.currentMonster = null;
          state.phase = "travel";
          render();
          return;
        }
        log("しかし まわりこまれてしまった！");
        enemyTurn();
      },
    },
  ]);
}

function renderArrival() {
  setScene("【ミラ村 到着】");
  log("夕焼けの中、勇者はミラ村の門をくぐった。道中で出会った魔物たちは、明らかに以前より凶暴化している。\n村の中央には古い石碑。『星の導きは三つに裂かれ、闇の玉座を指し示す』\n――魔王ゼルガード討伐への旅は、まだ始まったばかりだ。\n--- 第1章 完 ---");
  setCommands("第1章クリア", [
    {
      label: "最初から遊ぶ",
      onClick: () => window.location.reload(),
    },
  ]);
}

function renderEnd() {
  setScene("旅はここで中断された。");
  log("ぼうけんのしょは まだない。しかし ここで旅を終えることはできる。\n--- 第1章 中断 ---");
  setCommands("メニュー", [{ label: "最初から", onClick: () => window.location.reload() }]);
}

function render() {
  updateStatus();
  if (state.phase === "travel") return renderTravelMenu();
  if (state.phase === "battle") return renderBattleMenu();
  if (state.phase === "arrived") return renderArrival();
  if (state.phase === "end") return renderEnd();
}

(function start() {
  setScene("【序章：旅立ち】");
  log("辺境の地にあるリュカの村。平和だった空を、昨夜あかぐろい稲妻が裂いた。\n守り石を砕いた者――魔王ゼルガードが復活したのだ。\n村長は若き勇者（男）に使命を託す。\n『東のミラ村へ向かえ。賢者の末裔が“星導の地図”を守っている。』\nこうして、最初の旅が始まった。\n");
  render();
})();
