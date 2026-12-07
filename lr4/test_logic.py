"""
Тесты pytest для модуля logic.
Запуск: pytest test_logic.py -v
"""
import pytest
import logic


class TestLinearFunction:
    def test_at_zero(self):
        assert logic.linear_function(0) == -2.0

    def test_at_two(self):
        assert logic.linear_function(2) == -1.0

    def test_at_hundred(self):
        assert logic.linear_function(100) == 48.0

    def test_negative(self):
        assert logic.linear_function(-4) == -4.0


class TestGenerateXValues:
    def test_basic_range(self):
        values = list(logic.generate_x_values(1.0, 0.5))
        assert values == [0.0, 0.5, 1.0]

    def test_invalid_limit(self):
        with pytest.raises(ValueError):
            list(logic.generate_x_values(-1, 0.01))

    def test_invalid_step(self):
        with pytest.raises(ValueError):
            list(logic.generate_x_values(1.0, 0))

    def test_negative_step(self):
        with pytest.raises(ValueError):
            list(logic.generate_x_values(1.0, -0.1))


class TestLinearGenerator:
    def test_first_value(self):
        gen = logic.linear_generator(10, 0.5)
        first = next(gen)
        assert first == -2.0

    def test_second_value(self):
        gen = logic.linear_generator(10, 0.5)
        next(gen)
        second = next(gen)
        assert second == -1.75


class TestTriangleCriterion:
    def test_valid_triangle(self):
        assert logic.triangle_criterion(3, 4, 5) is True

    def test_invalid_triangle(self):
        assert logic.triangle_criterion(1, 2, 10) is False

    def test_equal_sides(self):
        assert logic.triangle_criterion(5, 5, 5) is True

    def test_degenerate(self):
        assert logic.triangle_criterion(2, 2, 4) is False


class TestTriangleGenerator:
    def test_first_value(self):
        gen = logic.triangle_generator(2, 20)
        first = next(gen)
        assert first == (2, 2, 2, True)

    def test_second_value(self):
        gen = logic.triangle_generator(2, 20)
        next(gen)
        second = next(gen)
        assert second == (2, 2, 3, True)

    def test_third_value_invalid(self):
        gen = logic.triangle_generator(2, 20)
        next(gen)
        next(gen)
        third = next(gen)
        assert third == (2, 2, 4, False)

    def test_first_twenty(self):
        gen = logic.triangle_generator(2, 20)
        values = []
        for i, val in enumerate(gen):
            if i >= 20:
                break
            values.append(val)
        assert len(values) == 20

    def test_type_check(self):
        with pytest.raises(TypeError):
            list(logic.triangle_generator(2.0, 20))

    def test_negative_bounds(self):
        with pytest.raises(ValueError):
            list(logic.triangle_generator(-1, 10))


class TestParseNumbers:
    def test_basic(self):
        result = logic.parse_numbers("1 2 3 4 5")
        assert result == [1, 2, 3, 4, 5]

    def test_empty_string(self):
        with pytest.raises(ValueError):
            logic.parse_numbers("")

    def test_none(self):
        with pytest.raises(ValueError):
            logic.parse_numbers(None)

    def test_non_integers(self):
        with pytest.raises(ValueError):
            logic.parse_numbers("1 2 abc 4")

    def test_negative_numbers(self):
        result = logic.parse_numbers("-5 -3 0 7")
        assert result == [-5, -3, 0, 7]


class TestTop4Unique:
    def test_basic(self):
        result = logic.top4_unique("5 1 9 3 9 7 1 8 10")
        assert result == [10, 9, 8, 7]

    def test_exact_four(self):
        result = logic.top4_unique("4 3 2 1")
        assert result == [4, 3, 2, 1]

    def test_less_than_four(self):
        with pytest.raises(logic.NotEnoughUniqueValues):
            logic.top4_unique("1 1 2 2")

    def test_three_unique(self):
        with pytest.raises(logic.NotEnoughUniqueValues):
            logic.top4_unique("1 2 3 3")

    def test_empty(self):
        with pytest.raises(ValueError):
            logic.top4_unique("")

    def test_with_duplicates(self):
        result = logic.top4_unique("10 10 10 20 20 30 40 50 50")
        assert result == [50, 40, 30, 20]

    def test_negative_numbers(self):
        result = logic.top4_unique("-1 -5 -3 -10 -2")
        assert result == [-1, -2, -3, -5]


class TestPerformance:
    def test_benchmark_sequential(self):
        elapsed, count, total = logic.benchmark_sequential(1.0, 0.1)
        assert elapsed >= 0
        assert count > 0
        assert isinstance(total, float)

    def test_benchmark_parallel(self):
        elapsed, count, total = logic.benchmark_parallel(1.0, 0.1, workers=2)
        assert elapsed >= 0
        assert count > 0
        assert isinstance(total, float)

    def test_compare(self):
        result = logic.compare(1.0, 0.1, workers=2)
        assert 'sequential_time' in result
        assert 'parallel_time' in result
        assert 'speedup' in result
        assert result['speedup'] > 0

    def test_parallel_invalid_workers(self):
        elapsed, count, total = logic.benchmark_parallel(1.0, 0.1, workers=0)
        assert count > 0