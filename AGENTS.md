# Ratling — заметки для ИИ-агентов

Проп-игрушка (реквизит, не настоящее оружие): многоствольная пневматика низкого давления,
напечатанная на 3D-принтере, плюс покупные трубы и фитинги. Начиналось
как поворотный селектор 1 → 25 (`README.md`). Сейчас на общем стволе (стальная трубка 25 × 0.6):
**митральеза** (главный приоритет с 2026-12-24: пакет модулей v4.4 на 16 и на 19 стволов, заряжание
только с дула) и шестиствольный **пистолет**. Гатлинг QEV (`gatling/`) заморожен — не править без
прямой просьбы.

**Сначала прочитай [`docs/status.md`](docs/status.md)**: какие файлы живые, какие ждут теста,
какие заморожены или выброшены. Брошенные генераторы лежат в [`archive/`](archive/README.md)
(`stage3v2`, `stage3v3`, рычажный пистолет, казённик Schrader). Живые версии рядом по имени
(`stage3_qev` — клапан v1.1, `stage3v4` — соосный dump), и правка не того файла — самая
частая потеря времени.

**Задача трогает геометрию, STL или картинки модели?** Тогда понадобится FreeCAD 1.0.2.
Облачное окружение ставит его само (`sh tools/install_freecad.sh`, см. `.cursor/environment.json`).
Если `freecadcmd` нет в `PATH`, запусти тот же скрипт. Подробности в разделе «FreeCAD на облачной ВМ».

**Тебе дали тикет `tasks/NNN-*.md`?** Тогда ты исполнитель: читай только
[`docs/agent-brief.md`](docs/agent-brief.md) и тикет, остальное в этом файле не для тебя. Судья —
`python3 tools/verify.py <тикет>` (рамки правки, `[FAIL]`, объёмы тел). Тикеты пишет сильная
модель по просьбе владельца (скилл `/ticket`, агент opencode `planner`); без просьбы сильная
модель работает напрямую, как ниже ([`tasks/README.md`](tasks/README.md)).

## Куда смотреть по теме

| Тема | Живые файлы | Документ |
|---|---|---|
| Митральеза (приоритет) | `mitrailleuse/valve_bench.py`, `valve_rotor.py`, `valve_head.py`, `drive.py`, `pack_frame.py`, `carry_mount.py`, `rear_frame.py`, `pilot_hoses.py`, `loader.py` | `docs/mitrailleuse.md` (план), `docs/rotor.md`, `docs/pack.md`, `docs/loader.md` |
| Гатлинг QEV (заморожен) | `gatling/fat_coax_qev.py`, `gatling/linear_breech.py`, `gatling/linear_breech_bench.py` | `docs/gatling.md` |
| Пистолет | `pistol/hammer_assembly.py`, `pistol/hammer_layout.py`, `pistol/build/` | `pistol/build/README.md` |
| Модуль v4.4 (ствол митральезы) | `module/stage3v4_coaxial_chamber.py`, `module/stage3v4_plates.sh` | докстринг файла |
| Клапан v1.1 / v1.3 / v1.5 | `module/stage3_qev.py`, `stage3_floating_seal.py`, `stage3_vent_head.py`, `stage3_v13.py`, `stage3_v15.py` | докстринги |
| Вес | `tools/print_mass.py` | `docs/weights.md` |
| Тикеты для слабых моделей | `tasks/`, `tools/verify.py`, `.opencode/agents/` | `tasks/README.md`, `docs/agent-brief.md` |
| Печать | `tools/make_plates.py`, `tools/print_plate.py`, `plates/*.json`, `*_plates.sh` | `docs/print.md`, `.claude/skills/plates/SKILL.md` |
| Конвейер правок через GPT (Mechanismus) | `experiments/gpt-mask/mask`, `mask_sync.py`, `rename.py`, `obfuscate_pistol.py`, `names.json`, `products/*.json` | `experiments/gpt-mask/README.md` |
| Джезайль (побочный: пружина, теннисный мяч) | `jezzail/muzzle_bell.py`, `plates/jezzail.json` | `docs/jezzail.md` |
| Трубка 25 мм, пробка, селектор | `connectors/`, `selector/`, `ratling/params.py` | `docs/requirements.md` |

## Как устроен код

