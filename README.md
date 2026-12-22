# Worlde Panda Mini → FL Studio

![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)

![Worlde Panda Mini](screenshot.png)

Кастомный FL Studio MIDI-скрипт для контроллера **Worlde Panda Mini**.
Custom FL Studio MIDI device script for the **Worlde Panda Mini** controller.

---

## 🇷🇺 Русский

### Что это

`device_PandaMini.py` — скрипт устройства для FL Studio (20.8+, встроенный Python).
Управляет выбранным каналом, активным треком микшера, записью и активным VST.

### Управление

**Ручки**

| Ручка | CC | Функция |
|---|---|---|
| 1 | 14 | Громкость выбранного канала |
| 2 | 15 | Панорама (−1…1) |
| 3 | 16 | Pitch канала, плавно (−1…1 × `PITCH_SCALE`) |
| 4 | 17 | Delay/Echo выбранного плагина (поиск параметра по имени) |

**Фейдеры**

| Фейдер | CC | Функция |
|---|---|---|
| 1 | 3 | Громкость активного трека микшера |
| 2 | 4 | EQ Low |
| 3 | 5 | EQ Mid |
| 4 | 6 | EQ High |

**Кнопки**

| Кнопка | CC | Функция |
|---|---|---|
| MOD | 1 | Тап: запись (ждёт любую ноту) / стоп. Удержание: модуляция CC1 |
| PITCH DOWN/UP | Pitch Bend (E0) | Каналы ±; Playlist — паттерны ±; Piano Roll — Undo/Redo |

**MOD:**
- тап короче `MOD_TAP_MS` (350 мс): 1-й тап включает запись и ждёт любую ноту (клавиша или пэд запускает Play), 2-й тап — стоп;
- удержание дольше порога — модуляция, запись не переключается;
- CC1 идёт в FL нативно. В обёртке плагина `Settings → MIDI input port` оставь `---` (порт WORLDE приведёт к задвоению звука);
- при коротком тапе возможен короткий импульс модуляции 127→0.

**PITCH DOWN/UP:** Playlist — паттерны, Piano Roll — Undo/Redo, остальные окна — каналы Channel Rack по кругу.

**Пэды и клавиши** — обычные MIDI-ноты без ремапа. Кнопки PROG, CC mode, BANK и стрелки пока не назначены.

### Установка

1. Скопируй папку `Worlde Panda Mini` в `Documents\Image-Line\FL Studio\Settings\Hardware\`
   (macOS: `~/Documents/Image-Line/FL Studio/Settings/Hardware/`).
2. **Options → MIDI Settings** → выбери WORLDE → **Enable** → **Controller type: Worlde Panda Mini**.
3. Reload / Update script → в `midi_log.txt` появится `===== LOADED vX.X =====`.

### Настройка

Основные параметры в начале `device_PandaMini.py`:

| Параметр | По умолчанию | Что делает |
|---|---|---|
| `MOD_TAP_MS` | `350` | Порог тап/удержание MOD, мс |
| `PITCH_BUTTON_MODE` | `"auto"` | Режим PITCH: `auto` / `channels` / `patterns` / `undo` |
| `PITCH_SCALE` | `1.0` | Масштаб pitch |
| `LOG_TO_FILE` | `True` | Лог в `midi_log.txt` |
| `LOG_NOTES` | `True` | Логировать ноты |
| `SHOW_HINT` | `True` | Подсказки в FL |

Ручки и фейдеры — словари `KNOB_ACTIONS`, `FADER_ACTIONS`; привязки могут храниться в `faders.json` / `buttons.json`.

### Статус

- [x] Ручки, фейдеры, PITCH DOWN/UP
- [x] MOD — запись (ожидание ноты) / стоп, удержание — модуляция
- [ ] CC MODE + 4 сцены
- [ ] Банк / пресеты
- [ ] Пэды — чувствительность/нажатие
- [ ] PROG, BANK, стрелки
- [ ] GitHub README + changelog

### Лицензия

**GPL-3.0** — см. [`LICENSE`](LICENSE). Программа предоставляется «как есть».

---

## 🇬🇧 English

### What it is

`device_PandaMini.py` is an FL Studio device script (20.8+, built-in Python) for the
Worlde Panda Mini. It controls the selected channel, active mixer track and focused VST.

### Controls

**Knobs**

| Knob | CC | Function |
|---|---|---|
| 1 | 14 | Selected channel volume |
| 2 | 15 | Pan (−1…1) |
| 3 | 16 | Channel pitch, smooth (−1…1 × `PITCH_SCALE`) |
| 4 | 17 | Selected plugin Delay/Echo (parameter matched by name) |

**Faders**

| Fader | CC | Function |
|---|---|---|
| 1 | 3 | Active mixer track volume |
| 2 | 4 | EQ Low |
| 3 | 5 | EQ Mid |
| 4 | 6 | EQ High |

**Buttons**

| Button | CC | Function |
|---|---|---|
| MOD | 1 | Tap: record (waits for any note) / stop. Hold: CC1 modulation |
| PITCH DOWN/UP | Pitch Bend (E0) | Channels ±; Playlist — patterns ±; Piano Roll — Undo/Redo |

**MOD:**
- tap shorter than `MOD_TAP_MS` (350 ms): 1st tap arms recording and waits for any note (a key or pad starts Play), 2nd tap stops;
- hold longer than the threshold — modulation, recording is not toggled;
- CC1 goes to FL natively. Leave the plugin wrapper's `Settings → MIDI input port` at `---` (setting the WORLDE port doubles notes);
- a short tap may produce a brief modulation pulse 127→0.

**PITCH DOWN/UP:** Playlist — patterns, Piano Roll — Undo/Redo, other windows — Channel Rack channels (wrap around).

**Pads and keys** send plain MIDI notes (no remap). PROG, CC mode, BANK and arrow buttons are not mapped yet.

### Installation

1. Copy the `Worlde Panda Mini` folder to `Documents\Image-Line\FL Studio\Settings\Hardware\`
   (macOS: `~/Documents/Image-Line/FL Studio/Settings/Hardware/`).
2. **Options → MIDI Settings** → select WORLDE → **Enable** → **Controller type: Worlde Panda Mini**.
3. Reload / Update script → `midi_log.txt` shows `===== LOADED vX.X =====`.

### Configuration

Main options at the top of `device_PandaMini.py`:

| Option | Default | Purpose |
|---|---|---|
| `MOD_TAP_MS` | `350` | MOD tap/hold threshold, ms |
| `PITCH_BUTTON_MODE` | `"auto"` | PITCH mode: `auto` / `channels` / `patterns` / `undo` |
| `PITCH_SCALE` | `1.0` | Pitch scale |
| `LOG_TO_FILE` | `True` | Write `midi_log.txt` |
| `LOG_NOTES` | `True` | Log notes |
| `SHOW_HINT` | `True` | FL hint panel messages |

Knobs and faders use `KNOB_ACTIONS`, `FADER_ACTIONS`; bindings may be stored in `faders.json` / `buttons.json`.

### Status

- [x] Knobs, faders, PITCH DOWN/UP
- [x] MOD — record (waits for a note) / stop, hold — modulation
- [ ] CC MODE + 4 scenes
- [ ] Bank / presets
- [ ] Pads — velocity/aftertouch
- [ ] PROG, BANK, arrows
- [ ] GitHub README + changelog

### License

**GPL-3.0** — see [`LICENSE`](LICENSE). Provided "as is".
