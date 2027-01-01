# II · Минимаксная цена проверки двоичного факта на графе при ограниченном числе раундов

> [Вклад и статус / Contributions and status](CONTRIBUTORS.md) · Рабочая рукопись для проверки. Модели, доказательства и текст созданы ИИ. / Working draft for review. AI-generated models, proofs and text.

**The minimax cost of round-limited binary verification on graphs**


BOGOM Research · 1.0-rc4.1 · 01.01.2027

[Русский текст](verification.ru.pdf) · [English text](verification.en.pdf) · [Python](verify.py) · [Ожидаемый вывод / Expected output](expected.txt)

## Русский

Пять источников по 10 единиц образуют кольцо. Шестой источник стоит 1 и соединён только с первым. Если на концах каждого ребра хотя бы один ответ верен, сколько нужно заплатить за гарантированно верное решение?

| Разрешено раундов | Фиксированные показания | Не более одной скрытой смены |
|---:|---:|---:|
| 1 | 50 | 50 |
| 2 | 40 | 50 |
| 3 | 31 | 50 |

Истина остаётся одной и той же. В основной задаче показания также постоянны. Для каждого значения истины граф допускает все наборы ошибок, в которых нет соединённой ребром пары, и только их. Цены складываются. Показания одного пакета приходят одновременно. Измеряется максимальная плата за запросы во всех допустимых мирах. Во второй игре между пакетами можно один раз заменить весь вектор показаний с сохранением истины. Повторный запрос оплачивается заново. Цена вычислений и получения достоверного графа в тарифы не входит.

На простом цикле из 25 вершин при единичных ценах и пустой истории картина другая. При одной разрешённой скрытой смене минимумы за один, два и три раунда равны 25, 25 и 17. При трёх раундах без смены цена равна 7. Доказательство для игры со сменой и стратегия приведены в §§20–23 статьи. Утверждение относится к детерминированным безошибочным стратегиям на этом графе.

### Как повторить

Из папки с двумя файлами `verify.py` и `expected.txt` запустите в терминале Python 3.9 или новее. Используется стандартная библиотека. Скрипт работает на CPU, не читает внешние данные и не обращается к сети. Проверка не требует PDF, HTML или других каталогов.

```sh
python3 -IB verify.py
```

Успешная проверка заканчивается строкой `OK`. Для точного сравнения всего вывода с образцом в оболочке Bash выполните

```sh
set -eo pipefail
python3 -IB verify.py | diff -u expected.txt -
```

Пустой вывод при коде завершения 0 означает совпадение. В Windows команду запуска можно заменить на `py -3 -IB verify.py`. Параметр `-I` включает изолированный режим Python, `-B` отключает запись байт-кода. Приведённые счётчики соответствуют генератору случайных чисел CPython. Основная проверка и пример с шестью источниками не используют случайные числа.

### Устройство проверки

- `layers` строит таблицы теоремы 1 по двум копиям каждой вершины. Входные цены — положительные целые в общей единице измерения. Для дробных тарифов масштабируйте их на общий знаменатель и разделите полученный итог на него.
- `root` выбирает оптимальный начальный маршрут для допустимой истории. Недопустимые истории исключаются при перечислении миров. Число `inadmissible` относится к историям без учёта числа раундов. Для прямого применения сначала убедитесь, что хотя бы одно из значений истины допустимо по лемме.
- `policy_builder` выбирает вложенное разбиение маршрута до чтения скрытых данных. `play` получает доступ к каждому новому показанию только после оплаты. Проверяются первый пакет, правильность ответа, число раундов и совпадение максимальной платы с оптимумом.
- `Worlds.static` решает задачу полным перебором миров и пакетов независимо от таблиц D. `Worlds.changing` рассматривает все 63 непустых пакета для шести источников, включая повторные запросы и одну возможную смену. Для трёх раундов без смен существуют ровно два оптимальных первых пакета, {2, 5} и {3, 5}.
- Такое перечисление растёт экспоненциально. Оно служит контролем на малых графах. Оценка O(Rn⁵) в статье относится к прямому табличному алгоритму.

### Данные и единицы счёта

1. Все 75 помеченных простых графов на 1–4 вершинах. Тарифы равны 1 либо 2i + 3 для вершины i, начиная с нуля. Добавлены кольцо из пяти вершин с листом, цикл 6 с ценами (1, 4, 1, 2, 1, 2) и цикл 5 с ценами (7, 2, 4, 8, 1). Для этих 153 задач проверены все допустимые истории и все лимиты от 0 до числа вершин. Совпало 63 012 значений. Из них 10 065 имеют конечную положительную цену и проверены на всех совместимых мирах за 42 834 прогона. Для единичных цен 26 364 значения также сверены со следствием 3.
2. Утверждение 4 проверено сравнением с таблицами D для циклов длины 3, 5, 7, 9 и 11. Пары цен цикла и листа равны (1, 1), (10, 1), (3, 2), (2, 3), (2, 9). При всех лимитах от 1 до числа вершин это 200 сравнений.
3. Дополнительно 32 графа на 6 и 7 вершинах, начальное значение генератора 284491. Для каждого размера по четыре различных графа при каждой вероятности ребра 0,18, 0,40, 0,64 и 0,83. Числитель тарифа взят от 1 до 10, знаменатель от 1 до 3. Единица расчёта равна 1/6. При лимитах 0–3 совпали 144 512 значений. Из 23 разрешимых задач с пустой историей во втором раунде подешевела одна, в третьем ни одна.

