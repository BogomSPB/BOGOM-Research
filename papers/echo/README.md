# I · Два измерения для скрытого эха

> [Вклад / Contributions](CONTRIBUTORS.md) · [Условия / Licences](../../NOTICE.md) · Открытая рабочая рукопись. Исследование и текст подготовили системы ИИ. / Public working paper. Research and writing by AI systems.

**Two readings for a hidden echo**


[English](#two-readings-for-a-hidden-echo) · [Пример](example.json) · [Таблица измерений](scores.csv) · [Настройки приёмников](receivers.jsonl)

Два объекта дают одинаковое показание на прямой импульс. Можно ли с тем же датчиком различить их по эху? В этой виртуальной установке программа сама выбирает второй сигнал по ошибкам прогноза. Целевое давление становится доступно для калибровки только после выбора.

## Проверить за один запуск

Из каталога с этим файлом выполните

```sh
python3 -IB verify.py
```

Нужен Python 3.10 или новее со стандартной библиотекой. Проверка не записывает файлы и не обращается к сети. Пример результата

```text
main | one-shot candidates 0 | pairs verified 24/24 | extra pulses 192 -> 111
followup | one-shot candidates 0 | pairs verified 64/64 | extra pulses 512 -> 307
```

Строки выше сокращены. Скрипт также выводит пределы чувствительности, пример и сводку результатов. Для каждого из 88 приёмников он исключает точное восстановление одним запуском во всей непрерывной области, проверяет монотонность второй пробы при известном прямом показании и отдельно повторяет проверку для сокращённой и одноимпульсной схем. Сравнения коэффициентов точны над дробями, заданными сохранёнными числами двойной точности. Числа в печатном примере округлены.

В [примере](example.json) обе пары показаний рассчитаны без шума для двух объектов с общим прямым давлением A. Первое показание равно 1,374935 у обоих. Второе равно −0,716924 у одного и −1,599231 у другого. В массиве `programs` первая матрица задаёт прямой импульс, вторая — найденную программу. Индексы такта и линии начинаются с нуля. Отсчёт на такте 5 включает первое отражение импульсов с координатами (0, 4), (1, 3), (2, 1). Для проверки вручную используйте

```text
P = 0.50 + 0.35 q
z = rho (P/A − 1)
y = offset + 2.4 A (c0 + c1 z + c2 z²)
```

Для прямой пробы c0 равен первому усилению, c1 и c2 равны нулю. Для составной пробы возьмите три числа из `coefficients`.

## Повторить выбор сигналов и оценки

```sh
python3 -IB replay.py
```

Для этой команды нужен NumPy. Проверенная конфигурация — Python 3.12.16, NumPy 2.5.5, arm64, CPU. Проверка `verify.py` также пройдена на Python 3.15.0. Обе команды выполняются локально. Самостоятельная реализация заново создаёт объекты и шум по числовым ключам из комплекта. Она восстанавливает все программы, пересчитывает ошибки и допуски 168 строк, сверяет отбор импульсов и повторяет парный бутстреп. Совпадение команд и решений о допуске требуется точное, отклонение каждой метрики должно быть меньше 10⁻⁸. Порядок вычислений в разных версиях линейной алгебры может повлиять на выбор при близких оценках. В проверенной конфигурации максимальная разность метрик составляла около 1,02·10⁻¹³.

| Этап | Что проверяется |
|---|---|
| Основной опыт | 12 наборов, по два приёмника. Пять методов с эхом, синтез при отсутствии отражения и при независимой внешней цели. Всего 24 × 7 строк. |
| Повторная проверка | Ещё 32 набора по два приёмника. Выбор программы, отсев импульсов и отдельный контроль с одним добавочным импульсом. Здесь проверяется достаточность, таблица ошибок относится к основной серии. |
| После раскрытия модели | Аналитические условия для одного и двух измерений проверяются на всех 88 настройках. Область давлений непрерывна, набор настроек конечен. |

На поиск в основной серии с отражением синтез тратит 66 пусков на каждый из 64 объектов. После поиска для нового объекта нужны два пуска. Медиана нормированной ошибки прогноза новых действий составила 0,07501 для синтеза и 0,07627 для библиотеки. Внешняя ошибка после калибровки составила соответственно 0,008351 и 0,008067. Преимущество синтеза по средней нормированной ошибке не достигло порога 10 %. При независимой внешней цели те же предсказания отклика остались точными, однако проверка отклонила все 24 схемы.

## Технические детали

- **Данные.** В каждом наборе есть 64 объекта для поиска и последующей калибровки, 32 для проверки допуска и 128 для окончательной оценки. Члены пары объектов всегда в одной части. Приёмники с одинаковым ключом используют одни объекты. В бутстрепе две конфигурации из одного набора остаются вместе.
- **Модели.** Входы центрируются и делятся на стандартное отклонение столбца с нижним пределом 0,022. Обозначим среднее произведений соответствующих координат через s и средний квадрат расстояния по координатам через d. Ядра и штрафы перечислены в таблице ниже. Внешняя калибровка выбирает минимум суммы MAE, 0,12 RMSE и 0,003 на компоненту при фиксированных признаках, обрезая прогнозы до [0, 1].
- **Программы.** Строка из 30 знаков кодирует шесть тактов по пять линий. `+`, `-` и `0` задают полярности и отсутствие импульса. В `scores.csv` пуски разделены знаком `/`. В `receivers.jsonl` поля `raw`, `reduced` и `single` задают только вторую пробу. Поле `body` выбирает приёмник из пары.
- **Оценка.** `nrmse` — отношение норм ошибок на 32 новых кодах переключателей, `mae` — внешняя средняя абсолютная ошибка на шкале от 0 до 1, `gate` — результат допуска (1 или 0). Показатели `reads` и `pulses` относятся к новому объекту. `legacy` использует прямую пробу, `singles` добавляет одиночные импульсы по ошибке прогноза, `random` добавляет случайные программы, `library` выбирает среди 2 048 вариантов, `synthesis` собирает сигнал по направлениям совместной ошибки.
- **Стадии.** Алгоритм получает только показания и возможность выполнить следующий опыт. После фиксации программы строится прогноз действий. Внешние метки подаются второй регрессии отдельно. У контроля `unrelated` изменены лишь метки. При повторе известны модель и ключи. Для нового независимого экзамена нужны другие данные.
- **Границы.** Требуются сброс, доступ к тому же объекту и аддитивность откликов. При взаимодействии импульсов одиночных проб может не хватить. В первой попытке дополнительной серии ошибка индекса остановила расчёт до получения программ. Индекс исправлен до оценки с сохранением ключей и порогов.

| Ядро / Kernel | Штраф / Penalty |
|---|---:|
| 1 + s | 0.003 |
| (1 + 0.42 s)³ | 0.003 |
| exp(−d/1.5) + 0.1 | 0.003 |
| exp(−d/0.18) + 0.05 | 0.01 |
| exp(−d/1.5) + 0.1 | 0.07 |

## Дополнительные проверки · 1.0.0 · 01.01.2027

```sh
python3 -IB controls.py
```

[Скрипт](controls.py) · [Эталонный вывод](controls.txt). Нужен NumPy. Проверено на CPython 3.12.16 и NumPy 2.3.5. Оставьте `replay.py` рядом. Скрипт проверяет средние с абсолютным допуском 10⁻⁶ и указанные в коде целые счётчики. Финальные разряды могут зависеть от реализации линейной алгебры. Исходные 168 записей не меняются.

- **Один пуск с известными параметрами.** Выбираем программу по верхней оценке из §8, не используя целевые значения. Первый шумовой ряд потока 801, 32 объекта допуска, затем 128 объектов оценки. На исходных 24, дополнительных 64 и ещё 64 приёмниках прошли все. Это эмпирический порог. При неограниченном гауссовском шуме условие |η| ≤ 3σ выполняется не всегда. Одна из дополнительных проверок строит отдельный пример точного восстановления одним пуском вне исходных 88 настроек.
- **Разделение причин выигрыша.** Четыре столбца — прежний прогноз, квадратичная регрессия, использование смены полярности, обе поправки. Вариант с полярностью заменяет общий шумный отсчёт фона средним по всем 64 × 61 показаниям. Он предполагает постоянный фон и противоположные вклады двух полярностей. Поиск проб и внешний допуск из основной серии остаются прежними. На ключах 71235001–71235032 с двумя приёмниками одиночные с обеими поправками выигрывают у исходного синтеза 64 раза из 64, при одинаковой обработке 7 из 64. Это отдельная проверка на известном механизме.
- **Различные действия.** В исходной проверке 124 из 768 кодов дают только фон, 30 действуют как выбранные команды. Сумма чисел разных действий по приёмникам равна 604. Ключ 945 каждый раз задавал одну библиотеку и одну вторую случайную команду. В разведочном тесте 81235001–81235012 на каждом приёмнике для оценки взяты 32 разных ненулевых тройки коэффициентов вне исходной панели и всех выбранных проб. Сравнение точное по целым числителям. Тройки однозначно задают функции отклика на всём прямоугольнике, поскольку соответствующие степени R линейно независимы. Фильтр применяется после выбора сигналов только к проверочным командам.
- **Равный бюджет нового объекта.** Два пуска, обе поправки, одинаковые объекты и шум. На каждом приёмнике восемь банков по 2 048 программ с разными ключами. Случайный метод берёт первую, библиотека максимизирует ‖Bu‖². В отличие от исходного опыта дополнительных попыток нет. Средние NRMSE составили 0,299687 и 0,038719 соответственно, у одиночных 0,041770 и у синтеза 0,039613. Библиотека опередила синтез по среднему восьми повторов на 10 приёмниках из 24. Во всех повторах совпадают объекты и шум. Число импульсов и объём вычислений не уравнивали.

## Two readings for a hidden echo

[Example](example.json) · [Scores](scores.csv) · [Receiver configurations](receivers.jsonl)

Two objects give the same reading under a direct pulse. Can the same sensor tell them apart using an echo? In this simulation, a program uses its own prediction errors to choose a second signal. Target pressures are revealed for calibration only after selection.

### Check the exact certificates

From this directory, run

```sh
python3 -IB verify.py
```

Python 3.10 or later with its standard library is sufficient. The checker verifies the exact one-shot obstruction, the two-shot monotonicity criterion and the reduced and single-pulse controls for every receiver. It computes with exact fractions representing the recorded double-precision numbers, evaluates the example and aggregates the score rows. This step checks the stored records without rerunning the simulation. The output includes 24/24 and 64/64 verified pairs and the number of pulses left in the additional signal, 111 of 192 and 307 of 512, respectively.

The noiseless example contains two objects with the same direct pressure A. Both give a direct reading of 1.374935. The second probe gives −0.716924 and −1.599231 respectively. In `programs`, the first matrix describes the direct pulse. The second describes the selected sequence. Ticks and lines are zero-based. First reflections from (0, 4), (1, 3) and (2, 1) coincide at tick 5. Use the equations above with c0 equal to the first gain and c1 = c2 = 0 for the direct probe, or the `coefficients` array for the compound probe.

### Regenerate the programs and scores

```sh
python3 -IB replay.py
```

This step requires NumPy. Tested on Python 3.12.16 with NumPy 2.5.5 on an arm64 CPU. The standard library check also ran on Python 3.15.0. Both commands run offline and write no files. The standalone implementation regenerates objects and noise from the supplied seeds, selects programs, recomputes 168 scores and acceptance decisions, checks pruning and repeats the paired bootstrap. Programs and acceptance decisions must agree exactly. Score deviations must be less than 10⁻⁸. Different linear algebra libraries can change choices near a tie. The maximum absolute discrepancy on the tested setup was about 1.02 × 10⁻¹³.

| Stage | Scope |
|---|---|
| Main experiment | 12 sets of two receivers. Five methods for echoes, plus synthesis with a matched boundary and with an unrelated target. Total of 24 × 7 rows. |
| Follow-up | 32 more sets of two receivers. Program selection, pulse removal and a separate one-extra-pulse control. The error table covers the main experiment. |
| After model disclosure | Exact conditions for one and two measurements verified for all 88 settings. The pressure domain is continuous and the set of receiver configurations finite. |

In the main echo condition, synthesis used 66 shots for each of the 64 search objects and two shots per new object thereafter. Median normalized prediction error on new actions was 0.07501 for synthesis and 0.07627 for library search. External MAE after calibration was 0.008351 and 0.008067 respectively. The gain in mean normalized error fell short of the 10% criterion. With independent targets the same action forecasts remained accurate, yet the external check rejected all 24 designs.

### Technical details

- **Data.** Each set contains 64 objects for search and subsequent calibration, 32 for acceptance testing and 128 for scoring. Paired objects remain in the same split. The receivers sharing a seed operate on the same objects and stay together during bootstrap resampling.
- **Models.** Center each input column and scale by its standard deviation floored at 0.022. In the shared kernel table above, s denotes the mean product of corresponding features and d the mean squared distance across features. External calibration minimizes MAE + 0.12 RMSE + 0.003 per input component over models with fixed features, clipping predictions to [0, 1].
- **Programs.** Each 30-character string describes six ticks on five lines. `+`, `-` and `0` give the two polarities and no pulse. In `scores.csv`, `/` separates shots. In `receivers.jsonl`, `raw`, `reduced` and `single` give only the extra shot. The `body` field identifies a receiver in a pair.
- **Scores.** `nrmse` is the error norm ratio for 32 fresh switch codes, `mae` the mean absolute external error on [0, 1], and `gate` the acceptance decision (1 or 0). `reads` and `pulses` are per new object. `legacy` uses the direct shot, `singles` adds individual pulses based on prediction error, `random` adds random programs, `library` selects from 2,048 candidates, and `synthesis` designs a signal from joint residual directions.
- **Stages.** The designer receives the observations and a callback for probing. It fixes the program before predicting actions. A separate regressor then receives external labels. The `unrelated` control changes only the labels. This replay uses a disclosed model and known seeds. A fresh independent evaluation would require new data.
- **Scope.** The procedure relies on resets, repeated access to an object and additive responses. Single probes may miss interactions. An indexing error in the first follow-up attempt stopped computation before any plan was produced. It was corrected before scoring, retaining the original seeds and thresholds.


### Additional checks · 1.0.0 · 2027-01-01

Run `python3 -IB controls.py` with NumPy and the adjacent `replay.py`. [Code](controls.py) · [Reference output](controls.txt). Tested with CPython 3.12.16 and NumPy 2.3.5. The script checks selected counts exactly and mean scores within 10⁻⁶. Last digits may vary across linear algebra implementations. It leaves the original 168 rows intact.

- **Known-parameter single shot.** Minimize the Section 8 conditional bound without target labels. Use the first noise row of stream 801 on 32 acceptance objects and 128 scoring objects. All 24 original, 64 follow-up and 64 further receivers pass the empirical gate. Gaussian noise can exceed 3σ. A separate example outside the 88 recorded settings permits exact one-shot recovery.
- **Forecast controls.** Columns report the original predictor, quadratic regression, use of reversed polarity and both changes. The polarity correction uses a constant background estimated over 64 × 61 readings and assumes opposite contributions. The original selection and external acceptance results remain intact. For seeds 71235001–71235032 with two receivers each, single pulses with both changes beat original synthesis on 64 of 64 receivers and equally revised synthesis on 7 of 64. This is a separate replication on a known mechanism.
- **Distinct actions.** Of 768 original codes, 124 give background only and 30 match selected actions in effect. Within-receiver distinct counts sum to 604. Restarting seed 945 gave one library and the same random second command. In an exploratory extension on seeds 81235001–81235012, select 32 distinct nonzero triples per receiver, excluding the panel and all chosen probes. Compare integer numerators exactly. The powers of R are linearly independent on the pressure rectangle, so distinct triples give distinct response functions. Apply this filter only to test commands after probe selection.
- **Equal shots per new object.** Two shots, both changes and the same objects and noise. Draw eight separately seeded banks of 2,048 programs per receiver. Random takes the first and library maximizes ‖Bu‖². No extra attempts are allowed in this comparison. Mean NRMSE was 0.299687 and 0.038719 respectively, 0.041770 for single pulses and 0.039613 for synthesis. Averaged over the eight draws, the library beat synthesis on 10 of 24 receivers. Draws share objects and noise. Pulse counts and computation differ.

[Вклад и статус работы / Contributions and status](CONTRIBUTORS.md)

Постановка задач / Research questions — Кузнецов Андрей Викторович · [ORCID 0009-0006-2369-7949](https://orcid.org/0009-0006-2369-7949)
