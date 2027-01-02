<a name="bogom-research--01"></a>

# BOGOM Research

[English](README.md) · [BOGOM OS](https://github.com/BogomSPB/BOGOM-OS) · [Скачать выпуск (ZIP)](https://github.com/BogomSPB/BOGOM-Research/releases/download/v1.0.0/BOGOM-Research-v1.0.0.zip) · [Поддержать](https://bogom.org/ru/support/)

Мы создаём искусственный разум. Как он сможет заметить собственную ошибку, если показания датчиков совпадают с его прогнозом?

В компьютерном эксперименте модель почти безошибочно предсказала, как изменится сигнал. Но когда её попросили определить знак скрытой величины, она ошиблась в **15 522 случаях из 16 265**. [Почему так произошло?](#iv--точный-прогноз-неверный-знак)

[Четыре работы на двух языках](https://github.com/BogomSPB/BOGOM-Research/releases/tag/v1.0.0) · [Как проверить](#как-проверить) · [Как цитировать](#как-цитировать)

Замысел проекта, постановка задач и критерии оценки — Кузнецов Андрей Викторович · [ORCID](https://orcid.org/0009-0006-2369-7949). Модели, доказательства, программы, эксперименты и тексты подготовили ChatGPT и ИИ-агенты. [Вклад и статус рукописей](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/CONTRIBUTORS.md)

## I · Два измерения для скрытого эха

**Можно ли различить два объекта одним датчиком, если сначала они звучат одинаково?**

В [акустической модели](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/example.json) первый импульс дал одно и то же показание для обоих объектов. Программа подобрала второй сигнал. Теперь датчик показал −0,717 для одного объекта и −1,599 для другого.

На 88 проверенных настройках без шума для точного восстановления понадобилось два измерения. При известных параметрах одного хватило для заданной точности. Преимущество синтеза сигнала по средней ошибке прогноза составило 0,59 % при цели 10 %. Интервал неопределённости включает ноль.

[Читать PDF](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/echo.ru.pdf) · [PDF in English](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/echo.en.pdf) · [Доказательства и код](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/README.md) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/references.bib)

<a name="ii--минимаксная-цена-проверки-двоичного-факта-на-графе-при-ограниченном-числе-раундов"></a>

## II · Сколько стоит проверить факт?

**Как изменится цена проверки, если источники могут незаметно поменять ответы?**

В примере 25 источников стоят по кругу. В каждом раунде у любой пары соседей хотя бы один ответ верен. Каждый запрос стоит одинаково. Если ответы постоянны, за три раунда можно гарантированно установить истину. В худшем случае требуется **7 запросов**. Если между раундами показания могут один раз незаметно измениться, то при той же истине минимум вырастает до **17 запросов**.

Числа относятся к этому кольцу. Для постоянных показаний работа даёт способ вычислить точную минимальную цену и на других графах, когда известны тарифы и ограничения на совместные ошибки.

[Минимаксная цена проверки двоичного факта на графе при ограниченном числе раундов](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/verification.ru.pdf) · [PDF in English](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/verification.en.pdf) · [Доказательства и код](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/README.md) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/references.bib)

<a name="iii--точные-границы-числа-листьев-для-проверки-числа-состояний-детерминированных-древесных-автоматов"></a>

## III · Какой тест обнаружит разницу?

**Две программы согласны на всех малых примерах. Когда они впервые ответят по-разному?**

В работе построены два автомата с пятью и четырьмя состояниями. Они обрабатывают ветвящиеся данные. На всех деревьях с числом листьев до 43 включительно ответы совпадают. Первое различие появляется на дереве с **44 листьями**.

Для древесных автоматов получена точная граница размера наибольшего теста. Отдельно изучены автоматы, которые читают слова. Если ни один автомат с числом состояний до десяти включительно не распознаёт язык, это можно показать на 64 размеченных словах или меньше. В одном примере с алфавитом из 20 букв нужны 62 слова. Точный максимум для этой задачи пока неизвестен.

[Точные границы числа листьев для проверки числа состояний детерминированных древесных автоматов](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/trees.ru.pdf) · [PDF in English](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/trees.en.pdf) · [Доказательства и код](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/README.md) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/references.bib)

## IV · Точный прогноз, неверный знак

**Почему точный прогноз не гарантирует, что система правильно поняла объект?**

Датчик регистрирует смесь нескольких сигналов. В линейной модели разные объяснения одних и тех же промежуточных показаний допускают противоположные знаки скрытой величины. Даже если поменять все выданные знаки на противоположные, [останутся 743 ошибки](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/expected.txt).

Во второй части эксперимента программе сообщили, как смешиваются сигналы и в каких пределах может меняться калибровка. При этих условиях совместная проверка дала **16 383 верных ответа из 16 384**. Для последнего случая найдены два допустимых объяснения с разными знаками. В нём система воздержалась от ответа.

[Читать PDF](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/model.ru.pdf) · [PDF in English](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/model.en.pdf) · [Доказательства и код](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/README.md) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/references.bib)

