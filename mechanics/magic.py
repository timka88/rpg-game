from abc import ABC, abstractmethod
from entities.items import UnbreakableItem, BreakableItem, TargetError


class MagicItems(UnbreakableItem, ABC):
    '''абстрактный класс для всех магических предметов; действуют, пока лежат в инвентаре'''

    def __new__(cls, *args, **kwargs):
        if cls is MagicItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicItems")
        return super().__new__(cls)

    def __init__(self, magic_k: float):
        self.magic_k = magic_k

    def get_magic_k(self):
        '''коэффициент магии (0 — не влияет)'''
        return self.magic_k


class MagicDamageItems(MagicItems, ABC):
    '''абстрактный класс для магических предметов, влияющих на любой урон персонажа'''

    def __new__(cls, *args, **kwargs):
        if cls is MagicDamageItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicDamageItems")
        return super().__new__(cls)

class StrengthRing(MagicDamageItems):
    '''кольцо силы: +20% к любому урону'''

    def __init__(self, magic_k: float = 0.2):
        super().__init__(magic_k)


class CursedAmulet(MagicDamageItems):
    '''проклятый амулет: −50% к любому урону'''

    def __init__(self, magic_k: float = -0.5):
        super().__init__(magic_k)


class MagicHealItems(MagicItems, ABC):
    '''абстрактный класс для магических предметов, влияющих на лечение персонажа'''

    def __new__(cls, *args, **kwargs):
        if cls is MagicHealItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicHealItems")
        return super().__new__(cls)


class Amulet(MagicHealItems):
    '''амулет: +20% к лечению'''

    def __init__(self, magic_k: float = 0.2):
        super().__init__(magic_k)


class SpiritRock(MagicHealItems):
    '''камень духа: лечение вдвое сильнее (+100%)'''

    def __init__(self, magic_k: float = 1):
        super().__init__(magic_k)


class MagicSpecialItems(MagicItems, ABC):
    '''класс магических предметов, способствующие изменению уже существующих свойств'''
    def __new__(cls, *args, **kwargs):
        if cls is MagicHealItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicHealItems")
        return super().__new__(cls)

    @abstractmethod
    def super_heal(self, target : BreakableItem):
        if isinstance(target, BreakableItem):
            target.set_wear_lvl(float('inf'))
        else:
            raise TargetError
    
    def almost_super_heal(self, target : BreakableItem, amount):
        if isinstance(target, BreakableItem):
            target.set_wear_lvl(target.get_wear_lvl() * 1.5)
        else:
            raise TargetError