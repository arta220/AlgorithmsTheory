#!/usr/bin/env python3
# -*- coding: utf-8 -*-
def lab_8():
    # В саду сорвали цветы
    garden = ('ромашка', 'роза', 'одуванчик', 'ромашка', 'гладиолус', 'подсолнух', 'роза', )

    # На лугу сорвали цветы
    meadow = ('клевер', 'одуванчик', 'ромашка', 'клевер', 'мак', 'одуванчик', 'ромашка', )

    forest = set(("трава1","трава2", "трава2", "клевер", "трава3", "одуванчик"))
    # Создайте множество цветов, произрастающих в саду и на лугу
    # garden_set =
    # meadow_set =
    # TODO здесь ваш
    garden_set = set(garden)
    meadow_set = set(meadow)
    forest_set = set(forest)
    # Все
    print(garden_set | meadow_set | forest_set)
    # во всех
    print(garden_set & meadow_set & forest_set)
    #  только в саду
    print(garden_set - meadow_set - forest_set)
    #только на лугу
    print(meadow_set - garden_set - forest_set)
    # только в лесу
    print(forest_set - garden_set - meadow_set)
    #  в саду и на лугу, но не в лесу
    print((garden_set & meadow_set) - forest_set)
    # в саду и в лесу, но не на лугу
    print((garden_set & forest_set) - meadow_set)
    #  на лугу и в лесу, но не в саду
    print((meadow_set & forest_set) - garden_set)
