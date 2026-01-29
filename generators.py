"""
Генератор математических заданий для 5-6 классов.
Реализует две темы: Устный счёт и Площадь прямоугольника.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import random
from typing import List, Dict, Any, Optional
import json


@dataclass
class Task:
    """
    Структура математического задания.
    
    Поля:
        theme: Тема задания (например, "Устный счёт")
        type: Тип задания (например, "Сложение двузначных чисел")
        id: Уникальный идентификатор в формате ДДММГГГГЧЧММССN
        problem_latex: Условие задачи в формате LaTeX
        answer_latex: Ответ в формате LaTeX
        solution_latex: Пошаговое решение в формате LaTeX
    """
    theme: str
    type: str
    id: str
    problem_latex: str
    answer_latex: str
    solution_latex: str

    def to_dict(self) -> Dict[str, Any]:
        """Преобразует задание в словарь для сериализации в JSON."""
        return {
            "theme": self.theme,
            "type": self.type,
            "id": self.id,
            "problem_latex": self.problem_latex,
            "answer_latex": self.answer_latex,
            "solution_latex": self.solution_latex
        }


def generate_id(task_number: int) -> str:
    """
    Генерирует уникальный идентификатор задания в формате ДДММГГГГЧЧММССN.
    
    Аргументы:
        task_number: Порядковый номер задания в текущей генерации (начиная с 1)
    
    Возвращает:
        Строка с уникальным ID.
    
    Пример:
        29.01.2026 14:10:11, задание №1 → "290120261410111"
    """
    now = datetime.now()
    date_part = now.strftime("%d%m%Y%H%M%S")
    return f"{date_part}{task_number}"


class BaseTaskGenerator(ABC):
    """
    Абстрактный базовый класс для генераторов математических заданий.
    
    Обеспечивает:
        - Единый интерфейс генерации
        - Механизм повторных попыток при неудачной генерации
        - Валидацию заданий
    """
    
    def __init__(self, theme: str):
        """
        Инициализирует генератор с указанной темой.
        
        Аргументы:
            theme: Тема заданий (например, "Устный счёт")
        """
        self.theme = theme
    
    @abstractmethod
    def generate(self, count_config: Dict[str, int]) -> List[Task]:
        """
        Генерирует задания согласно конфигурации количества для каждого типа.
        
        Аргументы:
            count_config: Словарь вида {тип_задания: количество}
            
        Возвращает:
            Список объектов Task.
        """
        pass
    
    def _generate_with_retry(self, generator_func, max_attempts: int = 10) -> Task:
        """
        Генерирует одно задание с механизмом повторных попыток.
        
        Аргументы:
            generator_func: Функция, генерирующая задание
            max_attempts: Максимальное количество попыток
            
        Возвращает:
            Валидное задание типа Task.
            
        Исключения:
            RuntimeError: Если не удалось сгенерировать задание за отведённое число попыток
        """
        for attempt in range(max_attempts):
            try:
                task = generator_func()
                # Базовая валидация: все поля должны быть непустыми
                if all([task.problem_latex, task.answer_latex, task.solution_latex]):
                    return task
            except (AssertionError, ValueError, ZeroDivisionError, TypeError) as e:
                continue
        
        raise RuntimeError(f"Не удалось сгенерировать задание после {max_attempts} попыток")


class MentalArithmeticGenerator(BaseTaskGenerator):
    """
    Генератор заданий по устному счёту (12 типов заданий).
    
    Реализует все типы заданий с обязательной валидацией на решаемость.
    """
    
    def __init__(self):
        super().__init__(theme="Устный счёт")
        # Словарь с описаниями типов заданий для отображения в интерфейсе
        self.task_types = {
            "1.1": "Сложение двузначных чисел",
            "1.2": "Вычитание двузначных чисел",
            "1.3": "Умножение на однозначное",
            "1.4": "Деление нацело",
            "1.5": "Текстовая задача (деревья)",
            "1.6": "На сколько меньше?",
            "1.7": "Во сколько раз больше?",
            "1.8": "Число больше на X",
            "1.9": "Число меньше на X",
            "1.10": "Число больше в X раз",
            "1.11": "Число меньше в X раз",
            "1.12": "Перевод единиц измерения"
        }
    
    def generate(self, count_config: Dict[str, int]) -> List[Task]:
        """
        Генерирует задания согласно конфигурации количества для каждого типа.
        
        Аргументы:
            count_config: Словарь вида {"1.1": количество, "1.2": количество, ...}
        
        Возвращает:
            Список сгенерированных заданий.
        """
        tasks: List[Task] = []
        task_counter = 1
        
        # Словарь маппинга типа на метод генерации
        generators_map = {
            "1.1": self._generate_addition,
            "1.2": self._generate_subtraction,
            "1.3": self._generate_multiplication,
            "1.4": self._generate_division,
            "1.5": self._generate_text_trees,
            "1.6": self._generate_difference,
            "1.7": self._generate_ratio_greater,
            "1.8": self._generate_greater_by,
            "1.9": self._generate_less_by,
            "1.10": self._generate_greater_times,
            "1.11": self._generate_less_times,
            "1.12": self._generate_units_conversion
        }
        
        # Генерация заданий для каждого типа
        for task_type, count in count_config.items():
            if count <= 0:
                continue
            
            generator_func = generators_map.get(task_type)
            if not generator_func:
                raise ValueError(f"Неизвестный тип задания: {task_type}")
            
            for _ in range(count):
                task = self._generate_with_retry(generator_func)
                task.id = generate_id(task_counter)
                task_counter += 1
                tasks.append(task)
        
        return tasks
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.1 — Сложение двузначных чисел
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_addition(self) -> Task:
        """Генерирует задание на сложение двузначных чисел."""
        a = random.randint(10, 99)
        b = random.randint(10, 99)
        while b == a:  # Обеспечиваем, что числа разные
            b = random.randint(10, 99)
        
        result = a + b
        assert result > 0, "Результат сложения должен быть положительным"
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.1"],
            id="",  # Будет установлен позже
            problem_latex=f"${a} + {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} + {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.2 — Вычитание двузначных чисел
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_subtraction(self) -> Task:
        """Генерирует задание на вычитание двузначных чисел."""
        a = random.randint(20, 99)
        b = random.randint(10, a - 5)  # Гарантируем разницу минимум 5
        
        result = a - b
        assert a > b, "Уменьшаемое должно быть больше вычитаемого"
        assert result >= 5, "Результат должен быть не менее 5"
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.2"],
            id="",
            problem_latex=f"${a} - {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} - {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.3 — Умножение на однозначное
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_multiplication(self) -> Task:
        """Генерирует задание на умножение двузначного на однозначное."""
        a = random.randint(10, 99)
        b = random.randint(2, 9)
        
        result = a * b
        assert result <= 500, "Результат умножения не должен превышать 500"
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.3"],
            id="",
            problem_latex=f"${a} \\times {b} = ?$",
            answer_latex=f"${result}$",
            solution_latex=f"${a} \\times {b} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.4 — Деление нацело (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_division(self) -> Task:
        """Генерирует задание на деление нацело (обратный метод)."""
        # Шаг 1: Генерируем делитель
        divisor = random.randint(2, 9)
        # Шаг 2: Генерируем результат (частное)
        quotient = random.randint(10, 99)
        # Шаг 3: Вычисляем делимое
        dividend = divisor * quotient
        
        assert dividend % divisor == 0, "Деление должно быть без остатка"
        assert dividend <= 500, "Делимое не должно превышать 500"
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.4"],
            id="",
            problem_latex=f"${dividend} : {divisor} = ?$",
            answer_latex=f"${quotient}$",
            solution_latex=f"${dividend} : {divisor} = {quotient}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.5 — Текстовая задача (деревья)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_text_trees(self) -> Task:
        """Генерирует текстовую задачу про деревья/растения."""
        # Варианты объектов для разнообразия
        objects_pairs = [
            ("дубы", "берёзы"),
            ("яблони", "груши"),
            ("розы", "тюльпаны"),
            ("клёны", "липы"),
            ("ель", "сосны")
        ]
        
        obj1, obj2 = random.choice(objects_pairs)
        n = random.randint(2, 15)  # Количество первого типа
        k = random.randint(2, 5)   # Множитель
        
        birches_count = n * k
        total = n + birches_count
        
        assert total <= 100, "Общее количество не должно превышать 100"
        
        # Формируем условие
        problem_text = f"В сквере растут {obj1} и {obj2}. {obj1.capitalize()} всего {n}, а {obj2} в {k} раза больше. Сколько всего деревьев растёт в сквере?"
        
        # Многошаговое решение с пояснениями
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{{obj2.capitalize()}: }} & {n} \\times {k} = {birches_count} \\\\\n"
            f"\\text{{Всего: }} & {n} + {birches_count} = {total}\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.5"],
            id="",
            problem_latex=f"$\\text{{{problem_text}}}$",
            answer_latex=f"${total}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.6 — На сколько меньше?
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_difference(self) -> Task:
        """Генерирует задание 'На сколько число A меньше числа B?'."""
        diff = random.randint(5, 50)
        a = random.randint(10, 80)
        b = a + diff
        
        assert b <= 99, "Второе число не должно превышать 99"
        
        problem_latex = f"На сколько число ${a}$ меньше числа ${b}$?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.6"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${diff}$",
            solution_latex=f"${b} - {a} = {diff}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.7 — Во сколько раз больше? (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_ratio_greater(self) -> Task:
        """Генерирует задание 'Во сколько раз A больше B?' (обратный метод)."""
        b = random.randint(5, 30)  # Меньшее число
        k = random.randint(2, 9)   # Кратность
        a = b * k                  # Большее число
        
        assert a % b == 0, "Большее число должно делиться на меньшее без остатка"
        assert a <= 270, "Большее число не должно превышать 270"
        
        problem_latex = f"Во сколько раз ${a}$ больше ${b}$?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.7"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${k}$",
            solution_latex=f"${a} : {b} = {k}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.8 — Число больше на X
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_greater_by(self) -> Task:
        """Генерирует задание 'Какое число больше A на X?'."""
        a = random.randint(20, 80)
        d = random.randint(10, 40)
        result = a + d
        
        assert result <= 150, "Результат не должен превышать 150"
        
        problem_latex = f"Какое число больше ${a}$ на ${d}$?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.8"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${result}$",
            solution_latex=f"${a} + {d} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.9 — Число меньше на X
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_less_by(self) -> Task:
        """Генерирует задание 'Какое число меньше A на X?'."""
        d = random.randint(10, 50)
        a = random.randint(d + 10, 90)  # Гарантируем, что результат будет ≥ 10
        result = a - d
        
        assert result >= 5, "Результат должен быть не менее 5"
        
        problem_latex = f"Какое число меньше ${a}$ на ${d}$?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.9"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${result}$",
            solution_latex=f"${a} - {d} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.10 — Число больше в X раз
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_greater_times(self) -> Task:
        """Генерирует задание 'Какое число больше A в X раз?'."""
        a = random.randint(10, 50)
        k = random.randint(2, 5)
        result = a * k
        
        assert result <= 250, "Результат не должен превышать 250"
        
        problem_latex = f"Какое число больше ${a}$ в ${k}$ раза?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.10"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${result}$",
            solution_latex=f"${a} \\times {k} = {result}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.11 — Число меньше в X раз (ОБРАТНЫЙ МЕТОД)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_less_times(self) -> Task:
        """Генерирует задание 'Какое число меньше A в X раз?' (обратный метод)."""
        k = random.randint(2, 5)       # Делитель (кратность)
        quotient = random.randint(10, 40)  # Результат деления
        a = quotient * k               # Исходное число
        
        assert a % k == 0, "Исходное число должно делиться на кратность без остатка"
        assert 20 <= a <= 100, "Исходное число должно быть в диапазоне [20, 100]"
        
        problem_latex = f"Какое число меньше ${a}$ в ${k}$ раза?"
        return Task(
            theme=self.theme,
            type=self.task_types["1.11"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${quotient}$",
            solution_latex=f"${a} : {k} = {quotient}$"
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 1.12 — Перевод единиц измерения
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_units_conversion(self) -> Task:
        """Генерирует задание на перевод дециметров и сантиметров в сантиметры."""
        dm = random.randint(1, 9)  # Дециметры
        cm = random.randint(0, 9)  # Сантиметры
        
        total_cm = dm * 10 + cm
        
        problem_latex = f"$\\text{{Выразите в сантиметрах: }} {dm} \\text{{ дм }} {cm} \\text{{ см.}}$"
        solution_latex = f"${dm} \\times 10 + {cm} = {total_cm}$"
        
        return Task(
            theme=self.theme,
            type=self.task_types["1.12"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${total_cm}$",
            solution_latex=solution_latex
        )


class RectangleAreaGenerator(BaseTaskGenerator):
    """
    Генератор заданий по площади прямоугольника (14 типов заданий).
    
    Реализует все типы заданий с обязательной валидацией на решаемость.
    """
    
    def __init__(self):
        super().__init__(theme="Площадь прямоугольника")
        # Словарь с описаниями типов заданий для отображения в интерфейсе
        self.task_types = {
            "12.1": "Прямоугольник по двум сторонам",
            "12.2": "Квадрат по стороне",
            "12.3": "Сторона + разница",
            "12.4": "Сторона + кратность",
            "12.5": "Периметр + одна сторона",
            "12.6": "Периметр + кратность сторон",
            "12.7": "Квадрат по периметру",
            "12.8": "Периметр + кратность сторон (сложный)",
            "12.9": "Периметр + разница сторон",
            "12.10": "Перевод гектаров в ары",
            "12.11": "Перевод м² в ары",
            "12.12": "Перевод аров и гектаров в м²",
            "12.13": "Перевод дм² и м² в см²",
            "12.14": "Равные площади фигур"
        }
    
    def generate(self, count_config: Dict[str, int]) -> List[Task]:
        """
        Генерирует задания согласно конфигурации количества для каждого типа.
        
        Аргументы:
            count_config: Словарь вида {"12.1": количество, "12.2": количество, ...}
        
        Возвращает:
            Список сгенерированных заданий.
        """
        tasks: List[Task] = []
        task_counter = 1
        
        # Словарь маппинга типа на метод генерации
        generators_map = {
            "12.1": self._generate_by_sides,
            "12.2": self._generate_square_by_side,
            "12.3": self._generate_side_plus_diff,
            "12.4": self._generate_side_times_k,
            "12.5": self._generate_perimeter_one_side,
            "12.6": self._generate_perimeter_ratio_simple,
            "12.7": self._generate_square_by_perimeter,
            "12.8": self._generate_perimeter_ratio_complex,
            "12.9": self._generate_perimeter_diff,
            "12.10": self._generate_ha_to_a,
            "12.11": self._generate_m2_to_a,
            "12.12": self._generate_a_ha_to_m2,
            "12.13": self._generate_dm2_m2_to_cm2,
            "12.14": self._generate_equal_areas
        }
        
        # Генерация заданий для каждого типа
        for task_type, count in count_config.items():
            if count <= 0:
                continue
            
            generator_func = generators_map.get(task_type)
            if not generator_func:
                raise ValueError(f"Неизвестный тип задания: {task_type}")
            
            for _ in range(count):
                task = self._generate_with_retry(generator_func)
                task.id = generate_id(task_counter)
                task_counter += 1
                tasks.append(task)
        
        return tasks
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.1 — Прямоугольник по двум сторонам
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_by_sides(self) -> Task:
        """Генерирует задание на площадь прямоугольника по двум сторонам."""
        a = random.randint(4, 99)
        b = random.randint(4, 99)
        
        area = a * b
        
        problem_latex = f"Вычислите площадь прямоугольника, соседние стороны которого равны ${a}$ см и ${b}$ см. Ответ дайте в квадратных сантиметрах."
        solution_latex = f"${a} \\times {b} = {area} \\text{{ см}}^2$"
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.1"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.2 — Квадрат по стороне
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_square_by_side(self) -> Task:
        """Генерирует задание на площадь квадрата по стороне."""
        a = random.randint(10, 99)
        
        area = a * a
        
        problem_latex = f"Вычислите площадь квадрата, сторона которого равна ${a}$ см. Ответ дайте в квадратных сантиметрах."
        solution_latex = f"${a}^2 = {a} \\times {a} = {area} \\text{{ см}}^2$"
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.2"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.3 — Сторона + разница
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_side_plus_diff(self) -> Task:
        """Генерирует задание на площадь прямоугольника, где одна сторона длиннее другой на заданное значение."""
        a = random.randint(20, 99)
        diff = random.randint(5, 50)
        b = a + diff
        
        area = a * b
        
        problem_latex = f"Найдите площадь прямоугольника, если одна из его сторон равна ${a}$ см, а другая на ${diff}$ см длиннее."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Вторая сторона: }} & {a} + {diff} = {b} \\text{{ см}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ см}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.3"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.4 — Сторона + кратность
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_side_times_k(self) -> Task:
        """Генерирует задание на площадь прямоугольника, где одна сторона короче/длиннее другой в заданное число раз."""
        # Случайно выбираем: короче или длиннее
        if random.choice([True, False]):
            # Короче
            longer = random.randint(20, 99)
            k = random.randint(2, 5)
            shorter = longer // k
            # Убедимся, что деление целое
            if longer % k != 0:
                longer = shorter * k
            a, b = longer, shorter
            relation = "короче"
        else:
            # Длиннее
            shorter = random.randint(10, 50)
            k = random.randint(2, 5)
            longer = shorter * k
            a, b = shorter, longer
            relation = "длиннее"
        
        area = a * b
        
        problem_latex = f"Найдите площадь прямоугольника, если одна из его сторон равна ${a}$ см, а другая в ${k}$ раза {relation}."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Вторая сторона: }} & {a} \\times {k} = {b} \\text{{ см}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ см}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.4"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.5 — Периметр + одна сторона
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_perimeter_one_side(self) -> Task:
        """Генерирует задание на площадь прямоугольника по периметру и одной стороне."""
        # Генерируем стороны
        a = random.randint(20, 99)
        b = random.randint(20, 99)
        
        perimeter = 2 * (a + b)
        area = a * b
        
        problem_latex = f"Периметр прямоугольника равен ${perimeter}$ дм, а одна из его сторон - ${a}$ дм. Найдите площадь прямоугольника."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Сумма сторон: }} & {perimeter} : 2 = {a + b} \\text{{ дм}} \\\\\n"
            f"\\text{{Вторая сторона: }} & {a + b} - {a} = {b} \\text{{ дм}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ дм}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.5"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.6 — Периметр + кратность сторон (простой)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_perimeter_ratio_simple(self) -> Task:
        """Генерирует задание на площадь прямоугольника по периметру и кратности сторон."""
        # Генерируем меньшую сторону и кратность
        k = random.randint(2, 5)
        x = random.randint(10, 50)
        
        a = x
        b = k * x
        perimeter = 2 * (a + b)
        area = a * b
        
        problem_latex = f"Найдите площадь прямоугольника, если его периметр равен ${perimeter}$ см, и он больше одной из его сторон в ${k+1}$ раз."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Сумма сторон: }} & {perimeter} : 2 = {a + b} \\text{{ см}} \\\\\n"
            f"\\text{{Пусть меньшая сторона }} x\\text{{, тогда большая }} {k}x \\\\\n"
            f"x + {k}x = {a + b} \\Rightarrow {k+1}x = {a + b} \\Rightarrow x = {x} \\text{{ см}} \\\\\n"
            f"\\text{{Стороны: }} & {a} \\text{{ см и }} {b} \\text{{ см}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ см}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.6"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.7 — Квадрат по периметру
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_square_by_perimeter(self) -> Task:
        """Генерирует задание на площадь квадрата по периметру."""
        # Генерируем сторону так, чтобы периметр делился на 4
        side = random.randint(20, 99)
        perimeter = 4 * side
        area = side * side
        
        problem_latex = f"Вычислите площадь квадрата, периметр которого равен ${perimeter}$ см. Ответ дайте в квадратных сантиметрах."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Сторона квадрата: }} & {perimeter} : 4 = {side} \\text{{ см}} \\\\\n"
            f"\\text{{Площадь: }} & {side}^2 = {area} \\text{{ см}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.7"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.8 — Периметр + кратность сторон (сложный)
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_perimeter_ratio_complex(self) -> Task:
        """Генерирует задание на площадь прямоугольника по периметру и кратности сторон (сложный случай)."""
        # Генерируем меньшую сторону и кратность
        k = random.randint(3, 8)  # Большая кратность для сложности
        x = random.randint(5, 20)
        
        a = x
        b = k * x
        perimeter_cm = 2 * (a + b)
        # Переводим в метры и см для усложнения
        perimeter_m = perimeter_cm // 100
        perimeter_remainder = perimeter_cm % 100
        
        if perimeter_m > 0:
            perimeter_text = f"{perimeter_m} м {perimeter_remainder} см"
        else:
            perimeter_text = f"{perimeter_remainder} см"
        
        area = a * b
        
        problem_latex = f"Найдите площадь прямоугольника, если его периметр равен ${perimeter_text}$, а одна из сторон больше другой в ${k}$ раз."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Периметр в см: }} & {perimeter_cm} \\text{{ см}} \\\\\n"
            f"\\text{{Сумма сторон: }} & {perimeter_cm} : 2 = {a + b} \\text{{ см}} \\\\\n"
            f"\\text{{Пусть меньшая сторона }} x\\text{{, тогда большая }} {k}x \\\\\n"
            f"x + {k}x = {a + b} \\Rightarrow {k+1}x = {a + b} \\Rightarrow x = {x} \\text{{ см}} \\\\\n"
            f"\\text{{Стороны: }} & {a} \\text{{ см и }} {b} \\text{{ см}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ см}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.8"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.9 — Периметр + разница сторон
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_perimeter_diff(self) -> Task:
        """Генерирует задание на площадь прямоугольника по периметру и разнице сторон."""
        # Генерируем меньшую сторону и разницу
        diff = random.randint(5, 30)
        x = random.randint(20, 60)
        
        a = x
        b = x + diff
        perimeter = 2 * (a + b)
        area = a * b
        
        problem_latex = f"Периметр прямоугольника равен ${perimeter}$ дм, а одна из его сторон на ${diff}$ дм меньше другой. Найдите площадь прямоугольника."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Сумма сторон: }} & {perimeter} : 2 = {a + b} \\text{{ дм}} \\\\\n"
            f"\\text{{Пусть меньшая сторона }} x\\text{{, тогда большая }} x + {diff} \\\\\n"
            f"x + (x + {diff}) = {a + b} \\Rightarrow 2x + {diff} = {a + b} \\Rightarrow x = {x} \\text{{ дм}} \\\\\n"
            f"\\text{{Стороны: }} & {a} \\text{{ дм и }} {b} \\text{{ дм}} \\\\\n"
            f"\\text{{Площадь: }} & {a} \\times {b} = {area} \\text{{ дм}}^2\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.9"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${area}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.10 — Перевод гектаров в ары
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_ha_to_a(self) -> Task:
        """Генерирует задание на перевод гектаров в ары."""
        ha_values = [random.randint(20, 99) for _ in range(4)]
        a_values = [ha * 100 for ha in ha_values]
        
        ha_str = "; ".join([f"{ha} га" for ha in ha_values])
        a_str = "; ".join([f"{a} а" for a in a_values])
        
        problem_latex = f"Выразите в арах (сотках): {ha_str}."
        solution_latex = (
            f"\\begin{{align*}}\n"
            + "\\\\\n".join([f"{ha} \\text{{ га}} = {ha} \\times 100 = {a} \\text{{ а}}" for ha, a in zip(ha_values, a_values)])
            + f"\n\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.10"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${a_str}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.11 — Перевод м² в ары
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_m2_to_a(self) -> Task:
        """Генерирует задание на перевод квадратных метров в ары."""
        # Генерируем значения, кратные 100 для целых аров
        a_values = [random.randint(20, 99) for _ in range(3)] + [random.randint(50, 99)]
        m2_values = [a * 100 for a in a_values[:-1]] + [a_values[-1] * 100]
        
        m2_str = "; ".join([f"{m2} м2" for m2 in m2_values])
        a_str = "; ".join([f"{a} а" for a in a_values])
        
        problem_latex = f"Выразите в арах (сотках): {m2_str}."
        solution_latex = (
            f"\\begin{{align*}}\n"
            + "\\\\\n".join([f"{m2} \\text{{ м}}^2 = {m2} : 100 = {a} \\text{{ а}}" for m2, a in zip(m2_values, a_values)])
            + f"\n\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.11"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${a_str}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.12 — Перевод аров и гектаров в м²
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_a_ha_to_m2(self) -> Task:
        """Генерирует задание на перевод аров и гектаров в квадратные метры."""
        a_values = [random.randint(20, 99) for _ in range(2)]
        ha_values = [random.randint(20, 99) for _ in range(2)]
        
        all_values = a_values + ha_values
        all_types = ["а"] * 2 + ["га"] * 2
        m2_values = [a * 100 for a in a_values] + [ha * 10000 for ha in ha_values]
        
        input_str = "; ".join([f"{val} {typ}" for val, typ in zip(all_values, all_types)])
        output_str = "; ".join([f"{m2} м2" for m2 in m2_values])
        
        problem_latex = f"Выразите в квадратных метрах: {input_str}."
        solution_latex = (
            f"\\begin{{align*}}\n"
            + "\\\\\n".join([
                f"{a_values[0]} \\text{{ а}} = {a_values[0]} \\times 100 = {m2_values[0]} \\text{{ м}}^2",
                f"{a_values[1]} \\text{{ а}} = {a_values[1]} \\times 100 = {m2_values[1]} \\text{{ м}}^2",
                f"{ha_values[0]} \\text{{ га}} = {ha_values[0]} \\times 10000 = {m2_values[2]} \\text{{ м}}^2",
                f"{ha_values[1]} \\ text{{ га}} = {ha_values[1]} \\times 10000 = {m2_values[3]} \\text{{ м}}^2"
            ])
            + f"\n\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.12"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${output_str}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.13 — Перевод дм² и м² в см²
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_dm2_m2_to_cm2(self) -> Task:
        """Генерирует задание на перевод квадратных дециметров и метров в квадратные сантиметры."""
        dm2_values = [random.randint(10, 99) for _ in range(2)]
        m2_values = [random.randint(20, 99) for _ in range(2)]
        
        all_values = dm2_values + m2_values
        all_types = ["дм2"] * 2 + ["м2"] * 2
        cm2_values = [dm2 * 100 for dm2 in dm2_values] + [m2 * 10000 for m2 in m2_values]
        
        input_str = "; ".join([f"{val} {typ}" for val, typ in zip(all_values, all_types)])
        output_str = "; ".join([f"{cm2} см2" for cm2 in cm2_values])
        
        problem_latex = f"Выразите в квадратных сантиметрах: {input_str}."
        solution_latex = (
            f"\\begin{{align*}}\n"
            + "\\\\\n".join([
                f"{dm2_values[0]} \\text{{ дм}}^2 = {dm2_values[0]} \\times 100 = {cm2_values[0]} \\text{{ см}}^2",
                f"{dm2_values[1]} \\text{{ дм}}^2 = {dm2_values[1]} \\times 100 = {cm2_values[1]} \\text{{ см}}^2",
                f"{m2_values[0]} \\text{{ м}}^2 = {m2_values[0]} \\times 10000 = {cm2_values[2]} \\text{{ см}}^2",
                f"{m2_values[1]} \\text{{ м}}^2 = {m2_values[1]} \\times 10000 = {cm2_values[3]} \\text{{ см}}^2"
            ])
            + f"\n\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.13"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${output_str}$",
            solution_latex=solution_latex
        )
    
    # ════════════════════════════════════════════════════════════════════════════
    # ТИП 12.14 — Равные площади фигур
    # ════════════════════════════════════════════════════════════════════════════
    
    def _generate_equal_areas(self) -> Task:
        """Генерирует задание на нахождение стороны прямоугольника при равных площадях с квадратом."""
        # Генерируем сторону квадрата
        square_side = random.randint(4, 20)
        square_area = square_side * square_side
        
        # Генерируем сторону прямоугольника, которая делит площадь нацело
        rect_side = random.randint(2, min(10, square_area // 2))
        while square_area % rect_side != 0:
            rect_side = random.randint(2, min(10, square_area // 2))
        
        other_side = square_area // rect_side
        
        problem_latex = f"Квадрат со стороной ${square_side}$ см и прямоугольник с длиной ${rect_side}$ см имеют равные площади. Найдите ширину прямоугольника."
        solution_latex = (
            f"\\begin{{align*}}\n"
            f"\\text{{Площадь квадрата: }} & {square_side}^2 = {square_area} \\text{{ см}}^2 \\\\\n"
            f"\\text{{Ширина прямоугольника: }} & {square_area} : {rect_side} = {other_side} \\text{{ см}}\n"
            f"\\end{{align*}}"
        )
        
        return Task(
            theme=self.theme,
            type=self.task_types["12.14"],
            id="",
            problem_latex=problem_latex,
            answer_latex=f"${other_side}$",
            solution_latex=solution_latex
        )


def generate_tasks(theme_config: Dict[str, Dict[str, int]]) -> List[Dict[str, Any]]:
    """
    Основная функция генерации заданий.
    
    Аргументы:
        theme_config: Словарь вида {
            "Устный счёт": {"1.1": 5, "1.2": 3, ...},
            "Площадь прямоугольника": {"12.1": 2, "12.2": 4, ...}
        }
        
    Возвращает:
        Список заданий в формате словарей для сериализации в JSON.
    """
    all_tasks = []
    
    # Генерация заданий по устному счёту
    if "Устный счёт" in theme_config:
        generator = MentalArithmeticGenerator()
        tasks = generator.generate(theme_config["Устный счёт"])
        all_tasks.extend([task.to_dict() for task in tasks])
    
    # Генерация заданий по площади прямоугольника
    if "Площадь прямоугольника" in theme_config:
        generator = RectangleAreaGenerator()
        tasks = generator.generate(theme_config["Площадь прямоугольника"])
        all_tasks.extend([task.to_dict() for task in tasks])
    
    return all_tasks


def export_to_json(tasks: List[Dict[str, Any]], filename: str = None) -> str:
    """
    Экспортирует задания в JSON-строку.
    
    Аргументы:
        tasks: Список заданий в формате словарей
        filename: Имя файла (опционально, для генерации имени файла)
    
    Возвращает:
        JSON-строка с заданиями.
    """
    # Определяем темы
    themes = list(set(task["theme"] for task in tasks))
    
    metadata = {
        "generation_date": datetime.now().isoformat(),
        "total_tasks": len(tasks),
        "themes": themes
    }
    
    export_data = {
        "metadata": metadata,
        "tasks": tasks
    }
    
    return json.dumps(export_data, ensure_ascii=False, indent=2, default=str)