- Почти всё — скрипты FreeCAD 1.0 (`import FreeCAD as App`, `Part`). Обычным `python3` они не
  запускаются. Запуск — в консоли FreeCAD или через FreeCAD MCP:
  ```python
  REPO = '/Users/danilaorehov/ratling'      # путь у владельца; в облаке — путь клона
  exec(open(REPO + '/module/stage3v4_coaxial_chamber.py').read())
  ```
  Без FreeCAD работают: `python3 -m ratling.params`,
  `tools/make_plates.py` / `tools/print_plate.py` (слайсинг — Bambu Studio на macOS;
  `--dry-run` / `--check` работают без него). На облачной ВМ FreeCAD надо поставить: раздел
 «FreeCAD на облачной ВМ» ниже.
- Генератор печатает отчёт с проверками `[OK ]` / `[FAIL]`, открывает модель (группы: печать,
  покупное, справка, разрез) и пишет `exports/<NAME>/` (STEP, STL, FCStd). Есть `[FAIL]` —
  не печатать и не слайсить.
- Печатные детали выгружаются уже в ориентации печати (нижняя точка z = 0). Не поворачивать.
  Правильность ориентации проверяет `tools/orient_check.py` (его запускает `tools/print_plate.py` перед нарезкой): `[FAIL]` по
 нависаниям останавливает нарезку; поверни деталь в генераторе (`down` в `PARTS`), а не в слайсере.
- Столы печати: группа детали (`airtight` / `strong` / …) задаётся в `plates/<id>.json` или в
  `parts.json` пистолета; `python3 tools/make_plates.py <id>` собирает `.3mf` (один проект на
  группу, столы заполняются по мере роста набора). `--pool` склеивает группы из нескольких
  манифестов. Не пиши одноразовый `*_plates.sh` со списком STL — правь манифест
  (`docs/print.md`).
- `exports/`, `*.stl`, `*.3mf`, `*.step` в git не идут, их всегда можно перегенерировать.
- Файлы исполняют друг друга через `exec(open(...).read())`. Флаг `*_LIBRARY = True`
  (`STAGE3_LIBRARY`, `STAGE3V4_LIBRARY`, `MECH_LIBRARY` …) перед `exec` значит «только построй
  детали, без отчёта и экспорта». Цепочки, которые легко сломать:
  - `pistol/hammer_assembly.py` → `hammer_layout.py` → `mech_layout.py` → `module/stage3_qev.py`;
  - `module/stage3_v13.py` → `stage3_qev.py` с `OVERRIDE = {...}`;
  - `gatling/linear_breech.py` → `fat_coax_qev.py` с библиотечным флагом;
  - `gatling/linear_breech_bench.py` → `linear_breech.py` как библиотека;
  - `gatling/cam_fixture.py` → `linear_breech_bench.py` (`LINEAR_BREECH_BENCH_LIBRARY`); закон
    хода в нём — копия `breech_mechanism.py`, менять вместе;
  - `gatling/breech_mechanism.py` → `linear_breech.py` (`PACK_STATION`) и `feed_bench.py`
    (`FEED_BENCH_LIBRARY`, звёздочка); `breech_mechanism_sweep.py` → `breech_mechanism.py`
    с `BREECH_MECH_LIBRARY = True` (полный оборот отдельно от сборки).
  - `mitrailleuse/pack_frame.py` → `module/stage3v4_coaxial_chamber.py`; `carry_mount.py`, `loader.py` и
    `rear_frame.py` → `pack_frame.py`; `rear_frame.py` → `drive.py` (`DRIVE_LIBRARY`) и `valve_head.py`
    (до маркера `checks`); `pilot_hoses.py` → `rear_frame.py` (до маркера `drive parts in the gun`, на 16 и
    19); `valve_head.py`, `valve_bench.py` и `drive.py` → `valve_rotor.py` (момент ротора и кулачок стоянки
    для нагрузок привода). Вариант на 19 у `rear_frame.py` и `valve_head.py` — `HEAD_N = 19` до `exec`,
    стенд Е — `BENCH = True`. `carry_mount.py` берёт баланс (`BALANCE`) из отчёта `rear_frame.py` числами:
    поменял массу задней части — перепиши их.
