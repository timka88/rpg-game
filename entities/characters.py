# НЕ ЗАБЫТЬ : можно реализовать механику шанса попадания, которая зависит от ловкости цели и точности атакующего
from __future__ import annotations
from abc import (ABC, abstractmethod)
from core.exceptions import (LoseException, TargetError, NegativeValueError, OverflowLimitError, ChoiceError)
from mechanics.inventory import Storage
from entities.items import Armour, Weapon
from mechanics.magic import MagicDamageItems, MagicHealItems

DAMAGE = 0

class Character(ABC):
    '''Базовый класс любого персонажа: хранит здоровье и ману'''

    def __init__(self, hp: float, hp_max: float, mana: float):
        '''Создаёт персонажа с текущим и максимальным здоровьем и запасом маны'''

        if hp <= 0 or hp_max <= 0 or mana < 0:
            raise NegativeValueError
        if hp > hp_max:
            raise OverflowLimitError

        self._hp = hp
        self._hp_max = hp_max
        self._mana = mana

    def take_damage(self, amount_of_damage: float):
        '''Уменьшает здоровье на amount_of_damage'''
        if amount_of_damage < 0:
            raise NegativeValueError
        self._hp -= amount_of_damage

    def heal(self, amount: float):
        '''Восстанавливает здоровье на amount, но не выше hp_max'''
        if amount < 0:
            raise NegativeValueError
        self._hp = min(self._hp + amount, self._hp_max)

    @abstractmethod
    def attack(self, target: Character):
        '''Атакует цель target'''
        pass

    @abstractmethod
    def make_sound(self):
        '''Выводит характерный звук персонажа'''
        pass


class Hero(Character, ABC):
    '''Персонаж игрока. Его смерть означает поражение'''

    def __init__(self, hp: float, hp_max: float, mana: float):
        '''Создаёт героя с пустым инвентарём, без выбранной брони и оружия'''
        super().__init__(hp, hp_max, mana)
        self.inventory = Storage()
        self.armour = None
        self.weapon = None

    def choose_armour(self):
        '''Выбирает броню из инвентаря'''
        self.inventory.show_inventory()
        try:
            num = int(input('Введите номер брони, которую вы хотите выбрать: '))
        except ValueError:
            print('некоректный ввод')
            raise ChoiceError
        if not 0 <= num < len(self.inventory.get_list_items()):
            print('нет предмета с таким номером')
            raise ChoiceError
        armour = self.inventory.get_list_items()[num]
        if not isinstance(armour, Armour) or not self.inventory.has_item(armour):
            raise ChoiceError
        self.armour = armour

    def _active_armour(self):
        '''Выбранная броня, если она в инвентаре и цела'''
        if self.inventory.has_item(self.armour) and not self.armour.is_broken:
            return self.armour
        return None

    def choose_weapon(self):
        '''Выбирает оружие из инвентаря'''
        self.inventory.show_inventory()
        try:
            num = int(input('Введите номер брони, которую вы хотите выбрать: '))
        except ValueError:
            print('некоректный ввод')
            raise ChoiceError
        if not 0 <= num < len(self.inventory.get_list_items()):
            print('нет предмета с таким номером')
            raise ChoiceError
        weapon = self.inventory.get_list_items()[num]
        if not isinstance(weapon, Weapon) or not self.inventory.has_item(weapon):
            raise ChoiceError
        self.weapon = weapon

    def _active_weapon(self):
        '''Выбранное оружие, если оно лежит в инвентаре и целое'''
        weapon = self.weapon
        if self.inventory.has_item(weapon) and not weapon.is_broken:
            return weapon
        return None

    def _magic_dam_k(self):
        '''Сумма magic_k всех магических предметов урона в инвентаре'''
        magic_dam_k = 0
        for item in self.inventory.get_list_items():
            if isinstance(item, MagicDamageItems):
                magic_dam_k += item.get_magic_k()
        return magic_dam_k

    def _magic_heal_k(self):
        '''Сумма magic_k всех магических предметов лечения в инвентаре'''
        magic_heal_k = 0
        for item in self.inventory.get_list_items():
            if isinstance(item, MagicHealItems):
                magic_heal_k += item.get_magic_k()
        return magic_heal_k

    def heal(self, amount: float):
        '''Лечится на amount с учётом лечебной магии; если проклятия перевесили — не лечится'''
        if amount < 0:
            raise NegativeValueError
        super().heal(max(amount * (1 + self._magic_heal_k()), 0))

    def _strike(self, target: Character, k: float = 1):
        '''Бьёт цель активным оружием с учётом магии; без оружия — ChoiceError'''
        weapon = self._active_weapon()
        if weapon is None:
            raise ChoiceError
        weapon.attack(target, k, self._magic_dam_k())
        if weapon.is_broken:
            self.inventory.delete_items(self.inventory.get_list_items().index(weapon))


    def take_damage(self, amount_of_damage: float):
        '''Получает урон (в том числе и через броню), если здоровье кончилось, выбрасывает LoseException'''
        if amount_of_damage < 0:
            raise NegativeValueError

        armour = self._active_armour()
        if armour is not None:
            amount_of_damage = armour.defend(amount_of_damage)
            if armour.is_broken:
                self.inventory.delete_items(self.inventory.get_list_items().index(armour))

        super().take_damage(amount_of_damage)
        if self._hp <= 0:
            raise LoseException


