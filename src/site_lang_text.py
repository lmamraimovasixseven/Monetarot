"""Translations of the site's interface wording (D65): English pattern -> (Russian, Kazakh). D84: Chinese was removed.

AI-generated: produced by an AI assistant (Claude), not reviewed by a native speaker. The English text is authoritative.
Patterns come from src/site_lang.py: {s0} ... are child elements (ledger numbers, links, terms), {n0} ... numbers and
{d0} ... dates of the English text, filled in by the browser, so no translation holds a number of its own. [[term]] marks
the English statistical term, shown in brackets at its first use on a page. Kazakh is written in Cyrillic.

Glossary (D81). The terms below are used the same way on every page. "verified" = seen in a Kazakh-language title of the
National Bank of Kazakhstan (nationalbank.kz, 2026-12-07); every other Kazakh term is the assistant's choice and is
listed for a native speaker in TODO_HUMAN.md ("Native-speaker review needed").

  English              Russian                         Kazakh
  Hold (class)         Без изменений (+ "(Hold)" once)  Өзгеріссіз
  a hold (in prose)    сохранение ставки без изменений  өзгеріссіз қалдыру
  Decrease / cut       снижение                         төмендету (verified)
  Increase / hike      повышение                        көтеру
  base rate            базовая ставка                   базалық мөлшерлеме (verified)
  frozen model         модель заморожена (label);       бекітілген модель
                       замороженная модель (in prose)
  track record         история прогнозов                болжамдар тарихы
  forecast             прогноз                          болжам
  holdout              отложенная выборка               кейінге қалдырылған іріктеме
  percentage points    п. п.                            п.т.
  NBK                  НБК                              ҚРҰБ
Accepted Latin text inside a translation: model and test names (logit, Diebold–Mariano, Holm, White, OLS,
RMSE, RPS, LR, VIF, STL, HC0/HC1, argmax), the names Monetarot, GitHub, JavaScript, Render, Claude and BIS/ECB/LPR, file
and series names, quoted English source titles, URLs and the English terms shown in brackets ([[...]]).
Numbers: Russian and Kazakh "53,2 %" (decimal comma, no-break space before %; D86, by the owner's instruction, although
the NBK's Kazakh texts write "15,75%"); thousands are grouped with a no-break space in Russian and Kazakh. app.js formats them
from the English digits (UI "num"), so no translation holds a number of its own. Dates: Russian "22 января 2027",
Kazakh "2027 жылғы 22 қаңтар" (UI "date" and "months").
"""

