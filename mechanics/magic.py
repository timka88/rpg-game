from abc import ABC, abstractmethod
from entities.items import UnbreakableItem


class MagicItems(UnbreakableItem, ABC):
    '''абстрактный класс для всех магических предметов; действуют, пока лежат в инвентаре'''

    def __new__(cls, *args, **kwargs):
        if cls is MagicItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicItems")
        return super().__new__(cls)


class MagicDamageItems(MagicItems, ABC):
    '''абстрактный класс для магических предметов, влияющих на любой урон персонажа'''

    def __new__(cls, *args, **kwargs):
        if cls is MagicDamageItems:
            raise TypeError("Нельзя создавать экземпляры абстрактного класса MagicDamageItems")
        return super().__new__(cls)

    def __init__(self, magic_k: float):
        self.magic_k = magic_k

    def get_magic_k(self):
        '''коэффициент бафа (0 — не влияет)'''
        return self.magic_k


class StrengthRing(MagicDamageItems):
    '''кольцо силы: +20% к любому урону'''

    def __init__(self, magic_k: float = 0.2):
        super().__init__(magic_k)


class CursedAmulet(MagicDamageItems):
    '''проклятый амулет: −50% к любому урону'''

    def __init__(self, magic_k: float = -0.5):
        super().__init__(magic_k)


class MagicHealItems(MagicItems, ABC):
    '''класс магических предметов, способствующие хиллу'''


class MagicSpecialItems(MagicItems, ABC):
    '''класс магических предметов, способствующие изменению уже существующих свойств'''
