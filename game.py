#!/usr/bin/env python3
"""ドラゴンクエスト風ターン制コマンドバトルRPG（序章）

現時点の実装範囲:
- 最初の村「リュカの村」から出発
- 草原道を移動
- ランダムエンカウントでコマンドバトル
- 次の村「ミラ村」到着まで

将来拡張用:
- Chapter構造を追加しやすいように、イベントや敵データを分離
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class Hero:
    name: str = "勇者"
    level: int = 1
    max_hp: int = 30
    hp: int = 30
    max_mp: int = 10
    mp: int = 10
    attack: int = 9
    defense: int = 5
    exp: int = 0
    gold: int = 20

    def is_alive(self) -> bool:
        return self.hp > 0


@dataclass
class Monster:
    name: str
    hp: int
    attack: int
    defense: int
    exp_reward: int
    gold_reward: int

    def is_alive(self) -> bool:
        return self.hp > 0


MONSTER_TABLE = [
    {"name": "スライム", "hp": (8, 12), "attack": 4, "defense": 1, "exp": 4, "gold": 3},
    {"name": "ドラキー", "hp": (10, 14), "attack": 5, "defense": 2, "exp": 6, "gold": 4},
    {"name": "おおがらす", "hp": (12, 16), "attack": 6, "defense": 2, "exp": 8, "gold": 5},
]


class Game:
    def __init__(self) -> None:
        self.hero = Hero()
        self.steps_to_next_village = 12
        self.game_over = False
        self.arrived = False

    def run(self) -> None:
        self.show_title()
        self.story_intro()

        while not self.game_over and not self.arrived:
            self.show_status()
            choice = self.menu(["すすむ", "やすむ", "じょうほう", "おわる"], "どうする？")

            if choice == 1:
                self.travel_step()
            elif choice == 2:
                self.rest_on_road()
            elif choice == 3:
                self.show_lore_hint()
            else:
                print("\nぼうけんのしょは まだない。\nしかし ここで旅を終えることはできる。")
                self.game_over = True

        if self.arrived:
            self.story_arrival()

        print("\n--- 第1章 完 ---")
        print("次章では、ミラ村から魔王軍の手がかりを追う旅が始まる…")

    def show_title(self) -> None:
        print("=" * 48)
        print("          DRAGON QUEST風 コマンドRPG")
        print("=" * 48)

    def story_intro(self) -> None:
        print(
            "\n【序章：旅立ち】\n"
            "辺境の地にあるリュカの村。\n"
            "平和だったこの村の空を、昨夜あかぐろい稲妻が裂いた。\n"
            "同時に、世界各地の『守り石』が砕けたという噂が広まる。\n"
            "守り石を砕いた者――魔王ゼルガードが復活したのだ。\n\n"
            "村長は、剣の才を持つ若者に使命を託す。\n"
            "『勇者よ、東のミラ村へ向かえ。賢者の末裔が、\n"
            "  魔王城への道を示す“星導の地図”を守っている。』\n"
            "こうして、勇者（男）の最初の旅が始まった。"
        )

    def story_arrival(self) -> None:
        print(
            "\n【ミラ村 到着】\n"
            "夕焼けの中、勇者はミラ村の門をくぐった。\n"
            "道中で出会った魔物たちは、明らかに以前より凶暴化している。\n"
            "村の中央には、古い石碑。そこにはこう刻まれていた。\n"
            "『星の導きは三つに裂かれ、闇の玉座を指し示す』\n\n"
            "――魔王ゼルガード討伐への旅は、まだ始まったばかりだ。"
        )

    def show_status(self) -> None:
        print(
            f"\n[勇者] HP:{self.hero.hp}/{self.hero.max_hp} MP:{self.hero.mp}/{self.hero.max_mp} "
            f"Lv:{self.hero.level} EXP:{self.hero.exp} G:{self.hero.gold}"
        )
        print(f"ミラ村まで あと {self.steps_to_next_village} マス")

    def travel_step(self) -> None:
        self.steps_to_next_village -= 1
        print("\n勇者は草原道を進んだ。")

        if self.steps_to_next_village <= 0:
            self.arrived = True
            return

        encounter_rate = 0.45
        if random.random() < encounter_rate:
            monster = self.generate_monster()
            print(f"\n{monster.name} が あらわれた！")
            self.battle(monster)
        else:
            print("風が吹き抜ける……今は魔物の気配はない。")

    def rest_on_road(self) -> None:
        recovered_hp = min(5, self.hero.max_hp - self.hero.hp)
        recovered_mp = min(3, self.hero.max_mp - self.hero.mp)
        self.hero.hp += recovered_hp
        self.hero.mp += recovered_mp
        print(f"\n道端で短く休んだ。HPが{recovered_hp}、MPが{recovered_mp}回復した。")

    def show_lore_hint(self) -> None:
        print(
            "\n【旅のメモ】\n"
            "・魔王ゼルガード復活の鍵は『守り石』の破壊\n"
            "・ミラ村の賢者の末裔が“星導の地図”を持つ\n"
            "・地図は最終的に魔王城への道を示すらしい"
        )

    def battle(self, monster: Monster) -> None:
        while monster.is_alive() and self.hero.is_alive():
            print(f"\n{monster.name} HP:{monster.hp}")
            print(f"勇者 HP:{self.hero.hp}/{self.hero.max_hp} MP:{self.hero.mp}/{self.hero.max_mp}")
            action = self.menu(["たたかう", "じゅもん(ホイミ)", "ぼうぎょ", "にげる"], "コマンド？")

            defending = False
            if action == 1:
                dmg = self.calc_damage(self.hero.attack, monster.defense)
                monster.hp -= dmg
                print(f"勇者のこうげき！ {monster.name}に {dmg} のダメージ！")
            elif action == 2:
                if self.hero.mp >= 3:
                    self.hero.mp -= 3
                    heal = random.randint(8, 14)
                    before = self.hero.hp
                    self.hero.hp = min(self.hero.max_hp, self.hero.hp + heal)
                    print(f"勇者は ホイミをとなえた！ HPが {self.hero.hp - before} 回復した。")
                else:
                    print("MPがたりない！")
            elif action == 3:
                defending = True
                print("勇者は みをまもっている。")
            else:
                if random.random() < 0.5:
                    print("勇者は うまくにげだした！")
                    return
                print("しかし まわりこまれてしまった！")

            if monster.is_alive():
                enemy_dmg = self.calc_damage(monster.attack, self.hero.defense + (3 if defending else 0))
                self.hero.hp -= enemy_dmg
                print(f"{monster.name}のこうげき！ 勇者は {enemy_dmg} のダメージを受けた！")

        if self.hero.is_alive():
            print(f"\n{monster.name}を たおした！")
            self.hero.exp += monster.exp_reward
            self.hero.gold += monster.gold_reward
            print(f"{monster.exp_reward} EXPと {monster.gold_reward} G を手に入れた！")
            self.check_level_up()
        else:
            print("\n勇者は ちからつきた……。")
            print("目の前が暗くなる。リュカの村へ戻されてしまった。")
            self.hero.hp = self.hero.max_hp
            self.hero.mp = self.hero.max_mp
            self.steps_to_next_village = max(self.steps_to_next_village + 2, 1)

    def check_level_up(self) -> None:
        while self.hero.exp >= self.hero.level * 12:
            self.hero.level += 1
            hp_gain = random.randint(4, 7)
            mp_gain = random.randint(2, 4)
            atk_gain = random.randint(1, 2)
            def_gain = random.randint(1, 2)

            self.hero.max_hp += hp_gain
            self.hero.max_mp += mp_gain
            self.hero.attack += atk_gain
            self.hero.defense += def_gain
            self.hero.hp = self.hero.max_hp
            self.hero.mp = self.hero.max_mp

            print(
                f"\n*** レベルアップ！ 勇者は Lv{self.hero.level} になった！ ***\n"
                f"HP+{hp_gain} MP+{mp_gain} ちから+{atk_gain} みのまもり+{def_gain}"
            )

    def generate_monster(self) -> Monster:
        template = random.choice(MONSTER_TABLE)
        return Monster(
            name=template["name"],
            hp=random.randint(*template["hp"]),
            attack=template["attack"],
            defense=template["defense"],
            exp_reward=template["exp"],
            gold_reward=template["gold"],
        )

    @staticmethod
    def calc_damage(attacker_attack: int, target_defense: int) -> int:
        base = attacker_attack - target_defense // 2
        return max(1, base + random.randint(-2, 2))

    @staticmethod
    def menu(options: list[str], prompt: str) -> int:
        while True:
            print()
            for i, text in enumerate(options, start=1):
                print(f"{i}. {text}")
            raw = input(f"{prompt} > ").strip()
            if raw.isdigit():
                num = int(raw)
                if 1 <= num <= len(options):
                    return num
            print("そのコマンドは ない。")


def main() -> None:
    random.seed()
    Game().run()


if __name__ == "__main__":
    main()