# ruff: noqa: E501
TEXT: dict[str, tuple[str, str]] = {
    # ------------------------------------------------------------------ header and navigation (every page)
    "NBK": ("НБК", "ҚРҰБ"),
    "NBK rate decisions": ("Решения НБК по ставке", "ҚРҰБ мөлшерлеме шешімдері"),
    "Site sections": ("Разделы сайта", "Сайт бөлімдері"),
    "Home": ("Главная", "Басты бет"),
    "Forecast log": ("Журнал прогнозов", "Болжамдар журналы"),
    "Russia, China, ECB": ("Россия, Китай, ЕЦБ", "Ресей, Қытай, ЕОБ"),
    "Evidence": ("Доказательства", "Дәлелдер"),
    "Methods and limits": ("Методы и ограничения", "Әдістер мен шектеулер"),
    "Run it yourself": ("Запустите сами", "Өзіңіз іске қосыңыз"),
    "Sources": ("Источники", "Дереккөздер"),
    "Team": ("Команда", "Команда"),
    "Data": ("Данные", "Деректер"),
    "Patterns": ("Закономерности", "Заңдылықтар"),
    "Self-review and red-team status":
        ("Самопроверка и статус внешней критики (red team)", "Өзін-өзі тексеру және сыртқы сынның мәртебесі (red team)"),
    "As-of view": ("Вид на дату", "Күнге сай көрініс"),
    "On this page": ("На этой странице", "Осы бетте"),
    "Read further": ("Читать дальше", "Әрі қарай оқу"),
    # ------------------------------------------------------------------ home: hero and answer panel
    "Should a bond manager extend duration before the NBK decision on {d0}?":
        ("Стоит ли управляющему облигациями увеличить дюрацию[[duration]] перед решением НБК {d0}?",
         "Облигация портфелін басқарушы ҚРҰБ-ның {d0} шешіміне дейін дюрацияны[[duration]] ұзартуы керек пе?"),
    "Story view": ("Рассказ", "Әңгіме түрі"),
    "Full view": ("Полный вид", "Толық түрі"),
    "NBK Base-Rate Decision Forecast": ("Прогноз решения НБК по базовой ставке", "ҚРҰБ базалық мөлшерлеме шешімінің болжамы"),
    "Most likely the NBK holds: hold {s0}, cut {s1}, hike {s2}.":
        ("Скорее всего, НБК оставит ставку без изменений[[Hold]]: без изменений {s0}, снижение {s1}, повышение {s2}.",
         "ҚРҰБ мөлшерлемені өзгеріссіз қалдыруы ықтимал: өзгеріссіз {s0}, төмендету {s1}, көтеру {s2}."),
    "Most likely next outcome": ("Наиболее вероятный следующий исход", "Келесі ең ықтимал нәтиже"),
    "Hold": ("Без изменений", "Өзгеріссіз"),
    "Model probabilities of the three outcomes at the next decision, with {n0}% intervals":
        ("Вероятности трёх исходов следующего решения по модели, с {n0}-процентными интервалами",
         "Келесі шешімнің үш нәтижесінің модельдік ықтималдықтары, {n0} % интервалдарымен"),
    "{s0} Increase": ("{s0} Повышение", "{s0} Көтеру"),
    "{s0} Hold": ("{s0} Без изменений[[Hold]]", "{s0} Өзгеріссіз"),
    "{s0} Decrease": ("{s0} Снижение", "{s0} Төмендету"),
    "{n0}% CI {s0}–{s1}": ("{n0} % ДИ[[CI]] {s0}–{s1}", "{n0} % СА[[CI]] {s0}–{s1}"),
    "Conditional model estimate, calibration unverified.":
        ("Условная оценка модели, калибровка не проверена.", "Модельдің шартты бағасы, калибрлеу тексерілмеген."),
    # A date on its own: the browser writes it in the chosen language.
    "{d0}": ("{d0}", "{d0}"),
    "Next scheduled decision: {s0}": ("Следующее плановое решение: {s0}", "Келесі жоспарлы шешім: {s0}"),
    "Policy pressure score": ("Индекс давления на ставку", "Мөлшерлемеге қысым индексі"),
    "−{n0} cut": ("−{n0} снижение", "−{n0} төмендету"),
    "+{n0} hike": ("+{n0} повышение", "+{n0} көтеру"),
    "{n0}% band: {s0} to {s1}": ("{n0}-процентный диапазон: от {s0} до {s1}", "{n0} % диапазон: {s0} бастап {s1} дейін"),
    "Direction flag: not triggered": ("Сигнал направления: не сработал", "Бағыт белгісі: іске қосылмады"),
    "The {n0}% band of the pressure score includes zero, so the model cannot tell pressure towards a cut from pressure towards a hike.":
        ("{n0}-процентный диапазон индекса давления включает ноль, поэтому модель не может отличить давление в сторону снижения от давления в сторону повышения.",
         "Қысым индексінің {n0} % диапазоны нөлді қамтиды, сондықтан модель төмендетуге қарайғы қысымды көтеруге қарайғы қысымнан ажырата алмайды."),
    "Portfolio implication": ("Вывод для портфеля", "Портфель үшін салдары"),
    "Do not extend duration.": ("Не увеличивать дюрацию.", "Дюрацияны ұзартпаңыз."),
    "Action threshold p* = {s0} with equal losses; probability of a cut {s1}.":
        ("Порог действия p* = {s0} при равных потерях; вероятность снижения {s1}.",
         "Тең шығындар кезіндегі әрекет шегі p* = {s0}; төмендету ықтималдығы {s1}."),
    "Under the three-outcome losses the action is: keep duration.":
        ("При потерях для трёх исходов действие такое: сохранить дюрацию.",
         "Үш нәтижелі шығындар бойынша әрекет: дюрацияны сақтау."),
    "Step {n0}: the answer and when it changes": ("Шаг {n0}: ответ и когда он меняется", "{n0}-қадам: жауап және ол қашан өзгереді"),
    "Show all details for this section|Hide the details of this section":
        ("Показать все подробности этого раздела|Скрыть подробности этого раздела",
         "Осы бөлімнің барлық мәліметін көрсету|Осы бөлімнің мәліметін жасыру"),
    "Show all details for this step|Hide the details of this step":
        ("Показать все подробности этого шага|Скрыть подробности этого шага",
         "Осы қадамның барлық мәліметін көрсету|Осы қадамның мәліметін жасыру"),
    "You hold tenge government bonds. Before the NBK decision named in the question, you must choose whether to extend duration. This page walks through what the model says, how sure it is, and what would change the answer.":
        ("У вас государственные облигации в тенге. Перед решением НБК, указанным в вопросе, нужно выбрать, увеличивать ли дюрацию. Эта страница проходит по шагам: что говорит модель, насколько она уверена и что изменило бы ответ.",
         "Сізде теңгедегі мемлекеттік облигациялар бар. Сұрақта аталған ҚРҰБ шешіміне дейін дюрацияны ұзарту-ұзартпауды таңдауыңыз керек. Бұл бет модельдің не айтатынын, қаншалықты сенімді екенін және жауапты не өзгертетінін қадам бойынша көрсетеді."),
    "{n0}. The decision": ("{n0}. Решение", "{n0}. Шешім"),
    "{n0}. The tension": ("{n0}. Противоречие", "{n0}. Қайшылық"),
    "{n0}. The evidence": ("{n0}. Доказательства", "{n0}. Дәлелдер"),
    "{n0}. The forecast": ("{n0}. Прогноз", "{n0}. Болжам"),
    "{n0}. The mechanism": ("{n0}. Механизм", "{n0}. Механизм"),
    "{n0}. The risk": ("{n0}. Риск", "{n0}. Тәуекел"),
    "{n0}. The ask": ("{n0}. Что требуется", "{n0}. Не талап етіледі"),
    "{n0}. The decision.": ("{n0}. Решение.", "{n0}. Шешім."),
    "{n0}. The tension.": ("{n0}. Противоречие.", "{n0}. Қайшылық."),
    "{n0}. The evidence.": ("{n0}. Доказательства.", "{n0}. Дәлелдер."),
    "{n0}. The forecast.": ("{n0}. Прогноз.", "{n0}. Болжам."),
    "{n0}. The mechanism.": ("{n0}. Механизм.", "{n0}. Механизм."),
    "{n0}. The risk.": ("{n0}. Риск.", "{n0}. Тәуекел."),
    "{n0}. The ask.": ("{n0}. Что требуется.", "{n0}. Не талап етіледі."),
    # ------------------------------------------------------------------ home: glossary tips
    "The benchmark that predicts no change in the base rate at every decision.":
        ("Эталон, который на каждом решении предсказывает, что базовая ставка не изменится.",
         "Әр шешімде базалық мөлшерлеме өзгермейді деп болжайтын салыстыру моделі."),
    "A test of whether two forecasts have the same expected loss.":
        ("Тест того, одинаковы ли ожидаемые потери двух прогнозов.", "Екі болжамның күтілетін шығыны бірдей ме екенін тексеретін тест."),
    "The preregistration: target, method and scoring rule, frozen before the outcome is known.":
        ("Предрегистрация: цель, метод и правило оценки, зафиксированные до того, как известен исход.",
         "Алдын ала тіркеу: нәтиже белгілі болғанға дейін бекітілген мақсат, әдіс және бағалау ережесі."),
    "A step-down correction of p-values when several hypotheses are tested together.":
        ("Пошаговая поправка p-значений при одновременной проверке нескольких гипотез.",
         "Бірнеше гипотеза бірге тексерілгенде p-мәндерін сатылап түзету."),
    # ------------------------------------------------------------------ home: step headlines
    "{s0} Before {d0} a bond holder must decide whether to extend duration, under our stated loss assumption of {s1} unit for a wrong call either way.":
        ("{s0} До {d0} держатель облигаций должен решить, увеличивать ли дюрацию, при нашем заявленном допущении о потерях в {s1} единицу за ошибку в любую сторону.",
         "{s0} {d0} дейін облигация ұстаушы дюрацияны ұзарту-ұзартпауды шешуі керек; біздің мәлімделген шығын болжамымыз бойынша кез келген бағыттағы қате шешім {s1} бірлікке тең."),
    "{s0} Hold is most likely, but a cut is not ruled out: its {n0}% interval runs from {s1} to {s2}.":
        ("{s0} Вероятнее всего, ставка останется без изменений[[Hold]], но снижение не исключено: его {n0}-процентный интервал — от {s1} до {s2}.",
         "{s0} Өзгеріссіз қалдыру ең ықтимал, бірақ төмендету жоққа шығарылмайды: оның {n0} % интервалы {s1} бастап {s2} дейін."),
    "Loss ratio r = L{s0}/L{s1}: {s2}": ("Соотношение потерь r = L{s0}/L{s1}: {s2}", "Шығын қатынасы r = L{s0}/L{s1}: {s2}"),
    "miss": ("пропуск", "өткізу"),
    "false": ("ложн.", "жалған"),
    "{s0} The pressure score is {s1}, and its {n0}% band from {s2} to {s3} includes zero.":
        ("{s0} Индекс давления равен {s1}, и его {n0}-процентный диапазон от {s2} до {s3} включает ноль.",
         "{s0} Қысым индексі {s1}, ал оның {s2} бастап {s3} дейінгі {n0} % диапазоны нөлді қамтиды."),
    "The score stayed below zero throughout the holdout, while the NBK held the rate at most decisions":
        ("На всей отложенной выборке[[holdout]] индекс оставался ниже нуля, а НБК на большинстве заседаний оставлял ставку без изменений",
         "Кейінге қалдырылған іріктеме[[holdout]] бойы индекс нөлден төмен болды, ал ҚРҰБ шешімдердің көбінде мөлшерлемені өзгертпеді"),
    "Policy pressure score implied by the stored model at each NBK decision (line) and the actual decision (triangle up = hike, square = hold, triangle down = cut); the holdout period is shaded.":
        ("Индекс давления по сохранённой модели на каждом решении НБК (линия) и фактическое решение (треугольник вверх — повышение, квадрат — без изменений, треугольник вниз — снижение); период отложенной выборки затенён.",
         "Сақталған модель бойынша ҚРҰБ-ның әр шешіміндегі қысым индексі (сызық) және нақты шешім (жоғары үшбұрыш = көтеру, шаршы = өзгеріссіз, төмен үшбұрыш = төмендету); кейінге қалдырылған іріктеме кезеңі көлеңкеленген."),
    "{n0}: Hold, score -{n1}": ("{n0}: без изменений, индекс -{n1}", "{n0}: өзгеріссіз, индекс -{n1}"),
    "{n0}: score -{n1}": ("{n0}: индекс -{n1}", "{n0}: индекс -{n1}"),
    "{n0}: Decrease, score -{n1}": ("{n0}: снижение, индекс -{n1}", "{n0}: төмендету, индекс -{n1}"),
    "{n0}: Increase, score +{n1}": ("{n0}: повышение, индекс +{n1}", "{n0}: көтеру, индекс +{n1}"),
    "{n0}: score +{n1}": ("{n0}: индекс +{n1}", "{n0}: индекс +{n1}"),
    "{n0}: Hold, score +{n1}": ("{n0}: без изменений, индекс +{n1}", "{n0}: өзгеріссіз, индекс +{n1}"),
    "{n0}: Increase, score -{n1}": ("{n0}: повышение, индекс -{n1}", "{n0}: көтеру, индекс -{n1}"),
    "{n0}: Decrease, score +{n1}": ("{n0}: снижение, индекс +{n1}", "{n0}: төмендету, индекс +{n1}"),
    "Model score, prediction (−{n0} cut … +{n1} hike)":
        ("Индекс модели, прогноз (−{n0} снижение … +{n1} повышение)", "Модель индексі, болжам (−{n0} төмендету … +{n1} көтеру)"),
    "Actual NBK decision:": ("Фактическое решение НБК:", "ҚРҰБ-ның нақты шешімі:"),
    "Holdout": ("Отложенная выборка", "Кейінге қалдырылған іріктеме"),
    "Dark line: the policy pressure score implied by the stored model at each decision.":
        ("Тёмная линия: индекс давления по сохранённой модели на каждом решении.",
         "Қою сызық: сақталған модель бойынша әр шешімдегі қысым индексі."),
    "Dots: what the NBK actually decided (−{n0} cut, {n1} hold, +{n2} hike). Shaded: holdout from {n3}, where the frozen model is forecasting out of sample; earlier values are in-sample fits and flatter the model. A useful score would sit above zero before hikes and below zero before cuts.":
        ("Точки: что фактически решил НБК (−{n0} — снижение, {n1} — без изменений, +{n2} — повышение). Затенено: отложенная выборка с {n3}, где замороженная модель прогнозирует вне выборки; более ранние значения — подгонка на обучающей выборке, и они приукрашивают модель. Полезный индекс был бы выше нуля перед повышениями и ниже нуля перед снижениями.",
         "Нүктелер: ҚРҰБ-ның нақты шешімі (−{n0} төмендету, {n1} өзгеріссіз, +{n2} көтеру). Көлеңкеленген: {n3} бастап кейінге қалдырылған іріктеме, мұнда бекітілген модель іріктемеден тыс болжайды; ертерек мәндер іріктеме ішіндегі бағалау, олар модельді шынайыдан жақсы көрсетеді. Пайдалы индекс көтерулер алдында нөлден жоғары, төмендетулер алдында нөлден төмен болар еді."),
    "All": ("Все", "Барлығы"),
    "Last {n0} years": ("Последние {n0} лет", "Соңғы {n0} жыл"),
    "Last {n0} months": ("Последние {n0} месяцев", "Соңғы {n0} ай"),
    "Decision date": ("Дата решения", "Шешім күні"),
    "Latest score-change contributions": ("Вклады в последнее изменение индекса", "Индекстің соңғы өзгерісіне үлестер"),
    "Driver {n0}: Household lending": ("Фактор {n0}: кредитование населения", "{n0}-фактор: халықты несиелеу"),
    "Driver {n0}: Corporate lending": ("Фактор {n0}: кредитование бизнеса", "{n0}-фактор: корпоративтік несиелеу"),
    "Driver {n0}: Exports": ("Фактор {n0}: экспорт", "{n0}-фактор: экспорт"),
    "{s0} (dark: pushes towards a hike, vermillion: towards a cut)":
        ("{s0} (тёмный: толкает к повышению, киноварь: к снижению)", "{s0} (қою түс: көтеруге итереді, қызыл-сарғыш: төмендетуге)"),
    "All six factors push the score towards a cut; household and corporate lending most":
        ("Все шесть факторов толкают индекс к снижению; сильнее всего кредитование населения и бизнеса",
         "Алты фактордың бәрі индексті төмендетуге итереді; ең күштісі — халықты және корпоративтік несиелеу"),
    "Horizontal bars: contribution of each factor to the latest change of the score; labels show the signed value.":
        ("Горизонтальные столбцы: вклад каждого фактора в последнее изменение индекса; подписи показывают значение со знаком.",
         "Көлденең бағандар: әр фактордың индекстің соңғы өзгерісіне үлесі; жазуларда таңбалы мән көрсетілген."),
    "Inflation": ("Инфляция", "Инфляция"),
    "Exports": ("Экспорт", "Экспорт"),
    "Imports": ("Импорт", "Импорт"),
    "Corporate lending": ("Кредитование бизнеса", "Корпоративтік несиелеу"),
    "Household lending": ("Кредитование населения", "Халықты несиелеу"),
    "Consumption": ("Потребление", "Тұтыну"),
    "Inflation: -{n0}": ("Инфляция: -{n0}", "Инфляция: -{n0}"),
    "Exports: -{n0}": ("Экспорт: -{n0}", "Экспорт: -{n0}"),
    "Imports: -{n0}": ("Импорт: -{n0}", "Импорт: -{n0}"),
    "Corporate lending: -{n0}": ("Кредитование бизнеса: -{n0}", "Корпоративтік несиелеу: -{n0}"),
    "Household lending: -{n0}": ("Кредитование населения: -{n0}", "Халықты несиелеу: -{n0}"),
    "Consumption: -{n0}": ("Потребление: -{n0}", "Тұтыну: -{n0}"),
    "On RPS the model barely differs from simple class frequencies (lower is better)":
        ("По RPS[[ranked probability score]] модель почти не отличается от простых частот классов (меньше — лучше)",
         "RPS[[ranked probability score]] бойынша модель қарапайым класс жиіліктерінен әрең ерекшеленеді (неғұрлым аз болса, соғұрлым жақсы)"),
    "Bars: ranked probability score on the holdout for the model, class frequencies and Always Hold.":
        ("Столбцы: ранжированная вероятностная оценка на отложенной выборке для модели, частот классов и «Всегда без изменений».",
         "Бағандар: кейінге қалдырылған іріктемедегі модельдің, класс жиіліктерінің және «Әрқашан өзгеріссіз» моделінің рангтік ықтималдық бағасы."),
    "model": ("модель", "модель"),
    "class frequencies": ("частоты классов", "класс жиіліктері"),
    "Always Hold": ("«Всегда без изменений»[[Always Hold]]", "«Әрқашан өзгеріссіз»[[Always Hold]]"),
    "{s0} On past decisions the model cannot be distinguished from simply predicting a hold.":
        ("{s0} На прошлых решениях модель невозможно отличить от простого прогноза, что ставка не изменится.",
         "{s0} Өткен шешімдерде модельді жай ғана өзгеріссіз деп болжаудан ажырату мүмкін емес."),
    "Change versus previous decision": ("Изменение относительно предыдущего решения", "Алдыңғы шешіммен салыстырғандағы өзгеріс"),
    "Versus the decision of {n0}": ("Относительно решения от {n0}", "{n0} шешімімен салыстырғанда"),
    "Most likely at the next decision: Hold ({s0}); conditional model estimate, calibration unverified":
        ("Наиболее вероятно на следующем решении: без изменений[[Hold]] ({s0}); условная оценка модели, калибровка не проверена",
         "Келесі шешімде ең ықтималы: өзгеріссіз ({s0}); модельдің шартты бағасы, калибрлеу тексерілмеген"),
    "Next scheduled decision": ("Следующее плановое решение", "Келесі жоспарлы шешім"),
    "Announcement date from the NBK calendar in config/forecast_rounds.json":
        ("Дата объявления из календаря НБК в config/forecast_rounds.json", "Жариялау күні config/forecast_rounds.json ішіндегі ҚРҰБ күнтізбесінен"),
    "Side by side": ("Рядом", "Қатар"),
    "Overlay": ("Наложение", "Үстіне салу"),
    "Next scheduled NBK decisions": ("Следующие плановые решения НБК", "ҚРҰБ-ның келесі жоспарлы шешімдері"),
    "DATE NOT CONFIRMED": ("ДАТА НЕ ПОДТВЕРЖДЕНА", "КҮНІ РАСТАЛМАҒАН"),
    "Why these probabilities?": ("Почему такие вероятности?", "Неге осындай ықтималдықтар?"),
    "Timeline": ("Хронология", "Уақыт кестесі"),
    "{s0} All six factors push the score towards a cut, household and corporate lending most; move one to see how far the score shifts.":
        ("{s0} Все шесть факторов толкают индекс к снижению, сильнее всего кредитование населения и бизнеса; сдвиньте один, чтобы увидеть, насколько сместится индекс.",
         "{s0} Алты фактордың бәрі индексті төмендетуге итереді, ең күштісі — халықты және корпоративтік несиелеу; индекс қаншалықты жылжитынын көру үшін біреуін жылжытыңыз."),
    "Scenario control": ("Управление сценарием", "Сценарийді басқару"),
    "Factor to change": ("Изменяемый фактор", "Өзгертілетін фактор"),
    "Scenario policy pressure score": ("Индекс давления в сценарии", "Сценарийдегі қысым индексі"),
    "{n0} vs latest": ("{n0} к последнему", "{n0} соңғымен салыстырғанда"),
    "Scenario P(Increase)": ("P(повышение) в сценарии", "Сценарийдегі P(көтеру)"),
    "Scenario P(Hold)": ("P(без изменений) в сценарии", "Сценарийдегі P(өзгеріссіз)"),
    "Scenario P(Decrease)": ("P(снижение) в сценарии", "Сценарийдегі P(төмендету)"),
    "{n0} pp": ("{n0} п. п.", "{n0} п.т."),
}
TEXT.update({
    # ------------------------------------------------------------------ home: dials (D63) and Scenario lab (D64)
    "Semicircular gauge of the policy pressure score from −{n0} (cut) through {n1} (hold) to +{n2} (hike); the needle shows the stored score and the dark arc its {n3}% band.":
        ("Полукруглая шкала индекса давления от −{n0} (снижение) через {n1} (без изменений) до +{n2} (повышение); стрелка показывает сохранённый индекс, а тёмная дуга — его {n3}-процентный диапазон.",
         "Қысым индексінің −{n0} (төмендету) мен {n1} (өзгеріссіз) арқылы +{n2} (көтеру) дейінгі жарты дөңгелек шкаласы; тіл сақталған индексті, ал қою доға оның {n3} % диапазонын көрсетеді."),
    "Cut": ("Снижение", "Төмендету"),
    "Hike": ("Повышение", "Көтеру"),
    "Logged forecast for the NBK decision on {d0}": ("Записанный прогноз решения НБК {d0}", "ҚРҰБ-ның {d0} шешіміне жазылған болжам"),
    "Ring of the logged forecast: the share of the ring of each colour is the probability of a cut, a hold and a hike; the values are written below.":
        ("Кольцо записанного прогноза: доля каждого цвета — вероятность снижения ставки, её сохранения без изменений и повышения; значения подписаны ниже.",
         "Жазылған болжам сақинасы: әр түстің сақинадағы үлесі — төмендету, өзгеріссіз қалдыру және көтеру ықтималдығы; мәндер төменде жазылған."),
    "{s0} Decrease {s1}": ("{s0} Снижение {s1}", "{s0} Төмендету {s1}"),
    "{s0} Hold {s1}": ("{s0} Без изменений[[Hold]] {s1}", "{s0} Өзгеріссіз {s1}"),
    "{s0} Increase {s1}": ("{s0} Повышение {s1}", "{s0} Көтеру {s1}"),
    "Scenario lab": ("Лаборатория сценариев", "Сценарийлер зертханасы"),
    "What-if on stated assumptions, not a forecast. The model is frozen.":
        ("Сценарий «что если» на заявленных допущениях, а не прогноз. Модель заморожена.",
         "Мәлімделген болжамдарға негізделген «егер» сценарийі, болжам емес. Модель бекітілген."),
    "Inflation: {s0}": ("Инфляция: {s0}", "Инфляция: {s0}"),
    "Exports: {s0}": ("Экспорт: {s0}", "Экспорт: {s0}"),
    "Imports: {s0}": ("Импорт: {s0}", "Импорт: {s0}"),
    "Corporate lending: {s0}": ("Кредитование бизнеса: {s0}", "Корпоративтік несиелеу: {s0}"),
    "Household lending: {s0}": ("Кредитование населения: {s0}", "Халықты несиелеу: {s0}"),
    "Consumption: {s0}": ("Потребление: {s0}", "Тұтыну: {s0}"),
    "Reset to the latest decision": ("Сбросить к последнему решению", "Соңғы шешімге қайтару"),
    "P(Decrease)": ("P(снижение)", "P(төмендету)"),
    "P(Hold)": ("P(без изменений)", "P(өзгеріссіз)"),
    "P(Increase)": ("P(повышение)", "P(көтеру)"),
    "Expected score": ("Ожидаемый индекс", "Күтілетін индекс"),
    "What-if": ("Что если", "Егер"),
    "Frozen forecast for {d0}": ("Зафиксированный прогноз на {d0}", "{d0} үшін бекітілген болжам"),
    # ------------------------------------------------------------------ home: step 6 limits
    "{s0} Look-ahead cannot be excluded: real publication lags are not documented.":
        ("{s0} Заглядывание вперёд[[look-ahead]] нельзя исключить: реальные задержки публикации не задокументированы.",
         "{s0} Алдын ала қарауды[[look-ahead]] жоққа шығаруға болмайды: нақты жариялау кідірістері құжатталмаған."),
    "Check the source data: an unusually large monthly change enters the latest score (for growth factors, through the {n0}-month growth rate) — export_history.csv {n1} (+{n2}% month on month), modified z = {n3}; import_history.csv {n4} (-{n5}% month on month), modified z = -{n6}. If the value is a data-entry or unit error, the latest score and its change are wrong. See Evidence → Stress tests → Raw-data anomaly screen. {s0}":
        ("Проверьте исходные данные: в последний индекс входит необычно большое месячное изменение (для факторов роста — через {n0}-месячный темп роста) — export_history.csv {n1} (+{n2} % к предыдущему месяцу), модифицированный z = {n3}; import_history.csv {n4} (-{n5} % к предыдущему месяцу), модифицированный z = -{n6}. Если значение — ошибка ввода или единиц, последний индекс и его изменение неверны. См. Доказательства → Стресс-тесты → Проверка аномалий в исходных данных. {s0}",
         "Бастапқы деректерді тексеріңіз: соңғы индекске әдеттен тыс үлкен айлық өзгеріс кіреді (өсу факторлары үшін — {n0} айлық өсу қарқыны арқылы) — export_history.csv {n1} (алдыңғы айға +{n2} %), модификацияланған z = {n3}; import_history.csv {n4} (алдыңғы айға -{n5} %), модификацияланған z = -{n6}. Егер мән енгізу немесе бірлік қатесі болса, соңғы индекс пен оның өзгерісі қате. Қараңыз: Дәлелдер → Стресс-тесттер → Бастапқы деректердегі ауытқуларды тексеру. {s0}"),
    "Raw-data anomaly screen": ("Проверка аномалий в исходных данных", "Бастапқы деректердегі ауытқуларды тексеру"),
    "Data as of the NBK decision of {n0} (factor data month {n1}). The probabilities are not recomputed for later meetings. The model is frozen; the forecast is refreshed when new data arrive.":
        ("Данные на решение НБК от {n0} (месяц данных факторов {n1}). Вероятности не пересчитываются для более поздних заседаний. Модель заморожена; прогноз обновляется, когда поступают новые данные.",
         "Деректер ҚРҰБ-ның {n0} шешіміне сай (фактор деректерінің айы {n1}). Кейінгі отырыстар үшін ықтималдықтар қайта есептелмейді. Модель бекітілген; жаңа деректер түскенде болжам жаңартылады."),
    "Look-ahead cannot be excluded: real publication lags are not documented (exports: {s0} of {s1} decisions; imports: {s2} of {s3}; consumption: {s4} of {s5}). Details: {s6}.":
        ("Заглядывание вперёд нельзя исключить: реальные задержки публикации не задокументированы (экспорт: {s0} из {s1} решений; импорт: {s2} из {s3}; потребление: {s4} из {s5}). Подробнее: {s6}.",
         "Алдын ала қарауды жоққа шығаруға болмайды: нақты жариялау кідірістері құжатталмаған (экспорт: {s1} шешімнің {s0}; импорт: {s3} шешімнің {s2}; тұтыну: {s5} шешімнің {s4}). Толығырақ: {s6}."),
    "Evidence → Limitations": ("Доказательства → Ограничения", "Дәлелдер → Шектеулер"),
    "Falsification": ("Фальсификация", "Фальсификация"),
    "{s0} LR test of equal slopes, {n0}–{n1} against {n2}+: p = {n3} (FAIL).":
        ("{s0} LR-тест равенства наклонов, {n0}–{n1} против {n2}+: p = {n3} (НЕ ПРОЙДЕН).",
         "{s0} Көлбеулердің теңдігін LR-тест, {n0}–{n1} мен {n2}+ салыстыру: p = {n3} (НЕ ПРОЙДЕН)."),
    "The parameters are unstable.": ("Параметры нестабильны.", "Параметрлер тұрақсыз."),
    "{s0} The holdout was partly seen in early runs, and there was no preregistration before the analysis (D15); only the forecasts in docs/forecast_log.csv are truly out of sample.":
        ("{s0} Отложенная выборка частично просматривалась в ранних прогонах, и до анализа не было предрегистрации (D15); по-настоящему вне выборки только прогнозы в docs/forecast_log.csv.",
         "{s0} Кейінге қалдырылған іріктеме ерте іске қосуларда ішінара көрілген, ал талдауға дейін алдын ала тіркеу болмаған (D15); тек docs/forecast_log.csv ішіндегі болжамдар ғана шын мәнінде іріктемеден тыс."),
    "The holdout is not untouched.": ("Отложенная выборка не нетронута.", "Кейінге қалдырылған іріктеме қол тимеген емес."),
    "{s0} Do not extend duration; the forecast was logged on {d0}, and the NBK decision on {d1} is the next outcome it will be scored against.":
        ("{s0} Не увеличивать дюрацию; прогноз записан {d0}, а решение НБК {d1} — следующий исход, по которому он будет оценён.",
         "{s0} Дюрацияны ұзартпаңыз; болжам {d0} жазылды, ал ҚРҰБ-ның {d1} шешімі — оны бағалайтын келесі нәтиже."),
    # ------------------------------------------------------------------ as-of view, forecasts, data, patterns
    "Decision date:": ("Дата решения:", "Шешім күні:"),
    "NBK decision (docs/forecast_log.csv)": ("Решение НБК (docs/forecast_log.csv)", "ҚРҰБ шешімі (docs/forecast_log.csv)"),
    "Filter by meeting, class or outcome": ("Фильтр по заседанию, классу или исходу", "Отырыс, класс немесе нәтиже бойынша сүзу"),
    "Series (ledger/forecast_ledger.csv)": ("Ряды (ledger/forecast_ledger.csv)", "Қатарлар (ledger/forecast_ledger.csv)"),
    "Filter by series, month or method": ("Фильтр по ряду, месяцу или методу", "Қатар, ай немесе әдіс бойынша сүзу"),
    "Data and provenance": ("Данные и происхождение", "Деректер және шығу тегі"),
    "Method decisions": ("Методические решения", "Әдістемелік шешімдер"),
    "STL window chosen by revisions of the last point": ("Окно STL выбрано по пересмотрам последней точки", "STL терезесі соңғы нүктенің қайта қаралуы бойынша таңдалды"),
    "Outliers (flagged, not removed)": ("Выбросы (отмечены, не удалены)", "Шығандылар (белгіленген, жойылмаған)"),
    # ------------------------------------------------------------------ corridor page
    "Russia, China, ECB: partner rates and the corridor": ("Россия, Китай, ЕЦБ: ставки партнёров и коридор", "Ресей, Қытай, ЕОБ: серіктестердің мөлшерлемелері және дәліз"),
    "Where Kazakhstan's exports go, {n0}": ("Куда идёт экспорт Казахстана, {n0}", "Қазақстан экспорты қайда барады, {n0}"),
    "Partner rates next to the NBK base rate": ("Ставки партнёров рядом с базовой ставкой НБК", "Серіктестердің мөлшерлемелері ҚРҰБ базалық мөлшерлемесімен қатар"),
    "Spread: NBK base rate minus each partner rate": ("Спред: базовая ставка НБК минус ставка каждого партнёра", "Спред: ҚРҰБ базалық мөлшерлемесі минус әр серіктестің мөлшерлемесі"),
    "The carry-trade mechanism": ("Механизм керри-трейд[[carry trade]]", "Керри-трейд[[carry trade]] механизмі"),
    "The corridor over time": ("Коридор во времени", "Дәліз уақыт бойынша"),
    "Scenario tool": ("Инструмент сценариев", "Сценарий құралы"),
    "What the model says": ("Что говорит модель", "Модель не дейді"),
    "NBK outcomes after partner rate changes": ("Решения НБК после изменений ставок партнёров", "Серіктес мөлшерлемелері өзгергеннен кейінгі ҚРҰБ шешімдері"),
    "Limitations": ("Ограничения", "Шектеулер"),
    "Italy, China and Russia take the largest named shares of Kazakhstan's {n0} exports":
        ("Италия, Китай и Россия получают наибольшие названные доли экспорта Казахстана за {n0} год",
         "Қазақстанның {n0} жылғы экспортындағы аталған ең үлкен үлестер Италия, Қытай және Ресейге тиесілі"),
    "Total exports {s0} million US dollars. Source: Bureau of National Statistics of the Agency for Strategic Planning and Reforms of the Republic of Kazakhstan (stat.gov.kz), primary source, \"Foreign trade turnover of the Republic of Kazakhstan (January-December {n0}): main export partner countries, percent of total exports, and total exports\", {s1}; published {n1} (date of publication stated in the release; the January-December {n2} figures are marked preliminary); retrieved {n3}.":
        ("Общий экспорт {s0} млн долларов США. Источник: Бюро национальной статистики Агентства по стратегическому планированию и реформам Республики Казахстан (stat.gov.kz), первичный источник, \"Foreign trade turnover of the Republic of Kazakhstan (January-December {n0}): main export partner countries, percent of total exports, and total exports\", {s1}; опубликовано {n1} (дата публикации указана в релизе; данные за январь–декабрь {n2} помечены как предварительные); получено {n3}.",
         "Жалпы экспорт {s0} млн АҚШ доллары. Дереккөз: Қазақстан Республикасы Стратегиялық жоспарлау және реформалар агенттігінің Ұлттық статистика бюросы (stat.gov.kz), бастапқы дереккөз, \"Foreign trade turnover of the Republic of Kazakhstan (January-December {n0}): main export partner countries, percent of total exports, and total exports\", {s1}; жарияланған күні {n1} (жариялау күні релизде көрсетілген; қаңтар–желтоқсан {n2} деректері алдын ала деп белгіленген); алынған күні {n3}."),
    "Partner rates next to the NBK base rate, {n0} to {n1}": ("Ставки партнёров рядом с базовой ставкой НБК, с {n0} по {n1}", "Серіктестердің мөлшерлемелері ҚРҰБ базалық мөлшерлемесімен қатар, {n0}–{n1}"),
    "{s0}NBK base rate": ("{s0}Базовая ставка НБК", "{s0}ҚРҰБ базалық мөлшерлемесі"),
    "{s0}Russia key rate": ("{s0}Ключевая ставка России", "{s0}Ресейдің негізгі мөлшерлемесі"),
    "{s0}China policy rate": ("{s0}Ставка политики Китая", "{s0}Қытайдың саясат мөлшерлемесі"),
    "{s0}ECB deposit rate": ("{s0}Депозитная ставка ЕЦБ", "{s0}ЕОБ депозиттік мөлшерлемесі"),
    "Nominal": ("Номинальная", "Номиналды"),
    "Real": ("Реальная", "Нақты"),
    "All months": ("Все месяцы", "Барлық айлар"),
    "Lines: NBK base rate and the Russia, China and ECB policy rates by month, percent.":
        ("Линии: базовая ставка НБК и ставки политики России, Китая и ЕЦБ по месяцам, в процентах.",
         "Сызықтар: ҚРҰБ базалық мөлшерлемесі және Ресей, Қытай мен ЕОБ саясат мөлшерлемелері ай бойынша, пайызбен."),
    "NBK base rate": ("Базовая ставка НБК", "ҚРҰБ базалық мөлшерлемесі"),
    "Russia key rate": ("Ключевая ставка России", "Ресейдің негізгі мөлшерлемесі"),
    "China policy rate": ("Ставка политики Китая", "Қытайдың саясат мөлшерлемесі"),
    "ECB deposit rate": ("Депозитная ставка ЕЦБ", "ЕОБ депозиттік мөлшерлемесі"),
    "Static view: all months, nominal. With JavaScript, hover, touch or use the arrow keys on the chart to read each month; the buttons switch series, nominal or real, and the date range.":
        ("Статичный вид: все месяцы, номинально. С JavaScript наведите курсор, коснитесь или используйте клавиши со стрелками на графике, чтобы прочитать каждый месяц; кнопки переключают ряды, номинальные или реальные значения и диапазон дат.",
         "Статикалық көрініс: барлық айлар, номиналды. JavaScript қосулы болса, әр айды оқу үшін графикке меңзерді апарыңыз, түртіңіз немесе бағыт пернелерін пайдаланыңыз; түймелер қатарларды, номиналды немесе нақты мәнді және күн аралығын ауыстырады."),
    "Real rate = nominal rate − year-on-year inflation, monthly (the calendar-day mean of the rate). ECB deposit rate: nominal only; no euro-area inflation is stored, so the real view leaves it out.":
        ("Реальная ставка = номинальная ставка − годовая инфляция, помесячно (среднее ставки по календарным дням). Депозитная ставка ЕЦБ: только номинальная; инфляция еврозоны не хранится, поэтому реальный вид её не показывает.",
         "Нақты мөлшерлеме = номиналды мөлшерлеме − жылдық инфляция, ай сайын (мөлшерлеменің күнтізбелік күндер бойынша орташасы). ЕОБ депозиттік мөлшерлемесі: тек номиналды; еуроаймақ инфляциясы сақталмаған, сондықтан нақты көріністе ол жоқ."),
    "Monthly calendar-day mean of each stored daily rate (Russia key rate: Bank of Russia (cbr.ru), stored to {n0}; China policy rate: BIS, Bank for International Settlements (aggregator; dataset Central bank policy rates WS_CBPOL, series D.CN), stored to {n1}; ECB deposit rate: European Central Bank (ECB Data Portal, dataset FM, series FM.D.U2.EUR.4F.KR.DFR.LEV), stored to {n2}); NBK base rate from data/raw/base_rate_history.csv. China's rate is a lending benchmark (LPR 1Y), see the limitations below.":
        ("Месячное среднее по календарным дням каждой сохранённой дневной ставки (ключевая ставка России: Банк России (cbr.ru), сохранено по {n0}; ставка политики Китая: БМР, Банк международных расчётов (агрегатор; набор данных “Central bank policy rates” WS_CBPOL, ряд D.CN), сохранено по {n1}; депозитная ставка ЕЦБ: Европейский центральный банк (“ECB Data Portal”, набор данных “FM”, ряд FM.D.U2.EUR.4F.KR.DFR.LEV), сохранено по {n2}); базовая ставка НБК из data/raw/base_rate_history.csv. Ставка Китая — кредитный ориентир (LPR 1Y), см. ограничения ниже.",
         "Сақталған әр күндік мөлшерлеменің күнтізбелік күндер бойынша айлық орташасы (Ресейдің негізгі мөлшерлемесі: Ресей Банкі (cbr.ru), {n0} дейін сақталған; Қытайдың саясат мөлшерлемесі: ХҚБ, Халықаралық есеп айырысу банкі (агрегатор; “Central bank policy rates” WS_CBPOL деректер жиыны, D.CN қатары), {n1} дейін сақталған; ЕОБ депозиттік мөлшерлемесі: Еуропалық орталық банк (“ECB Data Portal”, “FM” деректер жиыны, FM.D.U2.EUR.4F.KR.DFR.LEV қатары), {n2} дейін сақталған); ҚРҰБ базалық мөлшерлемесі data/raw/base_rate_history.csv ішінен. Қытайдың мөлшерлемесі — несиелік бағдар (LPR 1Y), төмендегі шектеулерді қараңыз."),
    "Data table: monthly values, newest first": ("Таблица данных: месячные значения, сначала новые", "Деректер кестесі: айлық мәндер, алдымен жаңалары"),
    "In {n0} the NBK base rate is above all three partner rates (nominal)":
        ("В {n0} базовая ставка НБК выше всех трёх ставок партнёров (номинально)",
         "{n0} ҚРҰБ базалық мөлшерлемесі серіктестердің үш мөлшерлемесінен де жоғары (номиналды)"),
    "{s0}NBK minus Russia": ("{s0}НБК минус Россия", "{s0}ҚРҰБ минус Ресей"),
    "{s0}NBK minus China": ("{s0}НБК минус Китай", "{s0}ҚРҰБ минус Қытай"),
    "{s0}NBK minus ECB": ("{s0}НБК минус ЕЦБ", "{s0}ҚРҰБ минус ЕОБ"),
    "Lines: NBK base rate minus the Russia, China and ECB rates by month, percentage points; dashed line at zero.":
        ("Линии: базовая ставка НБК минус ставки России, Китая и ЕЦБ по месяцам, в процентных пунктах; пунктир на нуле.",
         "Сызықтар: ҚРҰБ базалық мөлшерлемесі минус Ресей, Қытай және ЕОБ мөлшерлемелері ай бойынша, пайыздық тармақпен; үзік сызық нөлде."),
    "-{n0} pp": ("-{n0} п. п.", "-{n0} п.т."),
    "NBK minus Russia": ("НБК минус Россия", "ҚРҰБ минус Ресей"),
    "NBK minus China": ("НБК минус Китай", "ҚРҰБ минус Қытай"),
    "NBK minus ECB": ("НБК минус ЕЦБ", "ҚРҰБ минус ЕОБ"),
    "Real view: Kazakhstan real rate (NBK base rate − KZ inflation) minus the partner real rate; the ECB is nominal only. Above zero the NBK rate is the higher one.":
        ("Реальный вид: реальная ставка Казахстана (базовая ставка НБК − инфляция в КЗ) минус реальная ставка партнёра; ЕЦБ — только номинально. Выше нуля ставка НБК выше.",
         "Нақты көрініс: Қазақстанның нақты мөлшерлемесі (ҚРҰБ базалық мөлшерлемесі − ҚЗ инфляциясы) минус серіктестің нақты мөлшерлемесі; ЕОБ тек номиналды. Нөлден жоғары болса, ҚРҰБ мөлшерлемесі жоғары."),
    "Data table: monthly spreads, newest first": ("Таблица данных: месячные спреды, сначала новые", "Деректер кестесі: айлық спредтер, алдымен жаңалары"),
    "At the default premium and cap the NBK rate was below the corridor in {n0} of {n1} months, inside in {n2} and above in {n3}":
        ("При премии и потолке по умолчанию ставка НБК была ниже коридора в {n0} из {n1} месяцев, внутри — в {n2} и выше — в {n3}",
         "Әдепкі сыйлықақы мен жоғарғы шекте ҚРҰБ мөлшерлемесі {n1} айдың {n0} айында дәлізден төмен, {n2} айында ішінде және {n3} айында жоғары болды"),
    "Band: corridor lower and upper bound by month (KZ inflation plus the higher partner real rate plus the premium or the cap); line: NBK base rate.":
        ("Полоса: нижняя и верхняя граница коридора по месяцам (инфляция в КЗ плюс более высокая реальная ставка партнёра плюс премия или потолок); линия: базовая ставка НБК.",
         "Жолақ: дәліздің ай бойынша төменгі және жоғарғы шегі (ҚЗ инфляциясы қосу серіктестің жоғарырақ нақты мөлшерлемесі қосу сыйлықақы немесе жоғарғы шек); сызық: ҚРҰБ базалық мөлшерлемесі."),
    "Computed corridor, scenario (your premium and cap)": ("Рассчитанный коридор, сценарий (ваши премия и потолок)", "Есептелген дәліз, сценарий (сіздің сыйлықақыңыз бен жоғарғы шегіңіз)"),
    "Actual NBK base rate": ("Фактическая базовая ставка НБК", "ҚРҰБ-ның нақты базалық мөлшерлемесі"),
    "Static view: premium {n0} pp and cap {n1} pp (the defaults, user assumptions). With JavaScript the band follows the premium and cap sliders below.":
        ("Статичный вид: премия {n0} п. п. и потолок {n1} п. п. (значения по умолчанию, допущения пользователя). С JavaScript полоса следует за ползунками премии и потолка ниже.",
         "Статикалық көрініс: сыйлықақы {n0} п.т. және жоғарғы шек {n1} п.т. (әдепкі мәндер, пайдаланушы болжамдары). JavaScript қосулы болса, жолақ төмендегі сыйлықақы мен жоғарғы шек жүгірткілеріне ереді."),
    "What-if on stated assumptions, not a model estimate: monthly band = KZ inflation + the higher of the Russian and Chinese real rates + premium (lower) or + cap (upper), computed from the files in data/raw/ and data/raw/external/. The credit constraint is not identified, so the upper bound is the cap only.":
        ("Сценарий «что если» на заявленных допущениях, а не оценка модели: месячная полоса = инфляция в КЗ + большая из реальных ставок России и Китая + премия (нижняя граница) или + потолок (верхняя), рассчитано по файлам в data/raw/ и data/raw/external/. Кредитное ограничение не идентифицировано, поэтому верхняя граница — только потолок.",
         "Мәлімделген болжамдарға негізделген «егер» сценарийі, модельдік баға емес: айлық жолақ = ҚЗ инфляциясы + Ресей мен Қытайдың нақты мөлшерлемелерінің жоғарысы + сыйлықақы (төменгі шек) немесе + жоғарғы шек (жоғарғы), data/raw/ және data/raw/external/ ішіндегі файлдардан есептелген. Несиелік шектеу сәйкестендірілмеген, сондықтан жоғарғы шек тек белгіленген шекті мән."),
})
TEXT.update({
    "NBK rate, %: {s0}{s1}": ("Ставка НБК, %: {s0}{s1}", "ҚРҰБ мөлшерлемесі, %: {s0}{s1}"),
    "Russia real rate, % (data: month {n0}): {s0}{s1}": ("Реальная ставка России, % (данные: месяц {n0}): {s0}{s1}", "Ресейдің нақты мөлшерлемесі, % (деректер: {n0} айы): {s0}{s1}"),
    "China real rate, % (data: month {n0}): {s0}{s1}": ("Реальная ставка Китая, % (данные: месяц {n0}): {s0}{s1}", "Қытайдың нақты мөлшерлемесі, % (деректер: {n0} айы): {s0}{s1}"),
    "Kazakhstan inflation, % (stored {s0}% in {n0}): {s1}{s2}": ("Инфляция в Казахстане, % (сохранено {s0} % в {n0}): {s1}{s2}", "Қазақстандағы инфляция, % ({n0} сақталғаны {s0} %): {s1}{s2}"),
    "ECB deposit rate, % (stored {s0}% on {n0}; not part of the corridor definition): {s1}{s2}":
        ("Депозитная ставка ЕЦБ, % (сохранено {s0} % на {n0}; не входит в определение коридора): {s1}{s2}",
         "ЕОБ депозиттік мөлшерлемесі, % ({n0} сақталғаны {s0} %; дәліз анықтамасына кірмейді): {s1}{s2}"),
    "Risk premium, pp (your assumption): {s0}{s1}": ("Премия за риск, п. п. (ваше допущение): {s0}{s1}", "Тәуекел сыйлықақысы, п.т. (сіздің болжамыңыз): {s0}{s1}"),
    "Cap on the real differential, pp (your assumption): {s0}{s1}": ("Потолок реального дифференциала, п. п. (ваше допущение): {s0}{s1}", "Нақты айырманың жоғарғы шегі, п.т. (сіздің болжамыңыз): {s0}{s1}"),
    "Household lending is positive in {n0} of {n1} specifications and significant at {n2}% in {n3} of {n4}":
        ("Кредитование населения положительно в {n0} из {n1} спецификаций и значимо на уровне {n2} % в {n3} из {n4}",
         "Халықты несиелеу {n1} спецификацияның {n0} ішінде оң және {n4} ішінен {n3} спецификацияда {n2} % деңгейінде маңызды"),
    "+ Russia key rate": ("+ ставка России", "+ Ресей мөлшерлемесі"),
    "+ China policy rate": ("+ ставка Китая", "+ Қытай мөлшерлемесі"),
    "+ ECB deposit rate": ("+ ставка ЕЦБ", "+ ЕОБ мөлшерлемесі"),
    "+ all three": ("+ все три", "+ үшеуі де"),
    "Dots with whiskers: household lending coefficient in the frozen model and in each model with added foreign policy rates.":
        ("Точки с усами: коэффициент кредитования населения в замороженной модели и в каждой модели с добавленными иностранными ставками политики.",
         "Мұрты бар нүктелер: бекітілген модельдегі және шетелдік саясат мөлшерлемелері қосылған әр модельдегі халықты несиелеу коэффициенті."),
    "Frozen model": ("Модель заморожена", "Бекітілген модель"),
    "Frozen model: +{n0}": ("Замороженная модель: +{n0}", "Бекітілген модель: +{n0}"),
    "+ Russia key rate: +{n0}": ("+ ставка России: +{n0}", "+ Ресей мөлшерлемесі: +{n0}"),
    "+ China policy rate: +{n0}": ("+ ставка Китая: +{n0}", "+ Қытай мөлшерлемесі: +{n0}"),
    "+ ECB deposit rate: +{n0}": ("+ ставка ЕЦБ: +{n0}", "+ ЕОБ мөлшерлемесі: +{n0}"),
    "+ all three: +{n0}": ("+ все три: +{n0}", "+ үшеуі де: +{n0}"),
    "White's heteroskedasticity-consistent standard errors, which do not assume equal error variance.":
        ("Стандартные ошибки Уайта, состоятельные при гетероскедастичности; они не предполагают равной дисперсии ошибок.",
         "Уайттың гетероскедастылыққа төзімді стандартты қателері; олар қателер дисперсиясы тең деп болжамайды."),
    "Exploratory, after the holdout was seen. Whiskers: estimate ± {n0} × HC0 standard error, drawn from the stored values. With JavaScript, the chart shows the frozen model and the extended model you pick.":
        ("Разведочный анализ, после просмотра отложенной выборки. Усы: оценка ± {n0} × стандартная ошибка HC0, по сохранённым значениям. С JavaScript график показывает замороженную модель и выбранную вами расширенную модель.",
         "Барлау талдауы, кейінге қалдырылған іріктеме көрілгеннен кейін. Мұрттар: баға ± {n0} × HC0 стандартты қатесі, сақталған мәндерден салынған. JavaScript қосулы болса, график бекітілген модельді және сіз таңдаған кеңейтілген модельді көрсетеді."),
    "On the holdout only the frozen model meets the pre-specified criterion (RMSE ratio below {n0})":
        ("На отложенной выборке только замороженная модель удовлетворяет заранее заданному критерию (отношение RMSE ниже {n0})",
         "Кейінге қалдырылған іріктемеде тек бекітілген модель алдын ала белгіленген критерийге сай келеді (RMSE қатынасы {n0} төмен)"),
    "Bars: holdout RMSE ratio to Always Hold for the frozen model and each model with added partner rates; line at {n0}.":
        ("Столбцы: отношение RMSE на отложенной выборке к «Всегда без изменений» для замороженной модели и каждой модели с добавленными ставками партнёров; линия на {n0}.",
         "Бағандар: бекітілген модель және серіктес мөлшерлемелері қосылған әр модель үшін кейінге қалдырылған іріктемедегі RMSE-нің «Әрқашан өзгеріссіз» моделіне қатынасы; сызық {n0} деңгейінде."),
    "Frozen model: {n0}": ("Замороженная модель: {n0}", "Бекітілген модель: {n0}"),
    "{n0}, meets the criterion": ("{n0}, удовлетворяет критерию", "{n0}, критерийге сай"),
    "+ Russia key rate: {n0}": ("+ ставка России: {n0}", "+ Ресей мөлшерлемесі: {n0}"),
    "{n0}, does not meet it": ("{n0}, не удовлетворяет", "{n0}, сай емес"),
    "+ China policy rate: {n0}": ("+ ставка Китая: {n0}", "+ Қытай мөлшерлемесі: {n0}"),
    "+ ECB deposit rate: {n0}": ("+ ставка ЕЦБ: {n0}", "+ ЕОБ мөлшерлемесі: {n0}"),
    "+ all three: {n0}": ("+ все три: {n0}", "+ үшеуі де: {n0}"),
    "{n0} = Always Hold": ("{n0} = «Всегда без изменений»", "{n0} = «Әрқашан өзгеріссіз»"),
    "Move one partner rate: exploratory, not used for the forecast": ("Сдвиньте одну ставку партнёра: разведочно, не используется для прогноза", "Бір серіктес мөлшерлемесін жылжытыңыз: барлау үшін, болжамда қолданылмайды"),
    "Russia": ("Россия", "Ресей"),
    "China": ("Китай", "Қытай"),
    "ECB": ("ЕЦБ", "ЕОБ"),
    "This rate alone": ("Только эта ставка", "Тек осы мөлшерлеме"),
    "All three rates": ("Все три ставки", "Үш мөлшерлеменің бәрі"),
    "+{n0} point": ("+{n0} пункт", "+{n0} тармақ"),
    "−{n0} point": ("−{n0} пункт", "−{n0} тармақ"),
    "Score change -{n0} with its {n1}% interval from -{n2} to -{n3}; the vertical mark is zero.":
        ("Изменение индекса -{n0} с {n1}-процентным интервалом от -{n2} до -{n3}; вертикальная отметка — ноль.", "Индекс өзгерісі -{n0}, оның {n1} % интервалы -{n2} бастап -{n3} дейін; тік белгі — нөл."),
    "Score change +{n0} with its {n1}% interval from +{n2} to +{n3}; the vertical mark is zero.":
        ("Изменение индекса +{n0} с {n1}-процентным интервалом от +{n2} до +{n3}; вертикальная отметка — ноль.", "Индекс өзгерісі +{n0}, оның {n1} % интервалы +{n2} бастап +{n3} дейін; тік белгі — нөл."),
    "Score change -{n0} with its {n1}% interval from -{n2} to +{n3}; the vertical mark is zero.":
        ("Изменение индекса -{n0} с {n1}-процентным интервалом от -{n2} до +{n3}; вертикальная отметка — ноль.", "Индекс өзгерісі -{n0}, оның {n1} % интервалы -{n2} бастап +{n3} дейін; тік белгі — нөл."),
    "Score change +{n0} with its {n1}% interval from -{n2} to +{n3}; the vertical mark is zero.":
        ("Изменение индекса +{n0} с {n1}-процентным интервалом от -{n2} до +{n3}; вертикальная отметка — ноль.", "Индекс өзгерісі +{n0}, оның {n1} % интервалы -{n2} бастап +{n3} дейін; тік белгі — нөл."),
    "NBK base rate {s0}% and the partner rate changes in the period": ("Базовая ставка НБК {s0} % и изменения ставок партнёров за период", "ҚРҰБ базалық мөлшерлемесі {s0} % және кезеңдегі серіктес мөлшерлемелерінің өзгерістері"),
    "Orbit diagram: the NBK base rate at the centre and the Russia key rate, China policy rate, ECB deposit rate on orbits; the area of each partner's circle is proportional to its number of rate changes in the period.":
        ("Орбитальная диаграмма: базовая ставка НБК в центре, а ключевая ставка России, ставка политики Китая и депозитная ставка ЕЦБ — на орбитах; площадь круга каждого партнёра пропорциональна числу изменений его ставки за период.",
         "Орбиталық диаграмма: ортада ҚРҰБ базалық мөлшерлемесі, орбиталарда Ресейдің негізгі мөлшерлемесі, Қытайдың саясат мөлшерлемесі және ЕОБ депозиттік мөлшерлемесі; әр серіктес шеңберінің ауданы оның кезеңдегі мөлшерлеме өзгерістерінің санына пропорционал."),
    "NBK": ("НБК", "ҚРҰБ"),
    "{n0} changes of the Russia key rate in the period ({n1} rises, {n2} cuts)":
        ("{n0} изменений ключевой ставки России за период ({n1} повышений, {n2} снижений)", "Кезеңде Ресейдің негізгі мөлшерлемесі {n0} рет өзгерді ({n1} көтеру, {n2} төмендету)"),
    "{n0} changes of the China policy rate in the period ({n1} rises, {n2} cuts)":
        ("{n0} изменений ставки политики Китая за период ({n1} повышений, {n2} снижений)", "Кезеңде Қытайдың саясат мөлшерлемесі {n0} рет өзгерді ({n1} көтеру, {n2} төмендету)"),
    "{n0} changes of the ECB deposit rate in the period ({n1} rises, {n2} cuts)":
        ("{n0} изменений депозитной ставки ЕЦБ за период ({n1} повышений, {n2} снижений)", "Кезеңде ЕОБ депозиттік мөлшерлемесі {n0} рет өзгерді ({n1} көтеру, {n2} төмендету)"),
    "The area of each circle is proportional to the number of rate changes in the period. Hover, focus or the header button stops the motion; each circle links to its table below.":
        ("Площадь каждого круга пропорциональна числу изменений ставки за период. Наведение, фокус или кнопка в шапке останавливают движение; каждый круг ведёт к своей таблице ниже.",
         "Әр шеңбердің ауданы кезеңдегі мөлшерлеме өзгерістерінің санына пропорционал. Меңзерді апару, фокус немесе тақырыптағы түйме қозғалысты тоқтатады; әр шеңбер төмендегі өз кестесіне апарады."),
    "Partner rate": ("Ставка партнёра", "Серіктес мөлшерлемесі"),
    "Changes in the period": ("Изменений за период", "Кезеңдегі өзгерістер"),
    "Rises": ("Повышения", "Көтерулер"),
    "Cuts": ("Снижения", "Төмендетулер"),
    "Cautions": ("Предостережения", "Ескертулер"),
    "{s0} {s1} China's rate is a lending benchmark": ("{s0} {s1} Ставка Китая — кредитный ориентир", "{s0} {s1} Қытайдың мөлшерлемесі — несиелік бағдар"),
    "Caution:": ("Предостережение:", "Ескерту:"),
    "{s0} {s1} The tenge regression is an in-sample association": ("{s0} {s1} Регрессия по тенге — связь внутри выборки", "{s0} {s1} Теңге регрессиясы — іріктеме ішіндегі байланыс"),
    "{s0} {s1} Credit constraint not identified": ("{s0} {s1} Кредитное ограничение не идентифицировано", "{s0} {s1} Несиелік шектеу сәйкестендірілмеген"),
    "{s0} {s1} The omitted-variable check came after the holdout was seen": ("{s0} {s1} Проверка пропущенных переменных проведена после просмотра отложенной выборки", "{s0} {s1} Өткізіп алынған айнымалыларды тексеру кейінге қалдырылған іріктеме көрілгеннен кейін жүргізілді"),
    "{s0} {s1} Event counts are descriptive": ("{s0} {s1} Подсчёты событий описательные", "{s0} {s1} Оқиғалар саны сипаттамалық"),
    "Notes": ("Примечания", "Ескертпелер"),
    "{s0} {s1} ECB rate: nominal only": ("{s0} {s1} Ставка ЕЦБ: только номинальная", "{s0} {s1} ЕОБ мөлшерлемесі: тек номиналды"),
    "Note:": ("Примечание:", "Ескертпе:"),
    "{s0} {s1} Trade shares: named partners only": ("{s0} {s1} Торговые доли: только названные партнёры", "{s0} {s1} Сауда үлестері: тек аталған серіктестер"),
    # ------------------------------------------------------------------ evidence page
    "Holdout comparison": ("Сравнение на отложенной выборке", "Кейінге қалдырылған іріктемедегі салыстыру"),
    "Factor effects": ("Эффекты факторов", "Фактор әсерлері"),
    "Diagnostics": ("Диагностика", "Диагностика"),
    "Robustness specifications": ("Спецификации устойчивости", "Тұрақтылық спецификациялары"),
    "Omitted-variable check": ("Проверка пропущенных переменных", "Өткізіп алынған айнымалыларды тексеру"),
    "Per-class holdout metrics": ("Метрики по классам на отложенной выборке", "Кейінге қалдырылған іріктемедегі класс бойынша метрикалар"),
    "Power: minimum detectable effects": ("Мощность: минимальные обнаружимые эффекты", "Қуат: анықталатын ең кіші әсерлер"),
    "Stress tests (exploratory)": ("Стресс-тесты (разведочные)", "Стресс-тесттер (барлау)"),
    "History": ("История", "Тарих"),
    "A regression for ordered outcomes (cut, hold, hike) that gives a probability for each outcome.":
        ("Регрессия для упорядоченных исходов (снижение, без изменений, повышение), которая даёт вероятность каждого исхода.",
         "Реттелген нәтижелерге (төмендету, өзгеріссіз, көтеру) арналған, әр нәтиженің ықтималдығын беретін регрессия."),
    "On holdout RPS the frozen model barely differs from class frequencies (lower is better)":
        ("По RPS на отложенной выборке замороженная модель почти не отличается от частот классов (меньше — лучше)",
         "Кейінге қалдырылған іріктемедегі RPS бойынша бекітілген модель класс жиіліктерінен әрең ерекшеленеді (неғұрлым аз болса, соғұрлым жақсы)"),
    "Bars: ranked probability score on the holdout for the frozen model, class frequencies and Always Hold.":
        ("Столбцы: ранжированная вероятностная оценка на отложенной выборке для замороженной модели, частот классов и «Всегда без изменений».",
         "Бағандар: кейінге қалдырылған іріктемедегі бекітілген модельдің, класс жиіліктерінің және «Әрқашан өзгеріссіз» моделінің рангтік ықтималдық бағасы."),
    "Class frequencies": ("Частоты классов", "Класс жиіліктері"),
    "Class frequencies: {n0}": ("Частоты классов: {n0}", "Класс жиіліктері: {n0}"),
    "Always Hold: {n0}": ("«Всегда без изменений»: {n0}", "«Әрқашан өзгеріссіз»: {n0}"),
    "RMSE ratio and Diebold–Mariano test": ("Отношение RMSE и тест Диболда–Мариано", "RMSE қатынасы және Диболд–Мариано тесті"),
    "Ranked probability score: squared error of the cumulative class probabilities; lower is better.":
        ("Ранжированная вероятностная оценка: квадратичная ошибка накопленных вероятностей классов; меньше — лучше.",
         "Рангтік ықтималдық бағасы: жинақталған класс ықтималдықтарының квадраттық қатесі; неғұрлым аз болса, соғұрлым жақсы."),
    "{n0} of {n1} factors are significant after Holm (household lending); the largest estimate in absolute value is household lending":
        ("{n0} из {n1} факторов значимы после поправки Холма (кредитование населения); наибольшая по модулю оценка — кредитование населения",
         "Холм түзетуінен кейін {n1} фактордың {n0} маңызды (халықты несиелеу); абсолюттік шамасы бойынша ең үлкен баға — халықты несиелеу"),
    "Model order": ("Порядок модели", "Модельдегі рет"),
    "Sort by size": ("Сортировать по величине", "Шамасы бойынша сұрыптау"),
    "Sort by name": ("Сортировать по названию", "Атауы бойынша сұрыптау"),
    "Horizontal bars: estimated coefficient of each factor in the frozen ordered logit, with whiskers of plus and minus {n0} HC0 standard errors; bars to the right push towards a hike.":
        ("Горизонтальные столбцы: оценённый коэффициент каждого фактора в замороженной упорядоченной логит-модели, с усами плюс-минус {n0} стандартные ошибки HC0; столбцы вправо толкают к повышению.",
         "Көлденең бағандар: бекітілген реттелген логит модельдегі әр фактордың бағаланған коэффициенті, плюс-минус {n0} HC0 стандартты қате мұрттарымен; оңға қарай бағандар көтеруге итереді."),
    "Inflation: +{n0}": ("Инфляция: +{n0}", "Инфляция: +{n0}"),
    "Exports: +{n0}": ("Экспорт: +{n0}", "Экспорт: +{n0}"),
    "Household lending: +{n0} (significant after Holm)": ("Кредитование населения: +{n0} (значимо после поправки Холма)", "Халықты несиелеу: +{n0} (Холм түзетуінен кейін маңызды)"),
    "Whiskers: estimate ± {n0} × {s0} standard error, drawn from the stored values (the interval itself is not stored). Coefficients are per unit of each factor, so their sizes are not comparable across factors with different units. Click a bar for its source.":
        ("Усы: оценка ± {n0} × стандартная ошибка {s0}, по сохранённым значениям (сам интервал не хранится). Коэффициенты даны на единицу каждого фактора, поэтому их величины несравнимы между факторами с разными единицами. Нажмите на столбец, чтобы увидеть его источник.",
         "Мұрттар: баға ± {n0} × {s0} стандартты қатесі, сақталған мәндерден салынған (интервалдың өзі сақталмаған). Коэффициенттер әр фактордың бір бірлігіне берілген, сондықтан бірліктері әртүрлі факторлар арасында олардың шамасын салыстыруға болмайды. Дереккөзін көру үшін бағанды басыңыз."),
    "HC0{s0}": ("HC0{s0}", "HC0{s0}"),
    "Full results stored in artifact": ("Полные результаты, сохранённые в артефакте", "Артефактта сақталған толық нәтижелер"),
    "Robustness coefficients by specification": ("Коэффициенты устойчивости по спецификациям", "Спецификациялар бойынша тұрақтылық коэффициенттері"),
    "Main-model coefficients": ("Коэффициенты основной модели", "Негізгі модель коэффициенттері"),
    "Robust (HC0) covariance": ("Робастная (HC0) ковариация", "Төзімді (HC0) ковариация"),
    "Expanding-window coefficients": ("Коэффициенты на расширяющемся окне", "Кеңейетін терезедегі коэффициенттер"),
    "All unit-root checks": ("Все проверки на единичный корень", "Бірлік түбірге барлық тексерулер"),
    "Structural-break checks": ("Проверки структурных сдвигов", "Құрылымдық үзілістерді тексеру"),
    "Economic size from artifact": ("Экономический размер эффекта из артефакта", "Артефакттағы экономикалық шама"),
    "Six coefficients with each control (estimate, HC0 p-value)": ("Шесть коэффициентов с каждым контролем (оценка, p-значение HC0)", "Әр бақылау айнымалысымен алты коэффициент (баға, HC0 p-мәні)"),
    "Are the added rates significant?": ("Значимы ли добавленные ставки?", "Қосылған мөлшерлемелер маңызды ма?"),
    "VIF with all three controls": ("VIF со всеми тремя контролями", "Үш бақылау айнымалысымен VIF"),
    "Holdout RMSE ratio to Always Hold: {n0} of {n1} extended models are at {n2} or above, {n3} of {n4} are below the frozen model (lower is better)":
        ("Отношение RMSE на отложенной выборке к «Всегда без изменений»: {n0} из {n1} расширенных моделей на уровне {n2} или выше, {n3} из {n4} ниже замороженной модели (меньше — лучше)",
         "Кейінге қалдырылған іріктемедегі RMSE-нің «Әрқашан өзгеріссіз» моделіне қатынасы: {n1} кеңейтілген модельдің {n0} {n2} немесе одан жоғары, {n4} ішінен {n3} бекітілген модельден төмен (неғұрлым аз болса, соғұрлым жақсы)"),
    "Bars: holdout RMSE ratio to Always Hold for the frozen model and each extended model.":
        ("Столбцы: отношение RMSE на отложенной выборке к «Всегда без изменений» для замороженной модели и каждой расширенной модели.",
         "Бағандар: бекітілген модель және әр кеңейтілген модель үшін кейінге қалдырылған іріктемедегі RMSE-нің «Әрқашан өзгеріссіз» моделіне қатынасы."),
    "Cross-check: change of the base rate in percentage points (OLS, HC1)": ("Перекрёстная проверка: изменение базовой ставки в процентных пунктах (МНК[[OLS]], HC1)", "Қиылысқан тексеру: базалық мөлшерлеменің пайыздық тармақпен өзгерісі (ЕКӘ[[OLS]], HC1)"),
    "By argmax the frozen model picks {n0} of the {n1} cuts and hikes; class frequencies and Always Hold pick none":
        ("По argmax замороженная модель угадывает {n0} из {n1} снижений и повышений; частоты классов и «Всегда без изменений» — ни одного",
         "argmax бойынша бекітілген модель {n1} төмендету мен көтерудің {n0} табады; класс жиіліктері мен «Әрқашан өзгеріссіз» ешқайсысын таппайды"),
    "Bars: recall per class (share of the decisions of each class whose highest-probability forecast is that class) for the frozen model, class frequencies and Always Hold.":
        ("Столбцы: полнота[[recall]] по классам (доля решений каждого класса, для которых прогноз с наибольшей вероятностью — этот класс) для замороженной модели, частот классов и «Всегда без изменений».",
         "Бағандар: класс бойынша толықтық[[recall]] (ең жоғары ықтималдықты болжамы сол класс болған шешімдердің әр класстағы үлесі) — бекітілген модель, класс жиіліктері және «Әрқашан өзгеріссіз» үшін."),
    "Decrease: Frozen model": ("Снижение: замороженная модель", "Төмендету: бекітілген модель"),
    "Decrease: Frozen model: {n0}": ("Снижение: замороженная модель: {n0}", "Төмендету: бекітілген модель: {n0}"),
    "Decrease: Class frequencies": ("Снижение: частоты классов", "Төмендету: класс жиіліктері"),
    "Decrease: Class frequencies: {n0}": ("Снижение: частоты классов: {n0}", "Төмендету: класс жиіліктері: {n0}"),
    "Decrease: Always Hold": ("Снижение: «Всегда без изменений»", "Төмендету: «Әрқашан өзгеріссіз»"),
    "Decrease: Always Hold: {n0}": ("Снижение: «Всегда без изменений»: {n0}", "Төмендету: «Әрқашан өзгеріссіз»: {n0}"),
    "Hold: Frozen model": ("Без изменений: замороженная модель", "Өзгеріссіз: бекітілген модель"),
    "Hold: Frozen model: {n0}": ("Без изменений: замороженная модель: {n0}", "Өзгеріссіз: бекітілген модель: {n0}"),
    "Hold: Class frequencies": ("Без изменений: частоты классов", "Өзгеріссіз: класс жиіліктері"),
    "Hold: Class frequencies: {n0}": ("Без изменений: частоты классов: {n0}", "Өзгеріссіз: класс жиіліктері: {n0}"),
    "Hold: Always Hold": ("Без изменений: «Всегда без изменений»", "Өзгеріссіз: «Әрқашан өзгеріссіз»"),
    "Hold: Always Hold: {n0}": ("Без изменений: «Всегда без изменений»: {n0}", "Өзгеріссіз: «Әрқашан өзгеріссіз»: {n0}"),
    "Increase: Frozen model": ("Повышение: замороженная модель", "Көтеру: бекітілген модель"),
    "Increase: Frozen model: {n0}": ("Повышение: замороженная модель: {n0}", "Көтеру: бекітілген модель: {n0}"),
    "Increase: Class frequencies": ("Повышение: частоты классов", "Көтеру: класс жиіліктері"),
    "Increase: Class frequencies: {n0}": ("Повышение: частоты классов: {n0}", "Көтеру: класс жиіліктері: {n0}"),
    "Increase: Always Hold": ("Повышение: «Всегда без изменений»", "Көтеру: «Әрқашан өзгеріссіз»"),
    "Increase: Always Hold: {n0}": ("Повышение: «Всегда без изменений»: {n0}", "Көтеру: «Әрқашан өзгеріссіз»: {n0}"),
    "Evaluation design": ("Схема оценки", "Бағалау схемасы"),
    "Rolling origin inside the estimation sample (fair comparison)": ("Скользящее начало внутри выборки оценивания (честное сравнение)", "Бағалау іріктемесі ішіндегі жылжымалы бастау (әділ салыстыру)"),
    "Holdout, fit once (main protocol, non-confirmatory)": ("Отложенная выборка, одна подгонка (основной протокол, неподтверждающий)", "Кейінге қалдырылған іріктеме, бір рет бағалау (негізгі хаттама, растаушы емес)"),
    "Holdout, refit before each decision (non-confirmatory)": ("Отложенная выборка, переподгонка перед каждым решением (неподтверждающая)", "Кейінге қалдырылған іріктеме, әр шешім алдында қайта бағалау (растаушы емес)"),
    "Next-meeting probabilities under each specification": ("Вероятности следующего заседания при каждой спецификации", "Әр спецификация бойынша келесі отырыстың ықтималдықтары"),
    "Raw-data anomaly screen ({n0} flagged months)": ("Проверка аномалий в исходных данных (отмечено месяцев: {n0})", "Бастапқы деректердегі ауытқуларды тексеру ({n0} белгіленген ай)"),
    "The NBK held the rate at {n0} of {n1} decisions; the base rate ranged from {n2}% to {n3}%, highest from {n4}":
        ("НБК оставлял ставку без изменений в {n0} из {n1} решений; базовая ставка менялась от {n2} % до {n3} %, максимум — с {n4}",
         "ҚРҰБ {n1} шешімнің {n0} шешімінде мөлшерлемені өзгертпеді; базалық мөлшерлеме {n2} % мен {n3} % аралығында болды, ең жоғарысы — {n4} бастап"),
    "Step line: NBK base rate after each decision, percent.": ("Ступенчатая линия: базовая ставка НБК после каждого решения, в процентах.", "Сатылы сызық: әр шешімнен кейінгі ҚРҰБ базалық мөлшерлемесі, пайызбен."),
    "Step line: direction of each NBK decision (−{n0} decrease, {n1} hold, +{n2} increase).": ("Ступенчатая линия: направление каждого решения НБК (−{n0} — снижение, {n1} — без изменений, +{n2} — повышение).", "Сатылы сызық: ҚРҰБ-ның әр шешімінің бағыты (−{n0} төмендету, {n1} өзгеріссіз, +{n2} көтеру)."),
    "Decrease (-{n0})": ("Снижение (-{n0})", "Төмендету (-{n0})"),
    "Hold ({n0})": ("Без изменений ({n0})", "Өзгеріссіз ({n0})"),
    "Increase (+{n0})": ("Повышение (+{n0})", "Көтеру (+{n0})"),
    # ------------------------------------------------------------------ methods page
    "From data to a scored forecast": ("От данных к оценённому прогнозу", "Деректерден бағаланған болжамға дейін"),
    "Statuses awaiting a person": ("Статусы, ожидающие человека", "Адамды күтіп тұрған мәртебелер"),
    "Interactive version (Render)": ("Интерактивная версия (Render)", "Интерактивті нұсқа (Render)"),
    "What the static page does differently": ("Чем отличается статичная страница", "Статикалық беттің айырмашылығы"),
    "Related work": ("Связанные работы", "Байланысты жұмыстар"),
    "NBK-stated drivers vs our model": ("Факторы, названные НБК, и наша модель", "ҚРҰБ атаған факторлар және біздің модель"),
    "Per-class holdout metrics: definitions": ("Метрики по классам на отложенной выборке: определения", "Кейінге қалдырылған іріктемедегі класс бойынша метрикалар: анықтамалар"),
    "Limits": ("Ограничения", "Шектеулер"),
    "Model": ("Модель", "Модель"),
    "Evidence ledger": ("Реестр доказательств", "Дәлелдер тізілімі"),
    "Reality Check": ("Проверка реальностью", "Шындықпен тексеру"),
    "Ring of the pipeline stages in their order: Data, Model, Evidence ledger, Forecast log, Reality Check; each stage links to its text below.":
        ("Кольцо этапов конвейера по порядку: Данные, Модель, Реестр доказательств, Журнал прогнозов, Проверка реальностью; каждый этап ведёт к своему тексту ниже.",
         "Конвейер кезеңдерінің ретімен сақинасы: Деректер, Модель, Дәлелдер тізілімі, Болжамдар журналы, Шындықпен тексеру; әр кезең төмендегі өз мәтініне апарады."),
    "{n0}. Data": ("{n0}. Данные", "{n0}. Деректер"),
    "{n0}. Model": ("{n0}. Модель", "{n0}. Модель"),
    "{n0}. Evidence ledger": ("{n0}. Реестр доказательств", "{n0}. Дәлелдер тізілімі"),
    "{n0}. Forecast log": ("{n0}. Журнал прогнозов", "{n0}. Болжамдар журналы"),
    "{n0}. Reality Check": ("{n0}. Проверка реальностью", "{n0}. Шындықпен тексеру"),
    # Two-line node labels of the pipeline ring: each line is translated on its own, in the English word order.
    "ledger": ("(реестр)", "тізілімі"),
    "Forecast": ("Журнал", "Болжамдар"),
    "log": ("прогнозов", "журналы"),
    "Reality": ("Проверка", "Шындықпен"),
    "Check": ("реальностью", "тексеру"),
    "The evidence ledger: one CSV row per number on the site, with its source, script and test.":
        ("Реестр доказательств: одна строка CSV на каждое число на сайте, с его источником, скриптом и тестом.",
         "Дәлелдер тізілімі: сайттағы әр санға бір CSV жолы, оның дереккөзімен, скриптімен және тестімен."),
    "Units of the model factors": ("Единицы факторов модели", "Модель факторларының бірліктері"),
    "{s0} {s1} The parameters are unstable": ("{s0} {s1} Параметры нестабильны", "{s0} {s1} Параметрлер тұрақсыз"),
    "{s0} {s1} The holdout is not untouched": ("{s0} {s1} Отложенная выборка не нетронута", "{s0} {s1} Кейінге қалдырылған іріктеме қол тимеген емес"),
    "{s0} {s1} Publication lags are not verified": ("{s0} {s1} Задержки публикации не проверены", "{s0} {s1} Жариялау кідірістері тексерілмеген"),
    "{s0} {s1} Where the frozen model fails": ("{s0} {s1} Где замороженная модель ошибается", "{s0} {s1} Бекітілген модель қай жерде қателеседі"),
    "{s0} {s1} Factors the NBK names but the model does not contain": ("{s0} {s1} Факторы, которые называет НБК, но которых нет в модели", "{s0} {s1} ҚРҰБ атайтын, бірақ модельде жоқ факторлар"),
    "{s0} {s1} Look-ahead in the factor dates": ("{s0} {s1} Заглядывание вперёд в датах факторов", "{s0} {s1} Фактор күндеріндегі алдын ала қарау"),
    "{s0} {s1} The model cannot be told apart from Always Hold": ("{s0} {s1} Модель невозможно отличить от «Всегда без изменений»", "{s0} {s1} Модельді «Әрқашан өзгеріссіз» моделінен ажырату мүмкін емес"),
    "{s0} {s1} Comparison with class frequencies (RPS, supplementary measure)": ("{s0} {s1} Сравнение с частотами классов (RPS, дополнительная мера)", "{s0} {s1} Класс жиіліктерімен салыстыру (RPS, қосымша өлшем)"),
    "{s0} {s1} A named past failure": ("{s0} {s1} Названная прошлая неудача", "{s0} {s1} Аталған өткен сәтсіздік"),
    "Decision memo (Gate {n0})": ("Записка о решении (этап {n0})", "Шешім туралы жазба ({n0}-кезең)"),
    "Usefulness Test": ("Тест полезности", "Пайдалылық тесті"),
    "Threshold from the loss function": ("Порог из функции потерь", "Шығын функциясынан шыққан шек"),
    "Sensitivity of the threshold to the loss ratio": ("Чувствительность порога к соотношению потерь", "Шектің шығын қатынасына сезімталдығы"),
    "Forecast evaluation by losses (holdout {n0} – {n1}, {n2} decisions)": ("Оценка прогноза по потерям (отложенная выборка {n0} – {n1}, решений: {n2})", "Болжамды шығындар бойынша бағалау (кейінге қалдырылған іріктеме {n0} – {n1}, {n2} шешім)"),
})

