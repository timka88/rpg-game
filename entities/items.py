# TODO : переопределить str
from __future__ import annotations
from abc import ABC, abstractmethod
import math
from core.exceptions import NegativeValueError, NegativeWearLevelError, TargetError, OverflowLimitError


class Item(ABC): 
    '''базовый класс для всех предметов'''
    def __new__(cls, *args, **kwargs):
        if cls is Item:
            raise TypeError("Нельзя создавать экземпляры базового класса Item")   
        return super().__new__(cls)

class BreakableItem(Item, ABC):
    '''базовый класс для предметов, которые могут изнашиваться'''

    def __init__(self, wear_lvl: float, wear_lvl_max: float):
        self.__wear_lvl_max = wear_lvl_max
        if wear_lvl_max >= wear_lvl:
            self._wear_lvl = wear_lvl
        else:
            raise OverflowLimitError
        self.__is_broken = False


    def __new__(cls, *args, **kwargs):
        if cls is BreakableItem:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса BreakableItem")   
        return super().__new__(cls)


    @property
    def is_broken(self) -> bool:
        return self.__is_broken
 
    @property
    def wear_lvl(self) -> float:
        return self._wear_lvl
 
    @property
    def wear_lvl_max(self) -> float:
        return self.__wear_lvl_max
 
    def lose_wear_lvl(self, amount: float):
        if self.is_broken:
            raise TargetError
        if amount < 0:
            raise NegativeValueError
        
        new_wear_lvl = self._wear_lvl - amount
        if new_wear_lvl < 0:
            raise NegativeWearLevelError
 
        self._wear_lvl = new_wear_lvl
        if new_wear_lvl == 0:
            self.__is_broken = True

    def set_wear_lvl(self, n):
        if not math.isinf(n) :
            if self.wear_lvl + n <= self.__wear_lvl_max:
                self.wear_lvl += n
            else:
                raise OverflowLimitError('сумма превышает допустимый максимум')
        else:
            self.wear_lvl += n
    
    def get_wear_lvl(self):
        return self._wear_lvl
            

class UnbreakableItem(Item, ABC):
    '''абстркатный класс для предметов, которые не имеют износа'''
    def __new__(cls, *args, **kwargs):
        if cls is UnbreakableItem:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса UnbreakableItem")   
        return super().__new__(cls)

class Weapon(BreakableItem, ABC):
    '''абстрактный класс для всех типов оружия'''
    
    def __init__(self, amount_of_damage: float, wear_lvl: float, wear_lvl_max: float):
        super().__init__(wear_lvl, wear_lvl_max)
        self.amount_of_damage = amount_of_damage

    def __new__(cls, *args, **kwargs):
        if cls is Weapon:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса Weapon")   
        return super().__new__(cls)
    
    @abstractmethod
    def attack(self, target: Character, k: float = 1, magic_k: float = 0):
        '''наносит цели урон amount * k + amount * magic_k;
        если итог отрицательный (вредная магия) — цель лечится на эту величину'''
        damage = self.amount_of_damage * k + self.amount_of_damage * magic_k
        if damage >= 0:
            target.take_damage(damage)
            print(f'Нанесено {damage} урона')
        else:
            target.heal(-damage)
            print(f'Магия обернулась против героя: цель вылечена на {-damage}')

class Sword(Weapon):
    '''меч: средний урон, средняя прочность'''

    def __init__(self, amount_of_damage: float = 15, wear_lvl: float = 100, wear_lvl_max: float = 100):
        super().__init__(amount_of_damage, wear_lvl, wear_lvl_max)

    def attack(self, target: Character, k: float = 1, magic_k: float = 0):
        '''бьёт цель мечом, тратит 5 ед. прочности, наносит урон'''
        self.lose_wear_lvl(min(5, self.wear_lvl))
        print('Взмах мечом!')
        super().attack(target, k, magic_k)

class Spear(Weapon):
    '''копьё: высокий урон, но быстро изнашивается'''

    def __init__(self, amount_of_damage: float = 20, wear_lvl: float = 70, wear_lvl_max: float = 70):
        super().__init__(amount_of_damage, wear_lvl, wear_lvl_max)

    def attack(self, target: Character, k: float = 1, magic_k: float = 0):
        '''колет цель копьём, тратит 7 ед. прочности, наносит урон'''
        self.lose_wear_lvl(min(7, self.wear_lvl))
        print('Выпад копьём!')
        super().attack(target, k, magic_k)

class Bow(Weapon):
    '''лук: дальний бой, тратит стрелы'''

    def __init__(self, amount_of_damage: float = 12, wear_lvl: float = 80, wear_lvl_max: float = 80, arrows: int = 20):
        super().__init__(amount_of_damage, wear_lvl, wear_lvl_max)
        self.arrows = arrows

    def attack(self, target: Character, k: float = 1, magic_k: float = 0):
        '''стреляет в цель из лука: тратит одну стрелу и 3 ед. прочности, наносит урон'''
        if self.arrows <= 0:
            raise TargetError
        self.arrows -= 1
        self.lose_wear_lvl(min(3, self.wear_lvl))
        print('Выстрел из лука!')
        super().attack(target, k, magic_k)

class Armour(BreakableItem, ABC):

    def __init__(self, wear_lvl, wear_lvl_max):
        super().__init__(wear_lvl, wear_lvl_max)

    def get_amount_of_protect(self):
        '''возвращает, сколько урона броня может поглотить прямо сейчас'''
        return self.wear_lvl

    def defend(self, damage: float):
        '''поглощает урон и возвращает часть, прошедшую сквозь броню'''
        if self.is_broken:
            return damage

        absorbed = min(self.wear_lvl, damage)
        self.lose_wear_lvl(absorbed)
        return damage - absorbed


class DiamondArmour(Armour):
    def __init__(self, wear_lvl = 50, wear_lvl_max = 50):
        super().__init__(wear_lvl, wear_lvl_max)

class IronArmour(Armour):
    def __init__(self, wear_lvl = 30, wear_lvl_max = 30):
        super().__init__(wear_lvl, wear_lvl_max)
    
class WoodenArmour(Armour):
    def __init__(self, wear_lvl = 10, wear_lvl_max = 10):
        super().__init__(wear_lvl, wear_lvl_max)