Счётчики относятся к разным, частично пересекающимся проверкам. Доказательство для произвольного графа и границы применимости приведены в тексте статьи. В комплекте только синтетические данные, создаваемые во время запуска.

## English

Five sources costing 10 each form a cycle. A sixth source costs 1 and is connected only to vertex 0. If at least one endpoint of every edge reports the truth, how much must a controller pay to guarantee a correct answer?

| Round limit | Fixed reports | At most one hidden update |
|---:|---:|---:|
| 1 | 50 | 50 |
| 2 | 40 | 50 |
| 3 | 31 | 50 |

The truth stays fixed. In the main problem, so do all reports. For each truth value, permitted fault sets are exactly the independent sets of the graph. Fees add up, replies in a batch arrive together and the objective is the worst-case query bill over all allowed worlds. The second game permits one hidden change of the report vector between batches, preserving the truth. Rereading incurs the full fee. The prices exclude computation and the cost of establishing a valid graph.

The unit-price 25-cycle with empty history behaves differently. With at most one hidden change, one, two and three rounds cost 25, 25 and 17 respectively. With three rounds and no change, the cost is 7. Sections 20–23 prove the claim for deterministic error-free play on this graph and construct a strategy.

### Reproduce

Run the following command in a directory containing just `verify.py` and `expected.txt`. The program uses Python 3.9 or later and its standard library. It runs on CPU with no network access, external data, PDF, HTML or sibling directory dependencies.

```sh
python3 -IB verify.py
```

A successful run ends in `OK`. To compare the full output with the reference in Bash, run

```sh
set -eo pipefail
python3 -IB verify.py | diff -u expected.txt -
```

No output and exit status 0 indicate an exact match. On Windows the script can also be run with `py -3 -IB verify.py`. The `-I` flag isolates Python, and `-B` suppresses bytecode writes. The extra sample uses CPython's random number generator. The main panel and six-source game do not use randomness.

### What the checks cover

- `layers` computes the tables in Theorem 1 on two copies of each vertex. Prices are positive integers in a common unit. For rational prices multiply by a common denominator and divide the final value by it.
- `root` selects a minimizing root for a feasible history. World enumeration screens out inadmissible histories. The `inadmissible` count is before applying round limits. When calling the routine directly, check that at least one candidate truth passes the certificate lemma first.
- `policy_builder` fixes nested subdivisions before seeing hidden reports. `play` reads each new report only after charging its fee. The checks cover the first batch, answer, round limit and equality of the worst realized cost to the optimum.
- `Worlds.static` solves the game by enumerating worlds and batches without using the tables D. `Worlds.changing` covers all 63 nonempty batches for the six-source example, including repeat queries and at most one update. With three rounds and fixed reports, the only optimal first batches are {2, 5} and {3, 5}.
- Explicit enumeration is exponential and provides a check on small graphs. The O(Rn⁵) bound in the paper applies to the direct table algorithm.

### Data and counting conventions

1. All 75 labeled simple graphs on one to four vertices under unit prices and under prices 2i + 3 for vertices i starting at zero. Three additional examples are the five-cycle with a leaf, a six-cycle with prices (1, 4, 1, 2, 1, 2) and a five-cycle with prices (7, 2, 4, 8, 1). All feasible histories and horizons from 0 to the graph order give 63,012 matching values across 153 instances. The 10,065 finite positive cases give 42,834 runs over compatible worlds. Corollary 3 also matched 26,364 unit-price values.
2. Proposition 4 is checked against the tables for cycle lengths 3, 5, 7, 9 and 11. Cycle and leaf price pairs are (1, 1), (10, 1), (3, 2), (2, 3), (2, 9). Horizons from 1 to the graph order give 200 comparisons.
3. The extra sample contains 32 graphs on six and seven vertices, using seed 284491. For each size we draw four distinct graphs at each edge probability 0.18, 0.40, 0.64 and 0.83. Prices have numerators 1 through 10 and denominators 1 through 3. The unit of computation is 1/6. All 144,512 values agreed for horizons 0–3. Of 23 instances solvable with an empty history, one became cheaper in the second round and none in the third.

Counts describe different, partly overlapping checks. The paper gives the proof for arbitrary graphs and its assumptions. All data are synthetic and generated at runtime.


[Вклад и статус работы / Contributions and status](CONTRIBUTORS.md)