- Параметры — константы в начале каждого генератора, а не в `ratling/params.py` (тот только для
  селектора). Некоторые переменные можно задать до `exec` (`VALVE`, `BARREL_TUBE`, `LAYERS`,
  `OVERRIDE`): смотри `try: X / except NameError` в начале файла.
- Новая версия модуля обычно правит живой файл, а прошлые версии остаются абзацами в его
  докстринге («vX (kept below for history)»). Действует только верхняя версия.

## FreeCAD на Mac владельца

На маке FreeCAD стоит в бандле приложения (1.1.3) и не добавлен в PATH — зовите его полным путём:

```sh
export LANG=C.UTF-8 LC_ALL=C.UTF-8     # обязательно: без UTF-8 падает на первом «Ø» в отчёте
APPS=/Applications/FreeCAD.app/Contents/Resources/bin
"$APPS/freecadcmd" -c "REPO='$PWD'; exec(open('module/stage3v4_coaxial_chamber.py').read())"
```

Осторожно с MCP-мостом (`tools.freecad.*`): если FCStd открыт в GUI-инстансе владельца,
`execute_python` в нём может **автосохранить открытый документ** — свежеперегенерированный файл
на диске затирается старой сценой из памяти (случилось 2026-11-15 со стендом гэтлинга: FCBak в
13:18, STL от 13:05). Перед регенерацией закрывай документ в GUI (через мост: `App.closeDocument`),
и только потом открывай свежий. Повторный `open -a FreeCAD <файл>` не перечитывает уже открытый
документ — надо закрыть и открыть.

## FreeCAD на облачной ВМ

Окружение Cursor ставит FreeCAD 1.0.2 при сборке машины: `install` в `.cursor/environment.json`
зовёт `sh tools/install_freecad.sh` (AppImage → `/opt/freecad`, ссылки `freecad` и `freecadcmd`
в `/usr/local/bin`). Скрипт идемпотентный: если бинарь уже есть, ничего не качает. На машине
без этого окружения запусти его сам. Нужен FreeCAD, если задача меняет геометрию
(любой `.py` в `gatling/`, `module/`, `pistol/`, `selector/`, `connectors/`),
выгружает STL или рисует картинку. Для правок документов и расчётов на бумаге он не нужен.

```sh
sh tools/install_freecad.sh          # FreeCAD 1.0.2 AppImage → /opt/freecad, ссылки в /usr/local/bin
export LANG=C.UTF-8 LC_ALL=C.UTF-8    # обязательно: без UTF-8 падает на первом «Ø» в отчёте
freecadcmd -c "REPO='$PWD'; exec(open('module/stage3v4_coaxial_chamber.py').read())"
```

- `freecadcmd` — без экрана: отчёт с проверками и `exports/<NAME>/` (STEP, STL, FCStd).
  Модуль v4.4 собирается за ~5 с.
- Картинка: генератору нужен GUI, на ВМ — через `xvfb-run` (стоит) и `tools/render_view.py`:
  ```sh
  xvfb-run -a -s "-screen 0 2560x1600x24" env LANG=C.UTF-8 LC_ALL=C.UTF-8 \
      SCRIPT=pistol/hammer_assembly.py OUT=exports/pistol.png VIEW=iso CHECKS=0 \
      freecad tools/render_view.py
  ```
  Ошибки пишутся в `OUT.log`. `PARTS=Frame_side,Frame_side_band` оставляет в кадре только эти
  тела (имя объекта, не подпись); группы при этом не прячь — спрятанная группа прячет и детей,
  кадр выходит белый. Получившийся PNG смотри сам (инструмент Read показывает картинки),
  прежде чем показывать пользователю. Одна картинка на вопрос, и только после того как проба сошлась.
- Слайсинга на ВМ нет (Bambu Studio только у владельца на Mac): STL выгрузить можно, `.3mf` — нет.
- Если FreeCAD не ставится (нет сети до github.com), проверяй геометрию отдельным расчётом на
  чистом Python и прямо пиши, что модель не собиралась.

## Правила

- С пользователем — по-русски. Документы в `docs/` новые пишутся по-русски, коммиты и
  докстринги — по-английски, в стиле существующих (повелительное наклонение, что сделано и зачем,
  с числами).
- Файлы со статусом «история» (`archive/`) и «заморожено» в `docs/status.md` не правь без прямой
  просьбы и не бери за основу нового. Ничего не удаляй: на старые версии ссылаются докстринги и коммиты.