TEXT.update({  # D68: the track record of the forecast log
    "Track record": ("История прогнозов", "Болжамдар тарихы"),
})

# D67: the long date of the round cards ("FRIDAY, 22 JANUARY 2027", src/site_dashboard.py::long_date and longDate in app.js) for
# every weekday and month, so that a new round date never needs a new entry. The month names are those of UI["months"].
_WEEKDAYS = {"MONDAY": ("ПОНЕДЕЛЬНИК", "ДҮЙСЕНБІ"), "TUESDAY": ("ВТОРНИК", "СЕЙСЕНБІ"),
             "WEDNESDAY": ("СРЕДА", "СӘРСЕНБІ"), "THURSDAY": ("ЧЕТВЕРГ", "БЕЙСЕНБІ"),
             "FRIDAY": ("ПЯТНИЦА", "ЖҰМА"), "SATURDAY": ("СУББОТА", "СЕНБІ"),
             "SUNDAY": ("ВОСКРЕСЕНЬЕ", "ЖЕКСЕНБІ")}
_MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
              "December"]
_MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
_MONTHS_KK = ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"]
TEXT.update({
    f"{day}, {{n0}} {en.upper()} {{n1}}": (f"{ru_day}, {{n0}} {ru.upper()} {{n1}}", f"{{n1}} ЖЫЛҒЫ {{n0}} {kk.upper()}, {kk_day}")
    for day, (ru_day, kk_day) in _WEEKDAYS.items()
    for en, ru, kk in zip(_MONTHS_EN, _MONTHS_RU, _MONTHS_KK)
})

