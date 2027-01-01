# IV · Точный прогноз, неверный знак

> [Вклад / Contributions](CONTRIBUTORS.md) · [Условия / Licences](../../NOTICE.md) · Открытая рабочая рукопись. Исследование и текст подготовили системы ИИ. / Public working paper. Research and writing by AI systems.

**Right prediction, wrong sign**


[English](#right-prediction-wrong-sign) · [Результат / Expected output](expected.txt)

## Повтор записанной серии

Из каталога комплекта выполните

```sh
python3 -IB verify.py
```

Достаточно стандартного CPython 3.10 или новее с включёнными проверками assert. Локальный расчёт использует три таблицы синтетических данных. Команда не пишет файлы и не обращается в сеть.

В 32 моделируемых мирах контроллер выдал 16 265 ответов о знаках, из них 15 522 ошибочны. В 119 случаях он воздержался. На 65 536 компонентах прогноза изменения показаний максимальная абсолютная ошибка составила 6,55032 × 10⁻¹⁵. Переворот всех выданных знаков оставляет 743 ошибки.

Вторая часть проверки использует дополнительно известные после опыта допущения. Отрицательная ориентация, направленное кольцо, общий коэффициент смешивания и постоянные веса по координатам действуют для всех 80 объектов мира. Модуль исходной координаты лежит от 0,06 до 0,78 у первых 16 объектов и до 1 у остальных. Сначала по восьми командам и исходным показаниям программа оценивает матрицу наблюдения, кольцо и промежуточный сигнал z. Затем она округляет z до 10⁻⁹ и принимает условный радиус 10⁻⁸. Предел погрешности самого прибора здесь не выводится.

Ограничения после округления обрабатываются в целых числах и дробях. При совместном использовании ограничений всех 80 объектов пять этапов дают 15 186, 15 623, 16 003, 16 221 и 16 383 определённых знака. Их сверяют с ответами симулятора только после расчёта. Ошибок среди них нет. Два допустимых решения для одних и тех же промежуточных показаний дают разные знаки для мира 5, проверочного объекта 33, координаты 6. Это примеры в непрерывном классе, без требования воспроизвести оба одной процедурой генерации.

## Полная перегенерация

```sh
python3 -IB replay.py
```

Для этой команды требуется NumPy. Проверенная конфигурация — CPython 3.12.16 и NumPy 2.5.5 на CPU arm64. Скрипт создаёт объекты и измерения, повторяет подбор обратной модели из семи кандидатов, делает контрольные пробы, прогнозирует отклики четырёх новых команд и сверяет результаты с таблицами. В каждом из 32 миров выбрана линейная модель. Все выданные знаки и отказы должны совпасть в точности. Числа сравниваются с абсолютным допуском 10⁻¹¹, поскольку реализации линейной алгебры могут различаться в последних разрядах. Точный максимум ошибки исходного опыта сверяется по сохранённой таблице в verify.py.

## Таблицы

Нумерация с нуля. Ключ генератора мира равен 510000 плюс номер мира. Все величины безразмерны.

- [readings.csv](readings.csv) содержит 80 базовых показаний по восемь координат на мир. У первых восьми объектов сохранены также векторы команд d и показаний после них yd.
- [signs.csv](signs.csv) хранит скрытое значение x, исходную оценку контроллера и выданный им знак. Ноль означает отказ. Номер проверочного объекта равен общему номеру минус 16.
- [responses.csv](responses.csv) содержит спрогнозированные и наблюдавшиеся изменения показаний. По четыре команды на каждый из 64 проверочных объектов, по восемь координат на команду.

## Дополнительные проверки · 1.0.0 · 01.01.2027

```sh
python3 -IB controls.py
```

[Код](controls.py) · [Эталонный вывод](controls.txt). Оставьте рядом `verify.py`, `replay.py` и таблицы. Нужен NumPy. Проверено на CPython 3.12.16 с NumPy 2.3.5. Скрипт проверяет счётчики точно, максимум ошибки прогноза должен быть ниже 10⁻¹¹. Последние разряды зависят от реализации линейной алгебры.

- После обучения линейной f подстановка нуля вместо состояния сохраняет прогноз разности, поскольку f(s + d) − f(s) = f(d). Максимум ошибки 6,44 × 10⁻¹⁵. Отдельно проверены прямой расчёт по восьми записанным командам и две новые команды с фоном при известной структуре A. Минимальность двух команд не доказана.
- Из 16 384 знаков верно выдано 16 299 при доступе к 16 калибровочным объектам и только одному проверяемому, 16 364 при накоплении наблюдений в порядке строк без пересмотра ответов и 16 383 при совместной обработке всех 80 объектов каждого мира. В каждом режиме проверяются показания только доступных объектов. Все отсечения после округления выполняются точно. Предел 10⁻⁸ — условие, проверенное для генератора, без вывода из произвольных сырых данных.
- Для мира 5 проверены ещё два допустимых значения спорной координаты. Положительный запас и непрерывность дают интервалы. В отдельной допустимой паре миров различаются 256 из 512 знаков при одинаковых откликах. Пример мира 0 с заменой веса одной координаты одного объекта нарушает общность калибровки и меняет знак без изменения показаний. Эти примеры построены после разбора механизма.

## Right prediction, wrong sign

Run `python3 -IB verify.py` from this directory using standard CPython 3.10 or later with assertions enabled. All programs run offline without writing files.

The recorded controller made 15,522 sign errors in 16,265 answers and abstained 119 times. The maximum absolute response error across 65,536 components was 6.55032 × 10⁻¹⁵. Reversing all issued signs leaves 743 errors.

The second check uses assumptions supplied after the trial. A negative orientation, a directed ring, one mixing parameter and fixed coordinate weights apply to all 80 objects within a world. Absolute state values range from 0.06 to 0.78 on the first 16 objects and up to 1 on the rest. The program estimates the observation matrix, ring and intermediate signal z from baselines and eight recorded commands. It rounds z to 10⁻⁹ and assumes a radius of 10⁻⁸ around the result. The radius is a sensitivity assumption.

The subsequent polygon calculations use integers and exact fractions. Using all 80 objects jointly, the five stages identify 15,186, 15,623, 16,003, 16,221 and 16,383 signs. All match the simulator when scored after inference. Two feasible explanations of the same intermediate readings differ on the sign at world 5, test object 33, coordinate 6. The witnesses belong to a continuous class. The finite generator need not produce both.

To regenerate the data, run `python3 -IB replay.py` with NumPy installed. Tested on CPython 3.12.16 and NumPy 2.5.5 on an arm64 CPU. The script generates all 32 worlds, selects an inverse model from seven candidates, probes the test objects and forecasts four new command responses. The linear model won in every world. All signs and abstentions must agree exactly. Numerical arrays must match within 10⁻¹¹ in absolute value to allow for differences in linear algebra libraries. The archived maximum error is checked separately by verify.py.

Indices start at zero. World seeds are 510000 plus the world index. Units are dimensionless. The readings table contains eight baseline components per object and the first eight commands and their readings. The signs table contains hidden values, estimates and issued signs. Zero denotes abstention. Add 16 to a test index to obtain its object index. The responses table stores predicted and observed changes for four probes per test object across eight coordinates. This is a replay of a fixed synthetic series.


### Additional checks · 1.0.0 · 2027-01-01

Run `python3 -IB controls.py` with NumPy, the adjacent `verify.py`, `replay.py` and data tables. [Code](controls.py) · [Reference output](controls.txt). Tested with CPython 3.12.16 and NumPy 2.3.5. Counts must agree exactly and maximum response error must be below 10⁻¹¹. Last digits depend on the linear algebra implementation.

- Replacing all states with zero after fitting the linear map preserves the forecast difference because f(s + d) − f(s) = f(d). Maximum error was 6.44 × 10⁻¹⁵. The script also checks direct estimation from eight logged commands and two new commands plus a baseline when the form of A is known. Two commands are sufficient here. Minimality remains open.
- Out of 16,384 signs, the rule correctly issued 16,299 with 16 calibration objects plus only the current test object, 16,364 while retaining earlier rows without revising past decisions and 16,383 using all 80 objects jointly in each world. Each inference uses only the allowed objects. Cuts are exact after rounding. The assumed radius 10⁻⁸ is checked on this generator. No bound from arbitrary raw data is implied.
- Two further feasible values in world 5 have positive slack, giving intervals by continuity. In a separate pair of admissible worlds, 256 of 512 signs differ despite identical readings. In world 0 changing one coordinate weight on one object breaks the shared calibration assumption and reverses the sign at fixed readings. These examples were constructed after inspecting the mechanism.

[Вклад и статус работы / Contributions and status](CONTRIBUTORS.md)

Постановка задач / Research questions — Кузнецов Андрей Викторович · [ORCID 0009-0006-2369-7949](https://orcid.org/0009-0006-2369-7949)

## IV · Два объяснения / Two witnesses

```sh
python3 -IB independent.py
```

[Результат](independent.txt) · Программа проверяет два допустимых решения в точной рациональной арифметике. Знак меняется только в позиции (49, 6), где 49 = 16 + 33. Разница в последних цифрах максимальной ошибки отклика связана с десятичной записью в таблице.

[Output](independent.txt) · Exact rational arithmetic checks two feasible witnesses. Only entry (49, 6) changes sign, where 49 = 16 + 33. The final digits of the maximum response error depend on the decimal representation in the table.

[Статья](read.ru.html) · [Manuscript](read.en.html) · [BibTeX](references.bib)
