
import os
import time
from concurrent.futures import ProcessPoolExecutor

# шаг изменения аргумента функции
STEP = 0.01


# исключение при недостаточном количестве уникальных значений
class NotEnoughUniqueValues(Exception):
    pass


def linear_function(x):
    # вычисление значения линейной функции
    return 0.5 * x - 2.0


def generate_x_values(limit, step=STEP):
    # генератор значений x от 0 до limit с заданным шагом
    if limit < 0:
        raise ValueError("Верхняя граница должна быть >= 0")
    if step <= 0:
        raise ValueError("Шаг должен быть > 0")

    x = 0.0
    while x <= limit + 1e-12:
        yield x
        x += step


def linear_generator(limit, step=STEP):
    # генератор значений линейной функции с использованием map()
    x_values = generate_x_values(limit, step)
    y_values = map(linear_function, x_values)
    yield from y_values


def triangle_criterion(a, b, c):
    # проверка выполнения неравенства треугольника
    sides = (a, b, c)
    total = sum(sides)
    return all(s < total - s for s in sides)


def triangle_generator(start=2, end=20):
    # генератор троек чисел из заданного диапазона
    if not isinstance(start, int) or not isinstance(end, int):
        raise TypeError("Границы диапазона должны быть целыми числами")
    if start < 0 or end < 0:
        raise ValueError("Границы должны быть неотрицательными")

    # последовательный перебор всех троек чисел
    a = start
    while a <= end:
        b = a
        while b <= end:
            c = b
            while c <= end:
                is_triangle = triangle_criterion(a, b, c)
                yield a, b, c, is_triangle
                c += 1
            b += 1
        a += 1


def parse_numbers(text):
    # проверка и разбор введенной строки с числами
    if text is None or not isinstance(text, str):
        raise ValueError("Введите числа через пробел")

    text = text.strip()
    if not text:
        raise ValueError("Введите числа через пробел")

    # разделение строки на отдельные элементы
    tokens = text.split()

    if not all(isinstance(t, str) for t in tokens):
        raise ValueError("Некорректный ввод")

    # фильтрация пустых элементов
    non_empty = filter(lambda t: t, tokens)

    # преобразование строковых значений в целые числа
    try:
        numbers = list(map(int, non_empty))
    except ValueError:
        raise ValueError("Нужно вводить только целые числа через пробел")

    return numbers


def top4_unique(text):
    # поиск четырех наибольших уникальных значений
    numbers = parse_numbers(text)

    # удаление повторяющихся значений
    unique = list(set(numbers))

    if not all(isinstance(n, int) for n in unique):
        raise ValueError("Все значения должны быть целыми числами")

    # проверка количества уникальных чисел
    if len(unique) < 4:
        raise NotEnoughUniqueValues("Нужно минимум 4 уникальных числа")

    # сортировка уникальных чисел по убыванию
    result = sorted(unique, key=lambda x: -x)

    # возврат первых четырех элементов
    return result[:4]


def _compute_chunk(args):
    # вычисление значений линейной функции для отдельной части диапазона
    start_index, count, step = args
    values = []
    x = start_index * step

    # последовательное вычисление значений внутри части диапазона
    for _ in range(count):
        y = linear_function(x)
        values.append(y)
        x += step

    return values


def parallel_linear_generator(limit, step=STEP, workers=None):
    # параллельный генератор значений с использованием ProcessPoolExecutor
    if limit < 0:
        raise ValueError("Верхняя граница должна быть >= 0")
    if step <= 0:
        raise ValueError("Шаг должен быть > 0")

    # расчет общего количества значений
    count = int(limit / step + 1e-12) + 1

    if count <= 0:
        return

    # определение количества процессов
    if workers is None:
        workers = os.cpu_count() or 1
    if workers < 1:
        workers = 1

    # расчет размера одной части диапазона
    chunk_size = max(1, count // workers)

    # разделение диапазона на отдельные задания
    tasks = []
    for start in range(0, count, chunk_size):
        real_count = min(chunk_size, count - start)
        tasks.append((start, real_count, step))

    # распределение заданий между процессами и получение результатов
    with ProcessPoolExecutor(max_workers=workers) as executor:
        for chunk_values in executor.map(_compute_chunk, tasks):
            for value in chunk_values:
                yield value


def benchmark_sequential(limit, step=STEP):
    # замер времени выполнения последовательной версии генератора
    start_time = time.perf_counter()
    count = 0
    total = 0.0

    # подсчет количества и суммы полученных значений
    for value in linear_generator(limit, step):
        count += 1
        total += value

    # расчет затраченного времени
    elapsed = time.perf_counter() - start_time
    return elapsed, count, total


def benchmark_parallel(limit, step=STEP, workers=None):
    # замер времени выполнения параллельной версии генератора
    start_time = time.perf_counter()
    count = 0
    total = 0.0

    # подсчет количества и суммы полученных значений
    for value in parallel_linear_generator(limit, step, workers):
        count += 1
        total += value

    # расчет затраченного времени
    elapsed = time.perf_counter() - start_time
    return elapsed, count, total


def compare(limit, step=STEP, workers=None):
    # сравнение производительности последовательной и параллельной версий

    # получение времени выполнения и результатов последовательной версии
    seq_time, seq_count, seq_total = benchmark_sequential(limit, step)

    # получение времени выполнения и результатов параллельной версии
    par_time, par_count, par_total = benchmark_parallel(limit, step, workers)

    # объединение результатов обеих версий с помощью zip()
    results = list(zip(
        ['Последовательно', 'Параллельно'],
        [seq_time, par_time],
        [seq_count, par_count],
        [seq_total, par_total]
    ))

    # проверка корректности структуры собранных результатов
    if not all(isinstance(r, tuple) for r in results):
        raise RuntimeError("Ошибка при сборе результатов")

    # расчет коэффициента ускорения параллельной версии
    speedup = seq_time / par_time if par_time > 0 else float('inf')

    # формирование словаря с итоговыми результатами сравнения
    return {
        'sequential_time': seq_time,
        'parallel_time': par_time,
        'speedup': speedup,
        'seq_count': seq_count,
        'par_count': par_count,
    }