## Как проверить

[Скачайте выпуск 1.0.0](https://github.com/BogomSPB/BOGOM-Research/releases/download/v1.0.0/BOGOM-Research-v1.0.0.zip) и распакуйте архив. В папке каждой работы есть PDF и текст для чтения без интернета. Все эксперименты используют синтетические данные.

Для начала откройте в терминале папку выпуска, где лежит файл `papers.json`, и выполните одну команду. Нужен CPython 3.10 или новее. Для этой проверки достаточно стандартной библиотеки.

~~~sh
python3 -IB papers/model/verify.py
~~~

В [эталонном выводе](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/expected.txt) найдите строку с `wrong 15522`. В конце должно быть `OK`. Эта команда проверяет сохранённые данные работы IV.

<details>
<summary>Повторить каждую работу или весь выпуск</summary>

Все команды выполняются из корня распакованного архива. Для полного повтора I и IV нужен NumPy. Весь выпуск проверялся на CPython 3.12.16 и NumPy 2.3.5. В комплекте 21 программа, включая длительные переборы.

**I** · `python3 -IB verify.py --paper echo --run` · `3/3 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/SHA256SUMS)

**II** · `python3 -IB verify.py --paper verification --run` · `6/6 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/SHA256SUMS)

**III** · `python3 -IB verify.py --paper trees --run` · `8/8 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/SHA256SUMS)

**IV** · `python3 -IB verify.py --paper model --run` · `4/4 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/SHA256SUMS)

**Весь выпуск** · `python3 -IB verify.py --run` · `21/21 passed`

Команда `python3 -IB verify.py` сверяет контрольные суммы файлов четырёх работ. Параметр `--strict` при запуске программ требует побайтового совпадения с имеющимися эталонами. На разных платформах последние разряды результатов NumPy могут различаться.

</details>

## Как цитировать

[Все работы в BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/references.bib) · [Каталог](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers.json) · [Выпуск 1.0.0 от 1 января 2027 года](https://github.com/BogomSPB/BOGOM-Research/releases/tag/v1.0.0)

Для ссылки на отдельную работу выберите **BibTeX** рядом с ней. В файле есть записи для обоих языков. Для ссылки на [комплект программ и данных](CITATION.cff) используйте **Cite this repository** на главной странице GitHub.

Это открытые рабочие рукописи. Независимая экспертиза человеком пока не проводилась.

Нашли ошибку или контрпример? [Напишите нам](mailto:bogom@vk.com?subject=BOGOM%20Research). Укажите номер работы, версию и место в доказательстве или команду, на которой разошлись результаты.

## Поддержать исследования BOGOM

Пожертвования помогают нам арендовать серверы для новых экспериментов и проверки воспроизводимости результатов.

**[Поддержать проект](https://bogom.org/ru/support/)**

[История выпусков](CHANGELOG.md) · [Тексты и данные, CC BY 4.0](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/NOTICE.md) · [Проверочные программы, MIT](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/LICENSES/MIT.txt)