# Patterns that app.js writes after load (older blocks); the browser translates them when they appear.
DYNAMIC = {
    "Read more": ("Читать дальше", "Толығырақ оқу"),
    "Show less": ("Свернуть", "Қысқарту"),
    "Step {n0} of {n1}": ("Шаг {n0} из {n1}", "{n1} қадамның {n0}-қадамы"),
    # D82: the tooltip app.js gives every number that opens the source window
    "Show source": ("Показать источник", "Дереккөзді көрсету"),
}
# Written on one page only: the corridor what-if sentence that app.js writes after the premium and cap sliders.
DYNAMIC_BY_PAGE = {"corridor.html": {
    # D86: a ledger number followed by its per-cent sign (the trade shares); a pattern without words is not
    # found by the page scan, so it is listed here: "19,8 %".
    "{s0}%": ("{s0} %", "{s0} %"),
    "What-if on stated assumptions, not a model estimate: with a premium of {n0} pp and a cap of {n1} pp (your assumptions), the NBK rate is below the band in {n2} of {n3} months, inside in {n4} and above in {n5}; in {n6} it is below the band.":
        ("Сценарий «что если» на заявленных допущениях, а не оценка модели: при премии {n0} п. п. и потолке {n1} п. п. (ваши допущения) ставка НБК ниже полосы в {n2} из {n3} месяцев, внутри — в {n4} и выше — в {n5}; в {n6} она ниже полосы.",
         "Мәлімделген болжамдарға негізделген «егер» сценарийі, модельдік баға емес: сыйлықақы {n0} п.т. және жоғарғы шек {n1} п.т. болғанда (сіздің болжамдарыңыз) ҚРҰБ мөлшерлемесі {n3} айдың {n2} айында жолақтан төмен, {n4} айында ішінде және {n5} айында жоғары; {n6} ол жолақтан төмен."),
    "What-if on stated assumptions, not a model estimate: with a premium of {n0} pp and a cap of {n1} pp (your assumptions), the NBK rate is below the band in {n2} of {n3} months, inside in {n4} and above in {n5}; in {n6} it is inside the band.":
        ("Сценарий «что если» на заявленных допущениях, а не оценка модели: при премии {n0} п. п. и потолке {n1} п. п. (ваши допущения) ставка НБК ниже полосы в {n2} из {n3} месяцев, внутри — в {n4} и выше — в {n5}; в {n6} она внутри полосы.",
         "Мәлімделген болжамдарға негізделген «егер» сценарийі, модельдік баға емес: сыйлықақы {n0} п.т. және жоғарғы шек {n1} п.т. болғанда (сіздің болжамдарыңыз) ҚРҰБ мөлшерлемесі {n3} айдың {n2} айында жолақтан төмен, {n4} айында ішінде және {n5} айында жоғары; {n6} ол жолақтың ішінде."),
    "What-if on stated assumptions, not a model estimate: with a premium of {n0} pp and a cap of {n1} pp (your assumptions), the NBK rate is below the band in {n2} of {n3} months, inside in {n4} and above in {n5}; in {n6} it is above the band.":
        ("Сценарий «что если» на заявленных допущениях, а не оценка модели: при премии {n0} п. п. и потолке {n1} п. п. (ваши допущения) ставка НБК ниже полосы в {n2} из {n3} месяцев, внутри — в {n4} и выше — в {n5}; в {n6} она выше полосы.",
         "Мәлімделген болжамдарға негізделген «егер» сценарийі, модельдік баға емес: сыйлықақы {n0} п.т. және жоғарғы шек {n1} п.т. болғанда (сіздің болжамдарыңыз) ҚРҰБ мөлшерлемесі {n3} айдың {n2} айында жолақтан төмен, {n4} айында ішінде және {n5} айында жоғары; {n6} ол жолақтан жоғары."),
    # D82: the ECB readout that partners.js writes after the ECB and NBK rate sliders (the sign is written by the script)
    "NBK base rate minus ECB deposit rate, nominal, not part of the corridor definition: {n0} − {n1} = +{n2} pp (your slider values).":
        ("Базовая ставка НБК минус депозитная ставка ЕЦБ, номинально, не входит в определение коридора: {n0} − {n1} = +{n2} п. п. (значения ваших ползунков).",
         "ҚРҰБ базалық мөлшерлемесі минус ЕОБ депозиттік мөлшерлемесі, номиналды, дәліз анықтамасына кірмейді: {n0} − {n1} = +{n2} п.т. (сіздің жүгірткі мәндеріңіз)."),
    "NBK base rate minus ECB deposit rate, nominal, not part of the corridor definition: {n0} − {n1} = -{n2} pp (your slider values).":
        ("Базовая ставка НБК минус депозитная ставка ЕЦБ, номинально, не входит в определение коридора: {n0} − {n1} = -{n2} п. п. (значения ваших ползунков).",
         "ҚРҰБ базалық мөлшерлемесі минус ЕОБ депозиттік мөлшерлемесі, номиналды, дәліз анықтамасына кірмейді: {n0} − {n1} = -{n2} п.т. (сіздің жүгірткі мәндеріңіз)."),
    "NBK base rate minus ECB deposit rate, nominal, not part of the corridor definition: {n0} − {n1} = {n2} pp (your slider values).":
        ("Базовая ставка НБК минус депозитная ставка ЕЦБ, номинально, не входит в определение коридора: {n0} − {n1} = {n2} п. п. (значения ваших ползунков).",
         "ҚРҰБ базалық мөлшерлемесі минус ЕОБ депозиттік мөлшерлемесі, номиналды, дәліз анықтамасына кірмейді: {n0} − {n1} = {n2} п.т. (сіздің жүгірткі мәндеріңіз)."),
}, "forecasts.html": {
    # D82: the countdown app.js appends to a pending forecast (counted in the reader's browser, so the number changes daily)
    "pending (decision on {d0}); {n0} days to go (counted in your browser)":
        ("ожидается (решение {d0}); осталось дней: {n0} (по часам вашего браузера)", "күтілуде ({d0} шешімі); {n0} күн қалды (браузеріңіз бойынша есептелген)"),
    "pending (decision on {d0}); {n0} day to go (counted in your browser)":
        ("ожидается (решение {d0}); остался день: {n0} (по часам вашего браузера)", "күтілуде ({d0} шешімі); {n0} күн қалды (браузеріңіз бойынша есептелген)"),
    "pending (decision on {d0}); the date has passed and the outcome is not in the data yet":
        ("ожидается (решение {d0}); дата прошла, а исхода в данных ещё нет", "күтілуде ({d0} шешімі); күні өтті, бірақ нәтиже деректерде әлі жоқ"),
}, "index.html": {
    # D85: what app.js writes on the home page after load (cost-ratio sentence, date-slider readout, tooltips of the
    # probability rows, the overlay caption, the what-if band); the whole home page is now translated.
    "Threshold p* = {n0}; P(cut) = {n1} → do not extend duration.":
        ("Порог p* = {n0}; P(снижение) = {n1} → не увеличивать дюрацию.", "Шек p* = {n0}; P(төмендету) = {n1} → дюрацияны ұзартпау."),
    "Threshold p* = {n0}; P(cut) = {n1} → extend duration.":
        ("Порог p* = {n0}; P(снижение) = {n1} → увеличить дюрацию.", "Шек p* = {n0}; P(төмендету) = {n1} → дюрацияны ұзарту."),
    "Decision:": ("Решение:", "Шешім:"),
    "{s0}{d0}": ("{s0}{d0}", "{s0}{d0}"),
    "Score:": ("Индекс:", "Индекс:"),
    "The NBK decided:": ("Решение НБК:", "ҚРҰБ шешімі:"),
    "Sample:": ("Выборка:", "Іріктеме:"),
    "Model probabilities:": ("Вероятности модели:", "Модель ықтималдықтары:"),
    "{s0}cut": ("{s0}снижение", "{s0}төмендету"),
    "{s0}hold": ("{s0}без изменений", "{s0}өзгеріссіз"),
    "{s0}hike": ("{s0}повышение", "{s0}көтеру"),
    "{s0}holdout (out of sample)": ("{s0}отложенная выборка (вне выборки)", "{s0}кейінге қалдырылған іріктеме (іріктемеден тыс)"),
    "{s0}in-sample fit": ("{s0}подгонка на обучающей выборке", "{s0}іріктеме ішіндегі бағалау"),
    "{s0}cut {s1}, hold {s2}, hike {s3}":
        ("{s0}снижение {s1}, без изменений {s2}, повышение {s3}", "{s0}төмендету {s1}, өзгеріссіз {s2}, көтеру {s3}"),
    "{s0}{s1} to {s2}": ("{s0}от {s1} до {s2}", "{s0}{s1} бастап {s2} дейін"),
    "{n0}% band of the score:": ("{n0}-процентный диапазон индекса:", "Индекстің {n0} % диапазоны:"),
    "Model probabilities and {n0}% band:": ("Вероятности модели и {n0}-процентный диапазон:", "Модель ықтималдықтары және {n0} % диапазон:"),
    "{s0}not stored for this date": ("{s0}для этой даты не сохранены", "{s0}бұл күн үшін сақталмаған"),
    "The date slider could not read its data; the chart above shows every decision.":
        ("Ползунок дат не смог прочитать данные; на графике выше показаны все решения.",
         "Күн жүгірткісі деректерін оқи алмады; жоғарыдағы графикте барлық шешімдер көрсетілген."),
    "Overlay: filled bars are round {n0}, outlined bars are round {n1}.":
        ("Наложение: закрашенные столбцы — раунд {n0}, контурные — раунд {n1}.",
         "Үстіне салу: толтырылған бағандар — {n0}-раунд, контурлы бағандар — {n1}-раунд."),
    "Increase: {n0}% ({n1}% CI {n2}%–{n3}%)": ("Повышение: {n0} % ({n1} % ДИ {n2} %–{n3} %)", "Көтеру: {n0} % ({n1} % СА {n2} %–{n3} %)"),
    "Hold: {n0}% ({n1}% CI {n2}%–{n3}%)": ("Без изменений: {n0} % ({n1} % ДИ {n2} %–{n3} %)", "Өзгеріссіз: {n0} % ({n1} % СА {n2} %–{n3} %)"),
    "Decrease: {n0}% ({n1}% CI {n2}%–{n3}%)": ("Снижение: {n0} % ({n1} % ДИ {n2} %–{n3} %)", "Төмендету: {n0} % ({n1} % СА {n2} %–{n3} %)"),
    **{f"{{n0}}% delta-method band: [{a}{{n1}}, {b}{{n2}}]":
       (f"{{n0}}-процентный диапазон по дельта-методу: [{a}{{n1}}, {b}{{n2}}]", f"Дельта-әдіс бойынша {{n0}} % диапазон: [{a}{{n1}}, {b}{{n2}}]")
       for a in ("-", "+", "") for b in ("-", "+", "")},
}}
TEXT.update(DYNAMIC)
for _rows in DYNAMIC_BY_PAGE.values():
    TEXT.update(_rows)

