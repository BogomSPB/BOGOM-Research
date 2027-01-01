# III · Точные границы числа листьев для проверки числа состояний детерминированных древесных автоматов

> [Вклад / Contributions](CONTRIBUTORS.md) · [Условия / Licences](../../NOTICE.md) · Открытая рабочая рукопись. Исследование и текст подготовили системы ИИ. / Public working paper. Research and writing by AI systems.

**Sharp leaf bounds for certifying the state complexity of deterministic tree automata**


[English](#how-many-leaves-does-a-test-need) · [Программа](verify.py) · [Ожидаемый вывод](expected.txt)

Два детерминированных древесных автомата с пятью и четырьмя состояниями могут совпасть на всех входах до 43 листьев. В нашей паре первое различие появляется на дереве с 44 листьями. В нём восемь различных поддеревьев.

## Повторить расчёт

Распакуйте комплект и выполните из папки с программой

```sh
python3 -IB verify.py
```

Достаточно стандартной библиотеки Python 3.10 или новее. Используйте обычный режим с включёнными проверками, без ключей оптимизации. Запуск не требует сети, внешних данных или записи файлов. Программа генерирует синтетические автоматы по формулам, использует целые числа и завершается строкой OK. Для побайтовой сверки вывода в macOS или Linux можно выполнить

```sh
python3 -IB verify.py | cmp - expected.txt
```

При совпадении вывода и успешном завершении команды сообщений нет.

## Что именно проверяется

1. Для каждого числа состояний n от 2 до 16 и арности d от 2 до 6 программа строит достижимые пары состояний цели и конкурента. Для каждого h от 2 до n сравниваются выходы. Всего проверяются 600 троек. Оба автомата начинают с константы 0. К минимуму состояний d детей операция g прибавляет единицу до верхней границы, равной n−1 у цели и n−2 у конкурента. Операция f вычитает единицу до нуля. Выход ограничивает состояние сверху числом h−1.
2. Функция `optimum` независимо от формулы ищет минимум листьев и минимум числа вершин на самом длинном пути. Она хранит цену дерева по двум состояниям в корне. Для группы из k детей, где 1 < k < d, возможную родительскую операцию определяют только два покоординатных минимума. Очередь извлекает сначала самое дешёвое доступное дерево или группу. Стоимость композиции не меньше стоимости каждого аргумента, поэтому более позднее извлечение уже не может снизить зафиксированную цену. Одинаковые поддеревья разрешено брать многократно. Дополнительная проверка `direct` перебирает упорядоченные наборы детей для 84 из этих же троек с n ≤ 8 и d ≤ 4.
3. Функция `certificate` строит таблицы из 42 500 ячеек в сумме. Каждому различному поддереву присваивается номер. Листья считаются с повторами, номера поддеревьев — без повторов внутри каждого теста. Проверяется, что наибольшая цена по листьям равна (d+1)d^(n−1) − d^h. На том же дереве число вершин самого длинного пути и число различных поддеревьев равны 2n−h.
4. Функция `reduced_table` отдельно проверяет выбор 12 ячеек из 20. Без совместного использования частей между тестами расход сокращается с 344 листьев до 198, максимум остаётся равным 44. В пределах этой таблицы для попарного разделения строк по общему видимому столбцу требуется как минимум 12 ячеек. Выбор из 12 ячеек достигает этой границы.

Основная программа verify.py проверяет экстремальное семейство и малый пример. Универсальная верхняя оценка для любых подходящих автоматов доказывается в статье. Минимальность числа 12 относится к указанному способу разделения строк.

## How many leaves does a test need?

Two deterministic tree automata with five and four states can agree on every input through 43 leaves. In the example pair, a tree with 44 leaves and eight distinct subtrees is the first possible disagreement.

Extract the kit and run the first command above in the script directory using Python 3.10 or later, standard library only. Keep assertions enabled. The script generates synthetic inputs, uses integer arithmetic and needs no network, external data or file writes. Its last line should be OK. The second command compares the output against [expected.txt](expected.txt) on macOS and Linux. A successful comparison produces no output.

### What the checks cover

1. For n from 2 to 16 and arity d from 2 to 6 the script constructs reachable pairs of states, then compares outputs for h from 2 to n. These give 600 parameter triples. Both machines have constant 0. Operation g increments the minimum of d child states up to n−1 in the target and n−2 in the competitor. Operation f decrements the minimum down to zero. The output caps the state at h−1.
2. The `optimum` function computes the minimum leaf count and minimum longest path independently of the formula. Its keys describe a tree by its two root states, or a partial group of k children for 1 < k < d by the two coordinatewise minima. The queue always removes the cheapest available tree or group. Compositions cost at least as much as both arguments, so a later removal cannot lower an already finalized value. Repeated children are allowed. The `direct` cross-check enumerates ordered child tuples for the subset of 84 triples with n ≤ 8 and d ≤ 4.
3. The `certificate` function builds a total of 42,500 table cells, assigning an identifier to each distinct subtree. Leaves count with multiplicity. Distinct subtree identifiers count once per test. The maximum leaf cost must equal (d+1)d^(n−1) − d^h. In that same witness, the number of vertices on the longest path and the number of distinct subtrees both equal 2n−h.
4. The `reduced_table` function checks a selection of 12 cells out of 20. Total cost without sharing across tests falls from 344 leaves to 198, keeping a maximum of 44. For this table at least 12 cells are needed to distinguish every row pair in a commonly observed column. The chosen 12 attain the bound.

The main verify.py computation covers the extremal family and the small example. The general upper bound for arbitrary eligible automata is proved in the paper. The minimality of 12 applies only to the stated row-separation criterion.


[Вклад и статус работы / Contributions and status](CONTRIBUTORS.md)

Постановка задач / Research questions — Кузнецов Андрей Викторович · [ORCID 0009-0006-2369-7949](https://orcid.org/0009-0006-2369-7949)

## III · Проверка и построение / Verification and construction

```sh
python3 -IB independent.py
python3 -IB construct.py
```

[Независимый расчёт](independent.txt) проверяет 457 300 пар для 26 900 малых минимальных автоматов-целей и 198 предельных пар. Эти 198 входят в 600 троек параметров, уже проверенных основной программой. [Конструктор](construct.txt) строит тесты по таблицам цели. Из 198 примеров 33 относятся к двум выходным меткам. Для них проверяется также размер сбалансированной выборки.

[Independent saturation](independent.txt) checks 457,300 pairs for 26,900 small minimal targets and a further 198 extremal pairs. Those 198 belong to the 600 parameter triples used in the main program. The [constructor](construct.txt) derives tests from target tables. For the 33 examples with two output labels among those 198, it also checks the balanced selection size.

### Пример / Example

Запустите из папки комплекта. Метки задаются в порядке состояний от нуля. Для каждого символа укажите арность и таблицу всех упорядоченных наборов аргументов. Константе соответствует пустой кортеж. В примере есть две константы и двоичная операция.

Run from the kit directory. Provide labels in state order starting at zero. Each symbol has an arity and a complete table indexed by ordered child tuples. Constants use the empty tuple. This example has two constants and a binary operation.

```python
from construct import build
labels = ["off", "on"]
ops = [(0, {(): 0}), (0, {(): 1}),
       (2, {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0})]
tests = build(labels, ops)
print(tests)
```

## Дополнительные проверки / Additional checks · 1.0.0 · 01.01.2027

```sh
python3 -IB bounds.py
python3 -IB table.py
python3 -IB regression.py
```

| Программа / Program | Вывод / Output | Предмет / Scope |
|---|---|---|
| [bounds.py](bounds.py) | [bounds.txt](bounds.txt) | §§16–24 · нижние примеры и перенос на слова / lower examples and word automata |
| [table.py](table.py) | [table.txt](table.txt) | §§25–26 · два оптимума на 20 деревьях / two optima on 20 trees |
| [regression.py](regression.py) | [regression.txt](regression.txt) | §27 · глубокие цепочки и нарушения / deep chains and invalid certificates |

### Условия и результаты

Метки должны быть хешируемыми, с равенством, задающим отношение эквивалентности и согласованным с хешем. Для повторения подходят целые номера. NaN отклоняется. Числа состояний и символов индексируются с нуля. Оценка сложности в §11 относится к алгоритму построения на массивах. Время проверки и стоимость произвольных пользовательских функций хеширования в неё не входят.

- `build` возвращает `cells` с обязательным первым столбцом, `balanced` со свободным первым разбиением и `pruned` для усиленной оценки. Первые две выборки разделяют каждую пару в общем столбце. В третьей при единственной неодиночной группе удалена одна ячейка до склейки одинаковых деревьев, как в §17. При k = n−h > 0 в ней не более n+k(k+3)/2−1 ячеек. Для k = 1 точный максимум минимального числа деревьев равен n+1.
- `validate(labels, ops, tests)` возвращает наибольшее число листьев полной таблицы. Восстанавливает представителей в порядке числа вершин, проверяет оптимальность цен неравенствами по всем переходам, измеряет боковые веса заново, сверяет предшествующие контексты и проверяет отсутствие более дешёвого разделения. Проверяет ответы и общие столбцы, точный максимум листьев и достаточную границу числа поддеревьев по длине контекста. Это проверка конкретной конструкции при включённых утверждениях Python. Устойчивость к произвольному исполняемому коду в пользовательских объектах не предусмотрена.
- `regression.py` проверяет 18 повреждений свидетельства, NaN и две цепи из 1001 состояния без настройки глубины рекурсии. При двух метках в цепи 1000 столбцов, после сокращения остаётся 501 499 ячеек.
- `bounds.py` проверяет 42 набора по чётности при k = 1 и 8 432 конкурента для 136 целей в конструкции с индикаторами. Ещё 16 целей и 952 конкурента проверены с буквами сброса. Для обычной размерности согласованности автоматов на словах с не более чем q состояниями, q ≥ 2, верх (q²+3q−2)/2 относится к любому конечному алфавиту, нижний пример (q²+3q−6)/2 для q ≥ 3 использует 2q букв. При q = 2 супремум равен 4. Область примеров — все конечные слова. Доказательство для произвольных параметров приведено в статье.
- `table.py` читает [rivals.json](rivals.json) из своей папки. У каждого из 24 четырёхсостоянных конкурентов константа даёт 0. Поля `out`, `gdiag`, `f` задают выходы, диагональ g (вне её берём 0) и матрицу f, где строка соответствует левому аргументу. Среди 1 048 576 подмножеств 100 040 отсекают эти 24 автомата, 30 минимальны по включению. Достаточность двух оптимумов против всех меньших автоматов следует из детерминизма. При 5 тестах требуется 171 лист. Наименьшая сумма, 143 листа, достигается при 6 тестах. Минимальный максимум равен 44. Выбор ограничен 20 деревьями таблицы в указанном порядке аргументов. Обязательное разделение каждой пары в общем видимом столбце даёт отдельный минимум 12.

### Conditions and results

Use hashable labels with equivalence-relation equality consistent with hashing, such as integer codes. NaN is rejected. State and symbol indices start at zero. The complexity estimate in §11 covers array-based construction. Validation and arbitrary user-defined hashing costs are separate.

- `build` returns `cells` with a mandatory first column, `balanced` with a free first split and `pruned` for the sharper bound. The first two distinguish every pair in a common column. With just one nonsingleton group the third omits a singleton cell before equal trees are coalesced, as in §17. For k = n−h > 0 it uses at most n+k(k+3)/2−1 cells. At k = 1 the worst-case minimum is exactly n+1 trees.
- `validate(labels, ops, tests)` returns the largest full-table leaf count. It reconstructs representatives by vertex count, checks optimality inequalities on all transitions, recomputes side maxima, verifies earlier contexts and checks for cheaper splits. It checks outputs, common columns, the exact leaf maximum and a sufficient subtree bound from context length. It validates specific certificates with Python assertions enabled. It assumes ordinary data objects without adversarial executable methods.
- `regression.py` tests 18 certificate corruptions, NaN and two chains of 1,001 states without changing the recursion limit. The two-label chain has 1,000 columns and 501,499 pruned cells.
- `bounds.py` checks 42 parity-reduced sets at k = 1 and 8,432 rivals for 136 indicator targets. A separate reset-letter traversal checks 16 targets and 952 rivals. For ordinary consistency dimension of word automata with at most q states, q ≥ 2, the upper bound (q²+3q−2)/2 applies to every finite alphabet. The lower example (q²+3q−6)/2 for q ≥ 3 uses 2q letters. At q = 2 the supremum is 4. The domain is all finite words. The paper gives the proof for arbitrary parameters.
- `table.py` reads [rivals.json](rivals.json) beside the script. Each of the 24 four-state rivals has constant 0. Fields `out`, `gdiag`, `f` specify outputs, the diagonal of g (take 0 elsewhere) and the matrix of f with left argument as row. Of 1,048,576 subsets, 100,040 exclude these 24 machines and 30 are inclusion-minimal. Sufficiency of both optima against every smaller machine follows from determinism. The minimum of 5 tests costs 171 leaves. The minimum total of 143 leaves takes 6 tests. The smallest possible maximum is 44. The choice is restricted to the 20 trees in the stated argument order. Requiring a common observed separating column per pair gives the separate minimum of 12 cells.

[Статья](read.ru.html) · [Manuscript](read.en.html) · [BibTeX](references.bib)

## 120 592 матрицы ответов / 120,592 answer matrices

`python3 -IB complete.py` · [Вывод / Output](complete.txt)

Независимый перебор в §26 проверяет, какие наборы тестов может пройти хотя бы один автомат с четырьмя состояниями. Программа сначала строит множество всех возможных ответов. Файл rivals.json используется только во второй части расчёта. Два массива допустимости длины 2²⁰ обязаны совпасть целиком. Порядок битов здесь построчный, в table.py он может отличаться. Наборы сравниваются в едином порядке внутри complete.py.

The independent enumeration in §26 determines which sets of tests admit a four-state machine. It first generates the entire space of possible answers, using rivals.json only in the second calculation. The two feasibility arrays of length 2²⁰ must agree entry by entry. Bit order here is row-major and need not match table.py. Both calculations inside complete.py use the same order.

## Сдвиги / Shifts

python3 -IB sharpen.py · [Вывод / Output](sharpen.txt)

Программа bounds.py проверяет базовые семейства, включая более слабую оценку до добавления сдвигов. Программа sharpen.py включает 120 дополнительных конкурентов и замыкает совместное произведение на всех глубинах для каждого проверенного набора параметров. В §§21–22 доказана точность B−3 для конкретной двоичной цели при k ≥ 2. Общий верх равен B−1.

The program bounds.py checks the base families including the weaker bound before adding shifts. The program sharpen.py adds 120 rivals and closes the joint product at every depth for each tested parameter set. Sections 21–22 prove the exact cost B−3 of this particular two-label target for k ≥ 2. The general upper bound is B−1.