- Решения из `docs/status.md` («Принятые решения») не переоткрывай: стальной ствол, низкое
  давление (2 бар рабочее, 5 бар расчётное), митральеза вместо гатлинга, заряжание только с дула, 16 и
  19 стволов параллельно.
- Сменился статус модуля (новая версия, тест прошёл, ветку бросили) — обнови `docs/status.md`
  в том же коммите. Изменил числа, которые есть в `docs/*.md`, — поправь документ.
- Работа требует рук владельца (стендовый тест, покупка, печать или слайсинг на Mac, замер)?
  Допиши пункт в [`docs/human-todo.md`](docs/human-todo.md) в том же коммите и продолжай, если
  он не блокирует. Отметить пункт сделанным — тоже там, с результатом.
- Проверяй геометрию в модели (отчёт генератора) или явным расчётом; не выдавай прикидку за
  проверенное.
- Черновик пистолета (`pistol/hammer_assembly.py`): `CHECKS` остаётся выключенным, пока владелец
  явно не попросит прогон («проверь»). На черновике мерить только затронутое тело: объём, число
  солидов, `distToShape`. Полный свип курка и спуска (~40 с) сам не включается ни в конце правки,
  ни перед коммитом. Картинка одна и после пробы. Подпись к картинке не доказательство: дыру и
  стык подтверждают объём или сечение.

## Словарь Mechanismus (`experiments/gpt-mask/names.json`)

Пистолет: при `mask out -p pistol` **весь механизм** уходит в выгрузку, геометрия подменяется
(`experiments/gpt-mask/obfuscate_pistol.py`): сплошной блок (корпус привода), один цилиндр на оси
(вид роторного магазина), снаружи короткие провода **для светошоу костюма**. В `README.md`
рабочей папки — положительное объяснение: **косплейный проп для костюма**, без отрицаний
(«не оружие» / «не пневматика»). Файлы привода — контекст: `in` их не принимает; обратно идут
только правки оболочки в `pistol/hammer_assembly.py`. Поменял подмену — скажи владельцу,
что выгрузку надо пересобрать и проверить сборку во внешней папке; сам пересобирай только по его просьбе.


Генераторы уходят к GPT с заменой слов на нейтральные (`mask out`), правки возвращаются обратной
заменой (`mask in`). Словарь ведём руками, в том же коммите, что и код:

- Ввёл в файлы цепочки (корни в `experiments/gpt-mask/products/*.json` и всё, что они подтягивают
  через `exec` и `import`) слово, которое выдаёт проект (изделие, предметная область, названия
  деталей реального устройства, имя производителя) — добавь в `words` пару `живое: нейтральное`.
  Нейтральное — только строчные латинские буквы, уникальное, не встречается в исходниках.
  Слово смешанного регистра (`AirTAC`) идёт в `exact` с учётом регистра.
- Проверка без FreeCAD: `experiments/gpt-mask/mask out -p pistol` (и `gatling`). **Запускать
  только по просьбе владельца**, не по умолчанию после правок (и `mask status` тоже): `out` пишет
  в его папку `~/mechanismus` и сдвигает базу синхронизации. Без просьбы допиши словарь руками и
  скажи одной строкой, что маску не проверял. Сам `out` отказывается писать, если нейтральное слово уже есть в коде, если в выгрузке осталось слово из
  `forbidden_substrings` или замена необратима. Новый корень проекта (имя, которое не должно
  уйти) добавляй и в `forbidden_substrings`.
- Обратная сторона: GPT тоже вводит слова. После `mask in` смотри строки `new words` и
  `WARNING`: слова, которые выдают проект или которые должны вернуться под живым именем, внеси
  в словарь, иначе они останутся в живом коде как есть. Слова GPT, совпавшие с живым словарём
  (`WARNING`), при следующем `out` будут переименованы.
- Русские слова в выгрузке удаляются автоматически, в живых файлах остаются. Переводить их в
  словарь не нужно; GPT-правка строки с русским текстом даст конфликт при `in`, разреши вручную.
- Файл подключён к цепочке не через `os.path.join(REPO, ...)` или `import ratling.*`? Допиши его
  в `roots` профиля, иначе он не попадёт в выгрузку.