# Strings that the D63 and D64 blocks of app.js write through T(); {0} is filled by the script.
JS_TEXT: dict[str, tuple[str, str]] = {
    "Pause motion": ("Остановить движение", "Қозғалысты тоқтату"),
    "Play motion": ("Запустить движение", "Қозғалысты қосу"),
    "Dashed needle: what-if score {0}, not a forecast.": ("Пунктирная стрелка: индекс «что если» {0}, не прогноз.", "Үзік тіл: «егер» индексі {0}, болжам емес."),
    "Inner ring: what-if {0}, not a forecast.": ("Внутреннее кольцо: «что если» {0}, не прогноз.", "Ішкі сақина: «егер» {0}, болжам емес."),
    "Moved from the latest decision: {0}.": ("Сдвинуто относительно последнего решения: {0}.", "Соңғы шешімнен жылжытылғандар: {0}."),
    "Starting point: the inputs of the latest decision.": ("Начальная точка: входные данные последнего решения.", "Бастапқы нүкте: соңғы шешімнің кіріс деректері."),
    "Decrease": ("Снижение", "Төмендету"),
    "Hold": ("Без изменений", "Өзгеріссіз"),
    "Increase": ("Повышение", "Көтеру"),
    "Inflation": ("Инфляция", "Инфляция"),
    "Exports": ("Экспорт", "Экспорт"),
    "Imports": ("Импорт", "Импорт"),
    "Corporate lending": ("Кредитование бизнеса", "Корпоративтік несиелеу"),
    "Household lending": ("Кредитование населения", "Халықты несиелеу"),
    "Consumption": ("Потребление", "Тұтыну"),
    ", ": (", ", ", "),
    # D82: the corridor readout of app.js, written again when the language changes
    "Corridor: {0}–{1}%": ("Коридор: {0}–{1}%", "Дәліз: {0}–{1}%"),
    "; real differential to Russia {0} pp, to China {1} pp; ": ("; реальный дифференциал с Россией {0} п. п., с Китаем {1} п. п.; ", "; Ресеймен нақты айырма {0} п.т., Қытаймен {1} п.т.; "),
    "corridor broken: the lower bound is above the upper bound": ("коридор нарушен: нижняя граница выше верхней", "дәліз бұзылған: төменгі шек жоғарғы шекарадан жоғары"),
    "below the corridor: risk of outflows into the carry trade": ("ниже коридора: риск оттока капитала в керри-трейд", "дәлізден төмен: керри-трейдке капитал ағып кету тәуекелі"),
    "above the corridor: risk of excessive inflows and harm to credit": ("выше коридора: риск избыточного притока и вреда для кредитования", "дәлізден жоғары: шамадан тыс ағын және несиелеуге зиян тәуекелі"),
    "inside the corridor": ("внутри коридора", "дәліз ішінде"),
    "; {0} pp below the lower bound": ("; на {0} п. п. ниже нижней границы", "; төменгі шектен {0} п.т. төмен"),
    "; {0} pp above the upper bound": ("; на {0} п. п. выше верхней границы", "; жоғарғы шекарадан {0} п.т. жоғары"),
    "; {0} pp above the lower bound": ("; на {0} п. п. выше нижней границы", "; төменгі шектен {0} п.т. жоғары"),
    ". Illustration with your assumptions; no partner data": (". Иллюстрация на ваших допущениях; данных партнёров нет", ". Сіздің болжамдарыңызбен иллюстрация; серіктестер деректері жоқ"),
    " for {0}": (" для {0}", " ({0} үшін)"),
}

