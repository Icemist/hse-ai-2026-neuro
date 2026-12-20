# Вопросы к защите MORE IS UP в спайковой сети Ene

Алексей Воронов и Дарья Марышева

## Как начать выступление

**Даша**

Если положить четвёртую книгу на стопку, книг станет больше и стопка вырастет. Если положить рядом, число изменится, а высота останется прежней. Как сеть учится связывать эти два признака?

> If we put a fourth book on the stack, it gets taller. If we put it beside the stack, the count still goes up, but the height stays the same. How could a network learn that association?

**Алексей**

Мы с Дашей решили делать проект вместе. К тому времени я уже написал свой симулятор спайковых сетей Ene. Я предложил взять метафору MORE IS UP и посмотреть в Ene, как сеть учится связывать высоту и количество. Даша поддержала идею и набросала план исследования.

> Daria and I decided to team up for the course project. I suggested using Ene, a spiking network simulator I built, to explore MORE IS UP. How does a network learn to link height and quantity? Daria liked the idea and drafted the research plan.

## Главный вывод

Когда высота поступала первой, сеть точнее предсказывала количество. Если первым шёл сигнал количества, сеть точнее оценивала высоту. Так было во всех десяти сетях. Порядок сигналов задали мы.

> Changing which signal came first reversed the advantage in all ten networks. We set the timing ourselves. How that timing develops in people is still an open question.

## Четыре гипотезы

| Гипотеза | Результат |
| --- | --- |
| H1. Совместный опыт | Верные пары дали меньшую ошибку, чем перемешанные (1,44 и 2,53 блока). Сила отклика сама по себе ненадёжна. |
| H2. Направление | При ранней высоте точнее прогноз количества. Если раньше дать количество, точнее прогноз высоты. |
| H3. Стресс | С динамическим стрессом ни одна сеть не достигла стабильности. С малым постоянным шагом её достигли 8 из 10. |
| H4. Перенос | На тонких блоках и числовых уровнях воды сохранилась связь «выше значит больше». Ошибка счёта тонких блоков выросла. |

## Переход к вопросам

