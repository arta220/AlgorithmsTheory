#!/usr/bin/env python3
# -*- coding: utf-8 -*-
def lab_1():
    # Есть значение радиуса круга
    radius = 42

    # Выведите на консоль значение площади этого круга с точностью до 4-х знаков после запятой
    # подсказки:
    #       формулу можно подсмотреть в интернете,
    #       пи возьмите равным 3.1415926
    #       точность указывается в функции round()
    # TODO здесь ваш код
    

        
    def circle_square(radius):
        pi = 3.1415926
        square =  round(pi*radius**2,4)
        print(f"Square = {square} ")
    circle_square(radius)
    # Далее, пусть есть координаты точки
    point_1 = (23, 34)
    # где 23 - координата х, 34 - координата у

    # Если точка point лежит внутри того самого круга [центр в начале координат (0, 0), radius = 42],
    # то выведите на консоль True, Или False, если точка лежит вовне круга.
    # подсказки:
    #       нужно определить расстояние от этой точки до начала координат (0, 0)
    #       формула так же есть в интернете
    #       квадратный корень - это возведение в степень 0.5
    #       операции сравнения дают булевы константы True и False
    # TODO здесь ваш код
    def is_point_inside_circle(point:tuple, radius):
        distance = (point_1[0]**2 + point_1[1]**2)**0.5
        print(f"POINT IN CIRCLE: {radius>=distance}")
    is_point_inside_circle(point_1,radius)
    
    def is_point_inside_square(point:tuple, radius:int):
        print (f"Point in square: {abs(point[1]) <= radius and abs(point[0]) <= radius}")




    # Аналогично для другой точки
    point_2 = (30, 30)
    point_3 = (60, 60)
    point_4 = (20,20)
    # Если точка point_2 лежит внутри круга (radius = 42), то выведите на консоль True,
    # Или False, если точка лежит вовне круга.
    # TODO здесь ваш код
    is_point_inside_circle(point_2,radius)

    print("ДОПОЛНИТЕЛЬНОЕ ЗАДАНИЕ")
    print(f"Квадрат со стороной {radius * 2} в начале координат")
    print(f"point_3 = {point_3}")
    is_point_inside_circle(point_3,radius)
    is_point_inside_square(point_3, radius)
    print(f"point_4 = {point_4}")
    is_point_inside_circle(point_4,radius)
    is_point_inside_square(point_4, radius)





    # Пример вывода на консоль:
    #
    # 77777.7777
    # False
    # False