# Page furniture created by the D65 block of app.js. "term" shows an English term at its first use.
UI: dict = {
    "en": {"language": "Language",
           "banner": "This page is available in English only.",
           "disclosure": "The translations were produced by an AI assistant (Claude) and were not reviewed by a native speaker; the English text is authoritative.",
           "term": " ({0})",
           "date": "{d} {m} {y}",
           "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
           "num": [".", ",", "%"]},
    "language": ("Язык", "Тіл"),
    "banner": ("Эта страница доступна только на английском языке.", "Бұл бет тек ағылшын тілінде қолжетімді."),
    "disclosure": ("Переводы выполнены ИИ-ассистентом (Claude) и не проверены носителем языка; авторитетным является английский текст.",
                   "Аудармаларды ЖИ көмекшісі (Claude) жасаған, оларды ана тілінде сөйлейтін адам тексерген жоқ; ағылшын мәтіні негізгі болып саналады."),
    "term": (" ({0})", " ({0})"),
    "date": ("{d} {m} {y}", "{y} жылғы {d} {m}"),
    "months": (["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
               ["қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым", "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан"]),
    # D81, D86: decimal mark, thousands separator and per-cent sign for app.js (Russian and Kazakh "53,2 %", by the
    # owner's instruction of 2026-12-07; the NBK's own Kazakh texts write "15,75%" without the space); the separators are
    # no-break spaces.
    "num": ([",", "\u00a0", "\u00a0%"], [",", "\u00a0", "\u00a0%"]),
}

TEXT.update({  # D71: the opening screen of the home page
    "Next decision: {d0}": ("Следующее решение: {d0}", "Келесі шешім: {d0}"),
    "Next decision: not yet in the calendar": ("Следующее решение: пока нет в календаре", "Келесі шешім: күнтізбеде әлі жоқ"),
    # D74: the rest of the opening screen
    "A pressure monitor for the National Bank of Kazakhstan base rate":
        ("Монитор давления на базовую ставку Национального Банка Казахстана",
         "Қазақстан Ұлттық Банкінің базалық мөлшерлемесіне қысым мониторы"),
    "Last decision: {s0} at {n0}%": ("Последнее решение: {s0}, ставка {n0} %", "Соңғы шешім: {s0}, мөлшерлеме {n0} %"),
    "Track record: {n0} forecasts logged": ("История прогнозов: в журнале {n0}", "Болжамдар тарихы: {n0} болжам тіркелді"),
    "Track record: {n0} forecast logged": ("История прогнозов: в журнале {n0}", "Болжамдар тарихы: {n0} болжам тіркелді"),
    "See the forecast": ("Смотреть прогноз", "Болжамды көру"),
    "How it works": ("Как это работает", "Бұл қалай жұмыс істейді"),
    "most likely": ("наиболее вероятно", "ең ықтимал"),
    "No forecast is logged yet for the next decision.": ("Прогноз на следующее решение ещё не записан.", "Келесі шешімге болжам әлі тіркелмеген."),
    "Ring of the logged forecast for the next decision: the share of each colour is the probability of a cut, a hold and a hike; the values are written next to it.":
        ("Кольцо записанного прогноза на следующее решение: доля каждого цвета — вероятность снижения ставки, её сохранения без изменений и повышения; значения подписаны рядом.",
         "Келесі шешімге тіркелген болжам сақинасы: әр түстің үлесі — төмендету, өзгеріссіз қалдыру және көтеру ықтималдығы; мәндері қасында жазылған."),
    "Decrease": ("Снижение", "Төмендету"),
    "Increase": ("Повышение", "Көтеру"),
})

TEXT.update({  # D75: the short guided story of the home page (AI-generated, not reviewed by a native speaker)
    "Every few weeks the National Bank of Kazakhstan decides whether to cut, hold or raise its base rate.":
        ("Каждые несколько недель Национальный Банк Казахстана решает, снизить базовую ставку, оставить её без изменений или повысить.",
         "Қазақстан Ұлттық Банкі бірнеше апта сайын базалық мөлшерлемені төмендету, өзгеріссіз қалдыру немесе көтеру туралы шешім қабылдайды."),
    "Monetarot reads public economic data and shows, before each decision, how likely each outcome is.":
        ("Monetarot читает открытые экономические данные и перед каждым решением показывает, насколько вероятен каждый исход.",
         "Monetarot ашық экономикалық деректерді оқиды және әр шешім алдында әр нәтиженің қаншалықты ықтимал екенін көрсетеді."),
    "The model is frozen and every forecast is logged before the decision, so anyone can check it afterwards.":
        ("Модель заморожена, а каждый прогноз записывается до решения, поэтому любой может проверить его потом.",
         "Модель бекітілген және әр болжам шешімге дейін тіркеледі, сондықтан кез келген адам оны кейін тексере алады."),
    "Scroll to see how it works{s0}": ("Прокрутите, чтобы увидеть, как это работает{s0}", "Бұл қалай жұмыс істейтінін көру үшін төмен айналдырыңыз{s0}"),
    "Story": ("Рассказ", "Әңгіме"),
    "The question": ("Вопрос", "Сұрақ"),
    "The data": ("Данные", "Деректер"),
    "The model": ("Модель", "Модель"),
    "The forecast": ("Прогноз", "Болжам"),
    "The test": ("Проверка", "Тексеру"),
    "The limits": ("Ограничения", "Шектеулер"),
    "Explore": ("Исследуйте", "Зерттеңіз"),
    "Learn more": ("Подробнее", "Толығырақ"),
    "{s0} Cut": ("{s0} Снижение", "{s0} Төмендету"),
    "{s0} Hike": ("{s0} Повышение", "{s0} Көтеру"),
    "{s0} Estimation {s1}": ("{s0} Оценка {s1}", "{s0} Бағалау {s1}"),
    "{s0} Holdout {s1}": ("{s0} Отложенная выборка {s1}", "{s0} Кейінге қалдырылған іріктеме {s1}"),
    "ordered logit{s0}": ("Упорядоченная логит-модель[[ordered logit]]{s0}", "Реттелген логит модель[[ordered logit]]{s0}"),
    "An {s0} treats each decision as a hidden policy pressure that crosses two thresholds: below the first is a cut, above the second a hike, in between a hold. It gives three probabilities that add up to one, and the pressure score is the probability of a hike minus the probability of a cut.":
        ("{s0} рассматривает каждое решение как скрытое давление на ставку, которое пересекает два порога: ниже первого — снижение, выше второго — повышение, между ними — ставка без изменений. Модель даёт три вероятности, которые в сумме равны единице, а индекс давления — это вероятность повышения минус вероятность снижения.",
         "{s0} әр шешімді екі шектен өтетін жасырын саясат қысымы ретінде қарастырады: біріншісінен төмен — төмендету, екіншісінен жоғары — көтеру, олардың арасында — өзгеріссіз қалдыру. Ол қосындысы бірге тең үш ықтималдық береді, ал қысым индексі — көтеру ықтималдығынан төмендету ықтималдығын алғандағы айырма."),
    "Base rate after the latest decision": ("Базовая ставка после последнего решения", "Соңғы шешімнен кейінгі базалық мөлшерлеме"),
    "Each forecast is logged before the decision and scored once the outcome is in the data. Entries are only ever appended, and the GitHub commit is the external timestamp. One outcome neither confirms nor refutes the model; the log keeps growing.":
        ("Каждый прогноз записывается до решения и оценивается, когда исход появляется в данных. Записи только добавляются, а коммит на GitHub служит внешней отметкой времени. Один исход не подтверждает и не опровергает модель; журнал продолжает расти.",
         "Әр болжам шешімге дейін тіркеледі және нәтиже деректерге түскенде бағаланады. Жазбалар тек қосылады, ал GitHub-тағы коммит сыртқы уақыт белгісі болып табылады. Бір нәтиже модельді растамайды да, жоққа шығармайды да; журнал толыға береді."),
    "For the NBK decision on {d0}": ("Для решения НБК {d0}", "ҚРҰБ-ның {d0} шешімі үшін"),
    "For the NBK decision on {d0}, the forecast logged on {d1} gives a cut {s0}, a hold {s1} and a hike {s2}. The probabilities are not recomputed for later meetings. The model is frozen; the forecast is refreshed when new data arrive.":
        ("Для решения НБК {d0} прогноз, записанный {d1}, даёт: снижение — {s0}, без изменений — {s1}, повышение — {s2}. Для последующих заседаний вероятности не пересчитываются. Модель заморожена; прогноз обновляется, когда приходят новые данные.",
         "ҚРҰБ-ның {d0} шешімі үшін {d1} тіркелген болжам төмендетуге {s0}, өзгеріссіз қалдыруға {s1} және көтеруге {s2} береді. Ықтималдықтар кейінгі отырыстар үшін қайта есептелмейді. Модель бекітілген; болжам жаңа деректер келгенде жаңартылады."),
    "No forecast is logged yet for the next decision. The probabilities are not recomputed for later meetings. The model is frozen; the forecast is refreshed when new data arrive.":
        ("Прогноз на следующее решение ещё не записан. Вероятности не пересчитываются для последующих заседаний. Модель заморожена; прогноз обновляется, когда приходят новые данные.",
         "Келесі шешімге болжам әлі тіркелмеген. Ықтималдықтар кейінгі отырыстар үшін қайта есептелмейді. Модель бекітілген; болжам жаңа деректер келгенде жаңартылады."),
    "Hidden policy pressure, from low to high, with two thresholds": ("Скрытое давление на ставку, от низкого к высокому, с двумя порогами", "Төменнен жоғарыға қарай жасырын саясат қысымы, екі шекпен"),
    "Move the factors in the Scenario lab, read the evidence and the sources, or rebuild the data, model, forecasts and this site offline with one command.":
        ("Двигайте факторы в лаборатории сценариев, читайте доказательства и источники или пересоберите данные, модель, прогнозы и этот сайт офлайн одной командой.",
         "Сценарийлер зертханасында факторларды жылжытыңыз, дәлелдер мен дереккөздерді оқыңыз немесе деректерді, модельді, болжамдарды және осы сайтты бір командамен офлайн қайта жинаңыз."),
    "The base rate is the policy rate of the National Bank of Kazakhstan; a new rate applies from the effective date the NBK sets. Each decision is one of three ordered outcomes: a cut, a hold or a hike. Holders of tenge government bonds must decide before it whether to extend duration.":
        ("Базовая ставка — основная ставка денежно-кредитной политики Национального Банка Казахстана; новая ставка действует с даты, которую устанавливает НБК. Каждое решение — один из трёх упорядоченных исходов: снижение, сохранение без изменений или повышение. Держателям государственных облигаций в тенге нужно до решения определиться, увеличивать ли дюрацию.",
         "Базалық мөлшерлеме — Қазақстан Ұлттық Банкінің ақша-кредит саясатының мөлшерлемесі; жаңа мөлшерлеме ҚРҰБ белгілеген күннен бастап қолданылады. Әр шешім — үш реттелген нәтиженің бірі: төмендету, өзгеріссіз қалдыру немесе көтеру. Теңгелік мемлекеттік облигацияларды ұстаушылар оған дейін дюрацияны ұзарту-ұзартпауды шешуі керек."),
    "The model reads {n0} monthly factors: inflation, exports, imports, corporate lending, household lending and consumption. They come from public files of the Bureau of National Statistics and the National Bank of Kazakhstan. For each decision it uses the factor month {n1} months before the decision month; real publication lags are not documented.":
        ("Модель читает месячные факторы ({n0}): инфляцию, экспорт, импорт, кредитование бизнеса, кредитование населения и потребление. Они берутся из открытых файлов Бюро национальной статистики и Национального Банка Казахстана. Для каждого решения используется месяц факторов, отстоящий от месяца решения на {n1} мес.; реальные задержки публикации не задокументированы.",
         "Модель {n0} айлық факторды оқиды: инфляция, экспорт, импорт, корпоративтік несиелеу, халықты несиелеу және тұтыну. Олар Ұлттық статистика бюросы мен Қазақстан Ұлттық Банкінің ашық файлдарынан алынады. Әр шешім үшін шешім айынан {n1} ай бұрынғы фактор айы қолданылады; нақты жариялау кідірістері құжатталмаған."),
    "The model was estimated on {s0} decisions and checked on one holdout of {s1}, which was partly seen in early runs. On that holdout it cannot be told apart from always predicting a hold. The duration answer rests on our stated loss assumption, which a person has not confirmed yet.":
        ("Модель оценена на решениях ({s0}) и проверена на одной отложенной выборке ({s1}), которая частично просматривалась в ранних запусках. На этой выборке её невозможно отличить от прогноза «всегда без изменений». Ответ о дюрации опирается на наше заявленное допущение о потерях, которое человек ещё не подтвердил.",
         "Модель {s0} шешім бойынша бағаланып, {s1} шешімнен тұратын бір кейінге қалдырылған іріктемеде тексерілді; ол ерте іске қосуларда ішінара қаралған. Бұл іріктемеде оны әрқашан «өзгеріссіз» деп болжаудан ажырату мүмкін емес. Дюрация туралы жауап біз мәлімдеген шығын болжамына сүйенеді, оны адам әлі растамаған."),
    "Decision month": ("Месяц решения", "Шешім айы"),
    "Factor month": ("Месяц факторов", "Фактор айы"),
    "pending": ("ожидается", "күтілуде"),
    "not scored yet": ("ещё не оценён", "әлі бағаланбаған"),
    "Decision": ("Решение", "Шешім"),
    "Outcome": ("Исход", "Нәтиже"),
    "Score (RPS)": ("Балл (RPS)", "Ұпай (RPS)"),
    "Track record: the latest scored forecast and the next one": ("История прогнозов: последний оценённый прогноз и следующий", "Болжамдар тарихы: соңғы бағаланған болжам және келесісі"),
})
# ------------------------------------------------------------------ D78: the card hub of the home page
TEXT.update({
    "Overview": ("Обзор", "Шолу"),
    "Chance of a hold": ("Вероятность, что ставка не изменится", "Мөлшерлеменің өзгеріссіз қалу ықтималдығы"),
    "Chance of a cut": ("Вероятность снижения ставки", "Мөлшерлемені төмендету ықтималдығы"),
    "Chance of a hike": ("Вероятность повышения ставки", "Мөлшерлемені көтеру ықтималдығы"),
    "Probabilities of a cut, a hold and a hike, logged before the next decision.":
        ("Вероятности снижения ставки, её сохранения без изменений и повышения, записанные до следующего решения.",
         "Келесі шешімге дейін тіркелген мөлшерлемені төмендету, өзгеріссіз қалдыру және көтеру ықтималдықтары."),
    "Monthly factors": ("Месячные факторы", "Айлық факторлар"),
    "Monthly factors from public files of the Bureau of National Statistics and the National Bank of Kazakhstan.":
        ("Месячные факторы из открытых файлов Бюро национальной статистики и Национального Банка Казахстана.",
         "Ұлттық статистика бюросы мен Қазақстан Ұлттық Банкінің ашық файлдарындағы айлық факторлар."),
    "Decisions used to estimate it": ("Решений в выборке для оценки", "Бағалау іріктемесіндегі шешімдер"),
    "An ordered logit gives three probabilities that add up to one.":
        ("Упорядоченный логит даёт три вероятности, которые в сумме равны единице.",
         "Реттелген логит қосындысы бірге тең үш ықтималдық береді."),
    "Forecasts logged": ("Записано прогнозов", "Тіркелген болжамдар"),
    "Forecast logged": ("Записано прогнозов", "Тіркелген болжамдар"),
    "Each forecast is logged before the decision and scored once the outcome is in the data.":
        ("Каждый прогноз записывается до решения и оценивается, когда исход появляется в данных.",
         "Әр болжам шешімге дейін тіркеледі және нәтиже деректерге түскенде бағаланады."),
    "Decisions in the holdout": ("Решений в отложенной выборке", "Кейінге қалдырылған іріктемедегі шешімдер"),
    "On its one holdout it cannot be told apart from always predicting a hold.":
        ("На единственной отложенной выборке модель не отличить от прогноза «всегда без изменений».",
         "Жалғыз кейінге қалдырылған іріктемеде модельді «әрқашан өзгеріссіз» болжамынан ажырату мүмкін емес."),
    "On its one holdout the bootstrap interval and the Diebold–Mariano test disagree on whether it differs from always predicting a hold.":
        ("На единственной отложенной выборке бутстреп-интервал и тест Диболда — Мариано расходятся в том, отличается ли модель от прогноза «всегда без изменений».",
         "Жалғыз кейінге қалдырылған іріктемеде бутстреп аралығы мен Диболд–Мариано тесті модельдің «әрқашан өзгеріссіз» болжамынан ерекшеленетінін әртүрлі бағалайды."),
    "On its one holdout the bootstrap interval and the Diebold–Mariano test both separate it from always predicting a hold.":
        ("На единственной отложенной выборке и бутстреп-интервал, и тест Диболда — Мариано отделяют модель от прогноза «всегда без изменений».",
         "Жалғыз кейінге қалдырылған іріктемеде бутстреп аралығы да, Диболд–Мариано тесті де модельді «әрқашан өзгеріссіз» болжамынан ажыратады."),
    "Pressure score": ("Индекс давления", "Қысым индексі"),
    "Move the factors for a what-if on stated assumptions, not a forecast.":
        ("Меняйте факторы: это сценарий «что если» на заявленных допущениях, а не прогноз.",
         "Факторларды өзгертіңіз: бұл мәлімделген жорамалдарға негізделген «егер» сценарийі, болжам емес."),
    "Usable decisions": ("Решений с полными данными", "Деректері толық шешімдер"),
    "Holdout comparison, falsification, diagnostics, robustness, stress tests and history of the NBK decision model.":
        ("Сравнение на отложенной выборке, фальсификация, диагностика, устойчивость, стресс-тесты и история модели решений НБК.",
         "Кейінге қалдырылған іріктемедегі салыстыру, фальсификация, диагностика, орнықтылық, стресс-тесттер және ҚРҰБ шешімдері моделінің тарихы."),
    "Source files listed": ("Файлов в списке источников", "Дереккөздер тізіміндегі файлдар"),
    "Every data file with its publisher, its address and the dates it was published and retrieved.":
        ("Каждый файл данных: издатель, адрес, даты публикации и загрузки.",
         "Әр деректер файлы: жариялаушысы, мекенжайы, жарияланған және жүктелген күндері."),
})
# ------------------------------------------------------------------ D79: the way back on every page
TEXT.update({
    "Skip to content": ("Перейти к содержанию", "Мазмұнға өту"),
    "Breadcrumb": ("Навигационная цепочка", "Навигация жолы"),
    "Top": ("Наверх", "Жоғарыға"),
})
# ------------------------------------------------------------------ D90: Usefulness Test and the forecast at a glance
# Composed from existing translations (AI-generated, not reviewed by a native speaker; TODO_HUMAN native review).
TEXT.update({
    "{s0} the model gives the probabilities of a cut, a hold and a hike and turns them into a duration action through "
    "an explicit loss function; you extend duration only if the probability of a cut is above {s1}.":
        ("{s0} модель даёт вероятности снижения, решения без изменений и повышения и превращает их в действие с "
         "дюрацией через явную функцию потерь; дюрацию стоит увеличивать, только если вероятность снижения выше {s1}.",
         "{s0} модель төмендету, өзгеріссіз қалдыру және көтеру ықтималдықтарын береді және оларды айқын шығын "
         "функциясы арқылы дюрацияға қатысты әрекетке айналдырады; дюрацияны төмендету ықтималдығы {s1} мәнінен "
         "жоғары болғанда ғана ұзарту керек."),
    "{s0} cut {s1} ({n0}% interval {s2}–{s3}), hold {s4} ({s5}–{s6}), hike {s7} ({s8}–{s9}).":
        ("{s0} снижение {s1} ({n0}-процентный интервал {s2}–{s3}), без изменений {s4} ({s5}–{s6}), "
         "повышение {s7} ({s8}–{s9}).",
         "{s0} төмендету {s1} ({n0} % аралық {s2}–{s3}), өзгеріссіз {s4} ({s5}–{s6}), көтеру {s7} ({s8}–{s9})."),
    "Forecast:": ("Прогноз:", "Болжам:"),
    "Record:": ("История прогнозов:", "Болжамдар тарихы:"),
    "{s0} the forecast logged on {d0} for the NBK decision of {d1} gave a hold a probability of {s1}; "
    "the NBK held the rate. {s2}":
        ("{s0} прогноз, записанный {d0} к решению НБК {d1}, давал решению без изменений вероятность {s1}; "
         "НБК оставил ставку без изменений. {s2}",
         "{s0} ҚРҰБ-ның {d1} шешіміне {d0} тіркелген болжам өзгеріссіз қалдыруға {s1} ықтималдық берді; "
         "ҚРҰБ мөлшерлемені өзгеріссіз қалдырды. {s2}"),
    "{s0} the forecast logged on {d0} for the NBK decision of {d1} gave a rate cut a probability of {s1}; "
    "the NBK cut the rate. {s2}":
        ("{s0} прогноз, записанный {d0} к решению НБК {d1}, давал снижению ставки вероятность {s1}; "
         "НБК снизил ставку. {s2}",
         "{s0} ҚРҰБ-ның {d1} шешіміне {d0} тіркелген болжам мөлшерлемені төмендетуге {s1} ықтималдық берді; "
         "ҚРҰБ мөлшерлемені төмендетті. {s2}"),
    "{s0} the forecast logged on {d0} for the NBK decision of {d1} gave a rate hike a probability of {s1}; "
    "the NBK raised the rate. {s2}":
        ("{s0} прогноз, записанный {d0} к решению НБК {d1}, давал повышению ставки вероятность {s1}; "
         "НБК повысил ставку. {s2}",
         "{s0} ҚРҰБ-ның {d1} шешіміне {d0} тіркелген болжам мөлшерлемені көтеруге {s1} ықтималдық берді; "
         "ҚРҰБ мөлшерлемені көтерді. {s2}"),
    "{s0} no logged forecast has been scored yet.":
        ("{s0} ни один записанный прогноз ещё не оценён.", "{s0} тіркелген болжамдардың ешқайсысы әлі бағаланған жоқ."),
})
# ------------------------------------------------------------------ D91: the Reality Check summary and the risk beat
# AI-generated, not reviewed by a native speaker (TODO_HUMAN.md). Other outcomes: docs/RUNBOOK_data_update.md, step 4.
TEXT.update({
    "{s0} the forecast for the NBK decision of {d0} put {s1} on a rate cut; the NBK held the rate, and on that round "
    "Always Hold had a lower ranked probability score than the model (lower is better). How we would notice early: each "
    "forecast is logged before the decision and scored once the outcome is in the data. {s2}":
        ("{s0} прогноз к решению НБК {d0} давал снижению ставки {s1}; НБК оставил ставку без изменений, и в этом раунде "
         "ранжированная вероятностная оценка у «Всегда без изменений» была ниже, чем у модели (меньше — лучше). Как мы "
         "заметим это рано: каждый прогноз записывается до решения и оценивается, когда исход появляется в данных. {s2}",
         "{s0} ҚРҰБ-ның {d0} шешіміне арналған болжам мөлшерлемені төмендетуге {s1} берді; ҚРҰБ мөлшерлемені өзгеріссіз "
         "қалдырды, және бұл раундта «Әрқашан өзгеріссіз» эталонының рангтік ықтималдық бағасы модельдікінен төмен болды "
         "(неғұрлым аз болса, соғұрлым жақсы). Мұны қалай ерте байқаймыз: әр болжам шешімге дейін тіркеледі және нәтиже "
         "деректерге түскенде бағаланады. {s2}"),
    "Where we were wrong:": ("Где мы ошиблись:", "Қай жерде қателестік:"),
    "Reality Check: the forecast for the NBK decision of {d0}":
        ("Проверка реальностью: прогноз к решению НБК {d0}", "Шындықпен тексеру: ҚРҰБ-ның {d0} шешіміне арналған болжам"),
    "{s0} Logged on {d0}, before the decision: cut {s1}, hold {s2}, hike {s3}; expected score {s4}. Expected rate after "
    "the decision {s5}%, {n0}% range {s6}–{s7}%; {s8} benchmark {s9}%.":
        ("{s0} Записан {d0}, до решения: снижение {s1}, без изменений {s2}, повышение {s3}; ожидаемый балл {s4}. "
         "Ожидаемая ставка после решения {s5} %, {n0}-процентный диапазон {s6}–{s7} %; эталон {s8}: {s9} %.",
         "{s0} {d0} шешімге дейін тіркелді: төмендету {s1}, өзгеріссіз {s2}, көтеру {s3}; күтілетін балл {s4}. Шешімнен "
         "кейінгі күтілетін мөлшерлеме {s5} %, {n0} % диапазон {s6}–{s7} %; {s8} эталоны: {s9} %."),
    "Frozen forecast.": ("Замороженный прогноз.", "Бекітілген болжам."),
    "{s0} The NBK held the rate, so the rate after the decision equals the Always Hold benchmark, {s1}%.":
        ("{s0} НБК оставил ставку без изменений, поэтому ставка после решения равна эталону «Всегда без изменений», {s1} %.",
         "{s0} ҚРҰБ мөлшерлемені өзгеріссіз қалдырды, сондықтан шешімнен кейінгі мөлшерлеме «Әрқашан өзгеріссіз» "
         "эталонына тең, {s1} %."),
    "Outcome.": ("Исход.", "Нәтиже."),
    "Honest reading.": ("Честное прочтение.", "Адал түсіндірме."),
    "The most probable class, a hold, happened.":
        ("Самый вероятный класс, решение без изменений, сбылся.", "Ең ықтимал класс, өзгеріссіз қалдыру, орындалды."),
    "The rate after the decision lies inside the {n0}% range at its upper end.":
        ("Ставка после решения лежит внутри {n0}-процентного диапазона, на его верхней границе.",
         "Шешімнен кейінгі мөлшерлеме {n0} % диапазонның ішінде, оның жоғарғы шегінде жатыр."),
    "The expected rate was below the rate after the decision.":
        ("Ожидаемая ставка была ниже ставки после решения.",
         "Күтілетін мөлшерлеме шешімнен кейінгі мөлшерлемеден төмен болды."),
    "Where we were wrong: the forecast still put {s0} on a rate cut. On this round Always Hold, which puts all its weight "
    "on a hold, scored lower than the model on the ranked probability score, the squared error of the expected score and "
    "the pinball loss at the {n0}% quantile (lower is better); all scores are in data/processed/forecast_scores.json.":
        ("Где мы ошиблись: прогноз всё же давал снижению ставки {s0}. В этом раунде у эталона «Всегда без изменений», "
         "который весь вес отдаёт решению без изменений, значения были ниже, чем у модели, по ранжированной вероятностной "
         "оценке, квадрату ошибки ожидаемого балла и квантильным потерям на {n0}-процентном квантиле (меньше — лучше); все "
         "оценки — в data/processed/forecast_scores.json.",
         "Қай жерде қателестік: болжам мөлшерлемені төмендетуге бәрібір {s0} берді. Бұл раундта бүкіл салмақты өзгеріссіз "
         "қалдыруға беретін «Әрқашан өзгеріссіз» эталонының мәндері рангтік ықтималдық бағасы, күтілетін балл қатесінің "
         "квадраты және {n0} % деңгейіндегі квантильдік шығын бойынша модельдікінен төмен болды (неғұрлым аз болса, соғұрлым "
         "жақсы); барлық бағалар data/processed/forecast_scores.json файлында."),
    "The forecast used the data as of the NBK decision of {d0}; the probabilities are not recomputed for later meetings.":
        ("Прогноз использовал данные на момент решения НБК {d0}; для более поздних заседаний вероятности не пересчитываются.",
         "Болжам ҚРҰБ-ның {d0} шешімі кезіндегі деректерді пайдаланды; кейінгі отырыстар үшін ықтималдықтар қайта есептелмейді."),
    "One outcome neither confirms nor refutes the model.":
        ("Один исход не подтверждает и не опровергает модель.", "Бір нәтиже модельді растамайды да, жоққа шығармайды да."),
    "{s0} Each forecast is logged before the decision and scored once the outcome is in the data; if Always Hold keeps "
    "scoring lower than the model round after round, the track record above shows it.":
        ("{s0} Каждый прогноз записывается до решения и оценивается, когда исход появляется в данных; если у «Всегда без "
         "изменений» оценка раунд за раундом остаётся ниже, чем у модели, это видно в истории прогнозов выше.",
         "{s0} Әр болжам шешімге дейін тіркеледі және нәтиже деректерге түскенде бағаланады; егер «Әрқашан өзгеріссіз» "
         "эталонының бағасы раунд сайын модельдікінен төмен болып қала берсе, бұл жоғарыдағы болжамдар тарихынан көрінеді."),
    "How we would notice early.": ("Как мы заметим это рано.", "Мұны қалай ерте байқаймыз."),
    "This factual summary was drafted by an AI assistant (Claude) from the frozen forecast and the scores. The {s0} leaves "
    "the error analysis to a person; this summary does not replace it.":
        ("Эту фактическую сводку подготовил ИИ-ассистент (Claude) по замороженному прогнозу и оценкам. В {s0} анализ ошибки "
         "оставлен человеку; эта сводка его не заменяет.",
         "Бұл фактілік жиынтықты ЖИ-ассистент (Claude) бекітілген болжам мен бағалар бойынша дайындады. {s0} бойынша қатені "
         "талдау адамға қалдырылған; бұл жиынтық оны алмастырмайды."),
})
# ------------------------------------------------------------------ D92: what each download holds
TEXT.update({
    "{s0}: cleaned NBK decisions used by the model and the app":
        ("{s0}: очищенные решения НБК, которые используют модель и приложение",
         "{s0}: модель мен қосымша пайдаланатын ҚРҰБ-ның тазартылған шешімдері"),
    "{s0}: cleaned factor panel used by the model and the app":
        ("{s0}: очищенная панель факторов, которую используют модель и приложение",
         "{s0}: модель мен қосымша пайдаланатын факторлардың тазартылған панелі"),
    "{s0}: values on the site with their source, script and artifact field":
        ("{s0}: значения на сайте с источником, скриптом и полем артефакта",
         "{s0}: сайттағы мәндер, олардың дереккөзі, скрипті және артефакт өрісі"),
    "{s0}: forecasts of the series with cutoff, month, method and range":
        ("{s0}: прогнозы рядов с датой отсечения, месяцем, методом и диапазоном",
         "{s0}: қатарлардың болжамдары: деректердің шекті күні, айы, әдісі және диапазоны"),
    "{s0}: append-only log of forecasts made before NBK decisions":
        ("{s0}: журнал прогнозов, сделанных до решений НБК; записи только добавляются",
         "{s0}: ҚРҰБ шешімдеріне дейін жасалған болжамдар журналы; жазбалар тек қосылады"),
    "{s0}: source series as supplied, never edited":
        ("{s0}: исходный ряд в полученном виде, без правок", "{s0}: алынған күйіндегі бастапқы қатар, түзетілмеген"),
})
# ------------------------------------------------------------------ D96: the authors' analysis of the Reality Check
TEXT.update({
    "Authors' analysis": ("Анализ авторов", "Авторлардың талдауы"),
    "On {d0} the NBK kept the base rate at {n0}%. Our frozen forecast gave Hold {s0}, Decrease {s1} and Increase {s2}, so "
    "the most likely class matched the outcome. The outcome sits exactly at the upper edge of our {n1}% interval "
    "({s3}%-{s4}%), and our expected rate of {s5}% was {n2} pp below it. On the Ranked Probability Score the Always Hold "
    "benchmark did better ({n3} against our {n4}), mostly because we put {s6} on a cut. One round cannot show that the model "
    "is reliable. We will keep scoring each logged forecast with the same rule against Always Hold; the next test is the "
    "decision of {d1}.":
        ("{d0} НБК сохранил базовую ставку на уровне {n0}\u00a0%. Наш замороженный прогноз давал: без изменений {s0}, "
         "снижение {s1}, повышение {s2}, так что самый вероятный класс совпал с исходом. Исход лежит ровно на "
         "верхней границе нашего интервала {n1}\u00a0% ({s3}\u00a0%–{s4}\u00a0%), а наша ожидаемая ставка {s5}\u00a0% была на "
         "{n2} п. п. ниже него. По ранговой вероятностной оценке эталон «Всегда без изменений» оказался лучше ({n3} против наших "
         "{n4}), главным образом потому, что мы отвели {s6} снижению. Один раунд не может показать, что модель надёжна. "
         "Мы продолжим оценивать каждый записанный прогноз по тому же правилу против «Всегда без изменений»; следующая "
         "проверка — решение {d1}.",
         "{d0} күні ҚРҰБ базалық мөлшерлемені {n0}\u00a0% деңгейінде сақтады. Біздің бекітілген болжам мынаны берді: өзгеріссіз "
         "{s0}, төмендету {s1}, көтеру {s2}, сондықтан ең ықтимал класс нәтижемен сәйкес келді. Нәтиже біздің "
         "{n1}\u00a0% интервалдың ({s3}\u00a0%–{s4}\u00a0%) дәл жоғарғы шегінде жатыр, ал біздің күтілетін мөлшерлеме {s5}\u00a0% "
         "одан {n2} п.т. төмен болды. Рангтік ықтималдық бағасы бойынша «Әрқашан өзгеріссіз» эталоны жақсырақ болды ({n3}, "
         "біздікі {n4}), негізінен біз төмендетуге {s6} бергендіктен. Бір раунд модельдің сенімді екенін көрсете алмайды. "
         "Біз әр тіркелген болжамды сол ереже бойынша «Әрқашан өзгеріссіз» эталонымен салыстыра бағалауды жалғастырамыз; "
         "келесі сынақ — {d1} күнгі шешім."),
    "Numbers without an underline: data/processed/forecast_scores.json and docs/forecast_log.csv.":
        ("Числа без подчёркивания: data/processed/forecast_scores.json и docs/forecast_log.csv.",
         "Асты сызылмаған сандар: data/processed/forecast_scores.json және docs/forecast_log.csv."),
})
# ------------------------------------------------------------------ D97: titles that state a conclusion, source notes
_LEAN = {"a cut": ("снижения", "төмендетуге"), "a hike": ("повышения", "көтеруге")}
for _en, (_ru, _kk) in _LEAN.items():
    TEXT[f"The policy pressure score leans towards {_en}, but its band includes zero"] = (
        f"Индекс давления на ставку склоняется в сторону {_ru}, но его полоса включает ноль",
        f"Мөлшерлемеге қысым индексі {_kk} бейім, бірақ оның жолағы нөлді қамтиды")
    TEXT[f"The policy pressure score leans towards {_en}, and its band does not include zero"] = (
        f"Индекс давления на ставку склоняется в сторону {_ru}, и его полоса не включает ноль",
        f"Мөлшерлемеге қысым индексі {_kk} бейім және оның жолағы нөлді қамтымайды")
for _en, _ru, _kk in (("a cut", "снижение", "төмендету"), ("a hold", "решение без изменений", "өзгеріссіз қалдыру"),
                      ("a hike", "повышение", "көтеру")):
    TEXT[f"The logged forecast makes {_en} the most likely outcome"] = (
        f"По записанному прогнозу самый вероятный исход — {_ru}", f"Тіркелген болжам бойынша ең ықтимал нәтиже — {_kk}")
for _en, _ru, _kk in (("Russia key rate", "Ключевая ставка России", "Ресейдің негізгі мөлшерлемесі"),
                      ("China policy rate", "Ставка политики Китая", "Қытайдың саясат мөлшерлемесі"),
                      ("ECB deposit rate", "Депозитная ставка ЕЦБ", "ЕОБ депозиттік мөлшерлемесі")):
    TEXT[f"The {_en} changed more often in the period than the other partner rates"] = (
        f"{_ru} менялась за период чаще, чем ставки других партнёров",
        f"{_kk} кезең ішінде басқа серіктестердің мөлшерлемелерінен жиірек өзгерді")
TEXT.update({
    "The policy pressure score leans neither towards a cut nor towards a hike":
        ("Индекс давления на ставку не склоняется ни к снижению, ни к повышению",
         "Мөлшерлемеге қысым индексі төмендетуге де, көтеруге де бейім емес"),
    "No single partner rate changed more often in the period than the others":
        ("Ни одна ставка партнёров не менялась за период чаще остальных",
         "Серіктес мөлшерлемелерінің ешқайсысы кезең ішінде басқаларынан жиірек өзгерген жоқ"),
    "The NBK base rate was above all three partner rates in every month shown":
        ("Базовая ставка НБК была выше всех трёх ставок партнёров в каждом показанном месяце",
         "ҚРҰБ базалық мөлшерлемесі көрсетілген әр айда серіктестердің үш мөлшерлемесінен де жоғары болды"),
    "Each partner rate was at or above the NBK base rate in at least one month shown":
        ("Каждая ставка партнёров хотя бы в одном показанном месяце была не ниже базовой ставки НБК",
         "Серіктестердің әр мөлшерлемесі көрсетілген айлардың кемінде бірінде ҚРҰБ базалық мөлшерлемесінен төмен болмады"),
    "The NBK base rate was above the rates of China and the ECB in every month shown, but not always above that of Russia":
        ("Базовая ставка НБК была выше ставок Китая и ЕЦБ в каждом показанном месяце, но не всегда выше ставки России",
         "ҚРҰБ базалық мөлшерлемесі көрсетілген әр айда Қытай мен ЕОБ мөлшерлемелерінен жоғары болды, бірақ Ресей "
         "мөлшерлемесінен үнемі жоғары болған жоқ"),
    "Data on {s0} usable decisions feed the model; each forecast is logged before the decision and checked against the outcome":
        ("Данные по {s0} пригодным решениям поступают в модель; каждый прогноз записывается до решения и сверяется с исходом",
         "{s0} жарамды шешімнің деректері модельге беріледі; әр болжам шешімге дейін тіркеліп, нәтижемен салыстырылады"),
    "Outcomes and scores: data/processed/forecast_scores.json.":
        ("Исходы и оценки: data/processed/forecast_scores.json.", "Нәтижелер мен бағалар: data/processed/forecast_scores.json."),
    "Numbers without an underline on this page come from {s0}.":
        ("Числа без подчёркивания на этой странице взяты из {s0}.", "Бұл беттегі асты сызылмаған сандардың дереккөзі: {s0}."),
})
# ------------------------------------------------------------------ D82: every page body, titles and script strings
from src.site_lang_text_pages import PAGES_TEXT  # noqa: E402

assert not set(PAGES_TEXT) & set(TEXT), sorted(set(PAGES_TEXT) & set(TEXT))
TEXT.update(PAGES_TEXT)

# D95: the side list of redteam.html names the limit cards; its wording is that of the card titles ("{s0} {s1} …").
for _kind in ("Caution:", "Note:"):
    for _key in [k for k in TEXT if k.startswith("{s0} {s1} ") and k.count("{") == 2]:
        TEXT.setdefault(_key.replace("{s0} {s1}", _kind), tuple(v.replace("{s0} {s1}", k) for v, k in zip(TEXT[_key], TEXT[_kind])))

# D85: shown at the top of the page, in the chosen language, when its language file cannot be loaded; the page stays
# English. Carried in the English dictionary, because the language file itself is what is missing.
LOAD_FAILED = {"en": "The translation could not be loaded; the page stays in English.",
               "ru": "Не удалось загрузить перевод; страница остаётся на английском.",
               "kk": "Аударма жүктелмеді; бет ағылшын тілінде қалады."}