Постановка задач / Research questions — Кузнецов Андрей Викторович · [ORCID 0009-0006-2369-7949](https://orcid.org/0009-0006-2369-7949)

## II · Сверка алгоритмов / Algorithm checks

```sh
python3 -IB independent.py
python3 -IB incremental.py
```

- [independent.txt](independent.txt) · Для 1 024 помеченных графов порядка пять, двух векторов цен и горизонтов от нуля до пяти получено 2 786 304 совпадения. На одну систему цен приходится 1 393 152 сравнения. Несовместимые истории отсеяны до этого подсчёта.
- [incremental.txt](incremental.txt) · На 154 экземплярах тестируется ускоренный расчёт. Из 60 465 троек «экземпляр, история, лимит» метка mismatch исключает 1 668 противоречивых случаев. Без повторов по лимитам это 296 различных пар «экземпляр, история». Столбцы floyd и all учитывают операции разных алгоритмов. Эти числа не измеряют секунды.
- [independent.txt](independent.txt) · Across 1,024 labeled graphs of order five, two price vectors and horizons zero through five, 2,786,304 values agree. Each price vector yields 1,393,152 comparisons. Inconsistent histories are excluded from this count.
- [incremental.txt](incremental.txt) · Across 154 instances, the incremental calculation checks 60,465 instance–history–horizon triples. The mismatch label rejects 1,668 inconsistent triples, corresponding to 296 distinct instance–history pairs. The floyd and all columns count algorithmic operations. They do not measure elapsed time.

### Проверки версии 1.0-rc4.1 / Checks for 1.0-rc4.1

Для полного повтора используйте CPython 3.10+ без оптимизации. Запускайте команды в Bash из папки комплекта. Достаточно шести файлов Python и шести текстовых эталонов. Для проверки одного скрипта можно выполнить его отдельно без сравнения вывода.

For all checks use CPython 3.10+ without optimization. Run the Bash commands from the kit directory. Only the six Python files and six text references are needed. Each script can also be run separately without comparing its output.

```sh
set -eo pipefail
python3 -IB verify.py | diff -u expected.txt -
for name in independent incremental regression cycle25 vectors25
do
  python3 -IB "$name.py" | diff -u "$name.txt" -
done
```

- [regression.py](regression.py) · [regression.txt](regression.txt) · Проверка нулевого слоя, релаксации, статической игры и игры со сменой на треугольнике с тарифами (2¹⁰²⁴, 1, 1). Один пакет стоит 2¹⁰²⁴ + 2. Повтор с взаимно простыми знаменателями 2ᵖ−1 при p = 521, 607, 1279 и с неразрешимым путём. Сверка трёх режимов ускоренного решателя, генератора тарифов и обязательности листа. Требуются `verify.py` и `incremental.py`.
- [cycle25.py](cycle25.py) · [cycle25.txt](cycle25.txt) · Самостоятельная арифметическая проверка невозможности бюджета 16 и полный перебор ответов против предложенной стратегии. Среди 9 244 допустимых конечных историй наибольшая плата 17 встречается в 2 688. Это счёт наблюдений без вероятностных весов.
- [vectors25.py](vectors25.py) · [vectors25.txt](vectors25.txt) · Берёт пакеты из `cycle25.py` и независимо проверяет множество допустимых истин на каждом префиксе по 167 761 полному вектору для каждой истины. Проверка не перебирает все стратегии. Нижняя граница доказана в тексте.
- [regression.py](regression.py) · [regression.txt](regression.txt) · Layer zero, relaxation, fixed and changing games on a triangle with fees (2¹⁰²⁴, 1, 1). One batch costs 2¹⁰²⁴ + 2. Further checks cover coprime denominators 2ᵖ−1 for p = 521, 607, 1279, an unsolvable path, three table modes, one-pass prices and mandatory leaf inclusion. Requires `verify.py` and `incremental.py`.
- [cycle25.py](cycle25.py) · [cycle25.txt](cycle25.txt) · Standalone check of the budget-16 contradiction and all possible replies against the proposed strategy. Of 9,244 feasible terminal transcripts, 2,688 reach the worst bill of 17. Counts carry no probability weights.
- [vectors25.py](vectors25.py) · [vectors25.txt](vectors25.txt) · Uses the batches from `cycle25.py` and independently checks the feasible truths at every prefix with 167,761 full vectors per truth. This is a strategy check. The lower bound is proved in the paper.

[Статья](read.ru.html) · [Manuscript](read.en.html) · [BibTeX](references.bib)
### Запрос первого пакета / First query batch

```python
from incremental import Solver
edges = [(0,1), (1,2), (2,3), (3,4), (0,4), (0,5)]
solver = Solver([10, 10, 10, 10, 10, 1], edges, 3)
cost, batch = solver.next([-1]*6, 3)
assert cost == 31 and batch == (2, 5)
```

Запустите пример из папки комплекта. Цены подаются как положительные целые или объекты `fractions.Fraction`, допускается одноразовый генератор. Рёбра задаются парами индексов в возрастающем порядке. Решатель работает с постоянными показаниями. Непрочитанные вершины помечаются −1. Первый пакет стоит 11. Значение 31 включает последующие раунды в худшем случае.

Run this example from the kit directory. Supply positive integers or `fractions.Fraction` prices, including one-pass iterables. Each edge must list its smaller endpoint first. This solver assumes fixed reports. Use −1 for unread vertices. The first batch costs 11. The value 31 includes subsequent rounds in the worst case.