class Monster(Character, ABC):
    '''Враг. После смерти становится неактивным и не может быть целью'''

    def __init__(self, hp, hp_max, mana):
        '''Создаёт монстра в активном (живом) состоянии'''
        super().__init__(hp, hp_max, mana)
        self._is_active = True


    def take_damage(self, amount_of_damage):
        '''Получает урон и деактивируется при hp <= 0; по мёртвому — TargetError'''
        if self._is_active:
           super().take_damage(amount_of_damage)
           if self._hp <= 0:
               self._is_active = False
        else:
            raise TargetError

    def heal(self, amount: float):
        '''Лечится на amount (не выше hp_max), только если жив'''
        if self._is_active:
            super().heal(amount)


class Knight(Hero):
    '''Рыцарь — базовый герой ближнего боя'''

    def attack(self, target: Character):
        '''Бьёт цель выбранным оружием'''
        print('Рыцарь атакует!')
        self._strike(target)

    def make_sound(self):
        '''Боевой клич рыцаря'''
        print('AAAAAAAAAA')


class FlyingKnight(Hero):
    '''Летающий рыцарь — герой с дополнительной атакой с воздуха'''

    def attack(self, target: Character):
        '''Бьёт цель выбранным оружием'''
        print('Рыцарь влетает в бой!')
        self._strike(target)

    def make_sound(self):
        '''Звук полёта'''
        print('вшшшшш')

    def attack_by_flight(self, target: Character):
        '''Особая атака с воздуха: бьёт выбранным оружием с полуторным уроном'''
        print('Рыцарь наносит эпическую атаку с воздуха!')
        self._strike(target, k=1.5)

class Archer(Hero):
    '''Лучник. Предпочитает дальний бой'''

    def attack(self, target: Character):
        '''Атакует цель выбранным оружием'''
        print('Лучник атакует!')
        self._strike(target)

    def make_sound(self):
        '''Лучник молчит, чтобы не выдать себя'''
        print('... ~ лучник предпочитает не выдавать себя ~')
        


class Goblin(Monster):
    '''Гоблин — слабый монстр, может лечиться, пока жив'''

    def attack(self, target: Character):
        '''Атакует цель; мёртвый гоблин атаковать не может (TargetError)'''
        if self._is_active:
            target.take_damage(DAMAGE)
            print(f'Гоблин нанес {DAMAGE} урона!')
        else:
            raise TargetError

    def make_sound(self):
        '''Рычание гоблина'''
        print('ГРРРРР')


class Skeleton(Monster):
    '''Скелет — нежить, лечение на него не действует'''

    def heal(self, amount: float):
        '''Ничего не делает: скелет не лечится'''
        if amount < 0:
            raise NegativeValueError
        print("скелет не получил никакой пользы с этого (((")

    def attack(self, target: Character):
        '''Атакует цель; мёртвый скелет атаковать не может (TargetError)'''
        if self._is_active:
            target.take_damage(DAMAGE)
            print(f'Скелет нанес {DAMAGE} урона!')
        else:
            raise TargetError

    def make_sound(self):
        '''Стук костей'''
        print('стучит костями')


class Dragon(Monster):
    '''Дракон — сильный летающий монстр'''

    def attack(self, target):
        '''Атакует цель; мёртвый дракон атаковать не может (TargetError)'''
        if self._is_active:
            target.take_damage(DAMAGE)
            print(f'Дракон нанес {DAMAGE} урона!')
        else:
            raise TargetError

    def make_sound(self):
        '''Рык дракона'''
        print('~летающе рычит~')