- [Зачем нам спайковая сеть](#зачем-нам-спайковая-сеть)
- [Чему научился подъёмник](#чему-научился-подъёмник)
- [Что определило направление](#что-определило-направление)
- [Стресс и перестройка сети](#стресс-и-перестройка-сети)
- [Что переносится на новый материал](#что-переносится-на-новый-материал)
- [Как читать результаты](#как-читать-результаты)

## Зачем нам спайковая сеть

*Слайды 2, 3 и 4. При коротком выступлении начните с четвёртой книги. К истории робота можно вернуться в ответах.*

### 1. Откуда взялись Ene и MONOMORIUM?

*Where did Ene come from?*

**Алексей.** В 2017 году я собирал шестиногого робота MONOMORIUM. Хотел понять, как он мог бы сам научиться двигаться. Отлаживать шесть ног и управление одновременно было трудно, поэтому я перенёс опыты в симулятор Ene.

> I started with a six-legged robot called MONOMORIUM. I wanted to see how it could learn to move. I built Ene so I could study the controller separately from the mechanics.

### 2. Почему вы выбрали именно спайковые нейроны?

*Why use a spiking network?*

**Алексей.** В Ene можно проследить, пришёл ли импульс до разряда следующего нейрона или после. От этого зависит, усилится связь или ослабнет. Мы смогли сдвинуть один и тот же сигнал во времени и посмотреть, как изменится обучение.

> I wanted to try out an idea from the course in a simulator I had already built. Ene lets us move a burst of spikes earlier or later and see how that changes learning.

### 3. При чём здесь метафора, если сеть получает числа?

*How does stacking relate to a metaphor?*

**Даша.** Положим четвёртую книгу сверху. Книг станет больше, а стопка вырастет. Если положим рядом, изменится только число книг. В выражении «цены выросли» мы тоже описываем количество через высоту. Мы проверяем, как сеть связывает эти признаки. Языка в опыте нет.

> Put a fourth book on top and the stack gets taller. Put it beside the stack and only the count changes. We study a possible basis for phrases like “prices went up.” We never give the network any words.

### 4. Почему MORE IS UP, если вы угадываете число по высоте?

*Isn’t your prediction going the other way?*

**Даша.** Название говорит о том, что мы описываем количество через высоту. В эксперименте мы задаём два разных вопроса. По высоте угадываем число блоков и по числу блоков предсказываем высоту. Так можно сравнить обе стороны одной связи.

> MORE IS UP names a way of describing quantity in spatial terms. In the experiment, we test both directions of the same association to see which prediction is more accurate.


## Чему научился подъёмник

*Слайды 5 и 6. На четвёртой отметке покажите, как меняется выбор команды до и после 480 движений.*

### 5. Что именно робот выучил до знакомства с блоками?

*What did the lift learn before it saw any blocks?*

**Алексей.** У подъёмника 20 команд и 20 остановок. Для каждого робота мы случайно назначили каждой команде свою остановку. За 480 проб он научился предсказывать высоту по сигналу привода. Команду для цели выбирает программа.

> Each command takes the lift to a fixed stop. After 24 rounds of 20 movements, the network can predict the height from the actuator signal. The program uses that prediction to choose a command.

### 6. Зачем по 20 нейронов, если блоков всего десять?

*Why use 20 neurons for just ten block counts?*

**Алексей.** При близких значениях отвечают частично одни и те же клетки. Для высоты (V) мы задали линейную шкалу, для количества (Q) логарифмическую. Для обеих групп выбрали по 20 клеток. Оптимальный размер мы не искали.

> Several neurons respond to each value, and nearby values activate overlapping groups. We picked 20 cells for each group so we could compare the two directions. We did not optimize the group size.

### 7. Откуда сеть знает, сколько блоков в стопке?

*Does the network get the correct count?*

**Алексей.** Мы показали 300 стопок по десять блоков. Ранний сигнал высоты идёт от привода. Через 20 мс симулятор подаёт высоту и количество вместе. При проверке отключаем привод и обучение. Сеть получает один признак и предсказывает другой.

> As each block is added, the actuator gives an early height cue. After 20 ms the simulator supplies both height and count. At test time we turn off learning and the actuator cue and provide just one measurement.

### 8. Где здесь телесный опыт?

*What makes this experience embodied?*

**Даша.** У движения есть наблюдаемое последствие. Подъёмник меняет положение, затем робот получает сигнал высоты. Позже мы используем эту выученную связь при работе со стопками. Сам захват блоков и зрение по изображениям мы не моделировали.

> The robot acts and receives feedback about where the lift stopped. Later we reuse that learned response as a height cue. This is a simplified sensorimotor task. We do not simulate grasping or image recognition.


## Что определило направление

*Слайды 8, 9 и 10. Покажите две строки в итогах демо. Сначала раннюю высоту, затем раннее количество.*

### 9. Достаточно ли того, что две группы активны вместе?

*Does firing together guarantee a useful association?*

**Даша.** Мы перемешали значения высоты между примерами, сохранив набор значений. Ошибка в числе блоков выросла с 1,44 до 2,53. При этом отклик стал даже сильнее. Поэтому H1 получила частичную поддержку. По числу импульсов нельзя судить о точности.

> When we shuffled the heights, count error rose from 1.44 to 2.53 blocks. The network actually fired more in a separate response test. Strong activity alone tells us little about accuracy.

### 10. Разве вы сами не заложили нужное направление?

*Did you build the preferred direction into the model?*

**Алексей.** Мы задали, какой сигнал поступит первым. Начальные связи в обе стороны были зеркальными. Когда раньше приходила высота, все десять сетей точнее оценивали количество. Когда первым давали количество, все десять точнее оценивали высоту.

> We chose the order of the cues. The two directions started with matching weights and delays. Reversing the cue order reversed the prediction advantage in all ten networks. We still need to explain how an agent might choose that order.

### 11. Может, высоте просто досталось больше импульсов?

*Could the extra spikes alone explain the effect?*

**Алексей.** Мы сдвинули тот же пакет импульсов высоты в середину интервала, когда поступают оба признака. Число импульсов сохранили. Ошибка в числе блоков выросла с 1,44 до 4,05. В этой проверке важно, когда именно приходят импульсы.

> We kept the same burst and moved it into the interval when both signals were present. Count error went from 1.44 to 4.05 blocks. The number of spikes alone cannot explain that difference.

### 12. Если без подъёмника тоже работает, зачем он нужен?

*Do you actually need the lift?*

**Даша.** Подъёмник показывает, откуда может взяться ранний сигнал высоты. Когда мы дали его напрямую, ошибка составила 1,38 блока против 1,44 с подъёмником. Для этого эффекта в нашей модели достаточно ранней подсказки. Необходимость движения мы не доказали.

> The lift gives us one way to produce an early height cue. A direct cue worked about as well, with an error of 1.38 blocks versus 1.44 with the lift. The effect did not require movement in this setup.


## Стресс и перестройка сети

*Слайды 6, 10 и 12. Для примера с 420 связями выберите в демо «Связи» и перейдите от начала к последнему кадру.*

### 13. Что меняет связь между двумя нейронами?

*How does spike timing change a connection?*

**Алексей.** Мы используем правило STDP. Если импульс дошёл до второго нейрона незадолго до его разряда, такая пара событий усиливает связь. При обратном порядке связь ослабевает. Мы учитываем время на прохождение аксона и суммируем вклад пар.

> We use spike-timing-dependent plasticity, or STDP. A spike that arrives just before the receiving neuron fires tends to strengthen the connection. In the opposite order it tends to weaken it. Travel time matters.

### 14. Что вы называете стрессом? Это гормон?

*What does stress mean in your model?*

**Алексей.** Это одно число для всей сети. Оно учитывает ошибки обоих прогнозов, причём недавние ошибки имеют больший вес. Когда стресс растёт, сильнее меняются веса связей. В этом опыте пороги нейронов постоянны. Биологию конкретного гормона мы не моделировали.

> Stress is our name for a running estimate of prediction error in both directions. Larger errors lead to bigger weight updates. The firing thresholds stay fixed. We did not model a specific hormone.

### 15. Помог ли стресс и с чем вы его сравнили?

*Did stress help compared with a fixed learning rate?*

**Даша.** При малом постоянном шаге стабилизировались 8 сетей из 10. Со стрессом этого не произошло ни разу. Когда мы перемешали шаги обучения во времени, ошибка почти не изменилась (1,443 и 1,445 блока). Гипотеза H3 не подтвердилась.

> With a small fixed learning rate, eight networks stabilized. With dynamic stress, none did. Our criterion was less than 1% weight change in each of the last three rounds. Shuffling the learning rates barely changed count error.

### 16. Если связей осталось 420, что изменилось?

*How can the network change if it still has 420 links?*

**Алексей.** В демо было по 210 связей в обе стороны. Стало 256 в сторону количества и 164 в сторону высоты. Сеть потеряла 101 слабую связь и создала 101 новую. Как с тропами в снегу, одни пути исчезали, а другие закреплялись.

> In the example on screen, 101 weak links disappeared and 101 formed. We started with 210 in each direction and ended with 256 toward quantity and 164 toward height. The number of neurons stayed fixed.


## Что переносится на новый материал

*Слайды 11, 12 и 13. Предложите представить рядом две стопки одинаковой высоты. Какой сигнал помог бы их различить?*

### 17. Сможет ли сеть отличить четыре блока от восьми?

*Can the network tell four blocks from eight?*

**Даша.** Если восемь тонких блоков дают ту же высоту, что четыре обычных, данных для выбора не хватает. Без дообучения ошибка на тонких блоках выросла с 1,44 до 2,60 блока. При этом более высоким стопкам сеть обычно приписывала больше предметов.

> Four thick blocks and eight thin ones can reach the same height. Without thickness information the count is ambiguous. Count error rose to 2.60 blocks, even though taller stacks still tended to get larger estimates.

### 18. Сеть действительно видела воду в стакане?

*Did the network actually see water in a glass?*

**Алексей.** Мы подавали числа от 0,5 до 10 с шагом 0,5 через тот же вход высоты. Половина уровней совпала с привычными, остальные были промежуточными. Корреляция 0,889 посчитана по всем уровням вместе. Изображений стакана не было.

> We supplied numerical levels through the same height input. Half were familiar levels and half were in between. The correlation of 0.889 covers both groups together. There were no pictures of glasses or water.

### 19. Что тогда показывает проверка переноса?

*What carried over to the new examples?*

**Даша.** Проверили, растёт ли ответ сети с измеренной высотой. До и после обучения корреляция Спирмена составила −0,033 и 0,737 на тонких блоках, 0,047 и 0,889 на уровнях воды. Рост есть во всех десяти сетях. Для точного счёта одного сигнала высоты мало.

> Higher inputs generally led to larger estimates. The rank correlation improved in all ten networks. For thin blocks it rose from −0.033 to 0.737, and for water levels from 0.047 to 0.889. The count could still be off.

### 20. Как устроить более строгую проверку переноса?

*How would you make the transfer test harder?*

**Даша.** Сначала я бы отдельно оценила промежуточные уровни. Затем можно закодировать количество числом звуков и проверить связь с высотой, не меняя веса между группами. Для будущего опыта IMPORTANT IS BIG нужно независимо определить важность.

> I would first score the unfamiliar levels separately. Then I would test whether a sequence of sounds could activate the same quantity code without retraining its link to height. For IMPORTANT IS BIG, we would also need an independent measure of importance.


## Как читать результаты

*Слайды 7, 8 и 9. Первые три экрана демо показывают одну сеть. Сводка на последнем экране охватывает все десять.*

### 21. Почему на экране 4,25 и 6,46, а в таблице 1,44 и 4,47?

*Why are the numbers on the demo and the chart different?*

**Алексей.** 4,25 и 6,46 показывают средние ответы одной сети на уровне 4. Правильный ответ в обе стороны равен четырём. В таблице приведены ошибки. Мы рассчитали среднюю абсолютную ошибку каждой сети по всем уровням, затем взяли медиану по десяти сетям.

> The demo shows one network’s average guesses for level four. The chart shows errors across all levels. We took the mean absolute error for each network and then the median across ten networks.

### 22. А вдруг сеть просто стала хуже предсказывать высоту?

*Did the reverse prediction simply get worse?*

**Даша.** Обратный прогноз действительно ухудшился. Его ошибка выросла с 2,51 до 4,47 уровня. Одновременно ошибка в оценке количества упала с 2,83 до 1,44 блока. Оба изменения произошли во всех десяти сетях. Сравнение с началом важно для интерпретации H2.

> Both effects contributed. Count error fell from 2.83 to 1.44 blocks, while height error rose from 2.51 to 4.47 height units. We saw both changes in every network.

### 23. Сколько было независимых проверок? Что с пропусками?

*How many independent runs were there? What about silent trials?*

**Алексей.** Мы взяли десять независимых сетей. В каждом режиме проверили каждую сеть по 400 раз в каждом направлении. Для количества получили 100% ответов, для высоты 95%. Даже со штрафом за пропуск прогноз количества остался точнее.

> We started from ten independent networks. Each had 400 test trials per direction in each condition. Response rates were 100% for count and 95% for height. Penalizing silence gave the same ordering.

### 24. Что происходит вживую? Можно повторить вычисления?

*Is the network learning live? Can we repeat the experiment?*

**Алексей.** В браузере мы переключаем записанные состояния и смотрим импульсы отдельных проб. Повторить обучение можно в Python. Для ускорения мы считали серии в NumPy и сверили 19 200 последовательностей импульсов с движком Ene.

> The browser replays recorded trials. The Python scripts rerun the training and the controls. We ran batches in NumPy and checked 19,200 spike traces against Ene.

## Для сверки

- [Методика](../docs/methods.md)
- [Результаты по условиям](../results/summary.csv)
- [Данные по каждому запуску](../results/runs.csv)
- [Презентация](ene-height.pptx)
