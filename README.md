# Worlde Panda Mini → FL Studio

A custom FL Studio MIDI device script for the **Worlde Panda Mini** controller.
Кастомный MIDI-скрипт устройства для контроллера **Worlde Panda Mini** во FL Studio.

![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)

![Worlde Panda Mini](screenshot.png)

*Worlde Panda Mini — компактный MIDI-контроллер · compact MIDI controller*

---

## 🇷🇺 Русский

### О скрипте

`device_PandaMini.py` — это device-скрипт для FL Studio, который превращает
Worlde Panda Mini в удобный пульт управления выбранным каналом и активным
треком микшера. Скрипт написан на Python и использует официальный FL Studio
MIDI Scripting API (`device`, `channels`, `mixer`, `transport`, `plugins`, `ui`).

В отличие от «generic controller» + Link to controller, здесь логика живёт
внутри скрипта: плавные значения, «умная» запись с автостартом и подробный
лог всех входящих MIDI-сообщений.

### Возможности

**Ручки**

| Ручка | CC | Функция |
|---|---|---|
| 1 | 14 | Громкость выбранного канала |
| 2 | 15 | Панорама выбранного канала (−1…1) |
| 3 | 16 | Pitch выбранного канала, плавно (−1…1 × `PITCH_SCALE`) |
| 4 | 17 | Delay/Echo выбранного плагина (поиск параметра по имени) |

Ручка 4 ищет в плагине выбранного канала параметр с подходящим именем
(`delay mix`, `echo mix`, `delay`, `echo`, `mix`, `w/p`, `feedback` — по
приоритету) и меняет его значение 0…100%. Набор параметров зависит от
плагина; если подходящий не найден, скрипт пишет список параметров канала
в `midi_log.txt`.

**Фейдеры**

| Фейдер | CC | Функция |
|---|---|---|
| 1 | 3 | Громкость активного (выделенного) трека микшера |
| 2 | 4 | EQ Low активного трека |
| 3 | 5 | EQ Mid активного трека |
| 4 | 6 | EQ High активного трека |

EQ работает через `mixer.setEqGain(track, band, 0…1)`, полосы 0/1/2,
диапазон примерно ±18 дБ.

**Кнопки**

| Кнопка | CC | Функция |
|---|---|---|
| MOD | 1 | Запись: 1-е нажатие — arm, 2-е — стоп записи и воспроизведения |

Логика кнопки **MOD**:

1. Нажал **MOD** → включилась запись (arm).
2. Нажал первую клавишу → автоматически стартует **Play**, ноты пишутся.
3. Нажал **MOD** ещё раз → запись выключается и воспроизведение останавливается.

**Пэды и клавиши** отправляют обычные MIDI-ноты без ремапа — их можно
назначать в FL как обычно.

Кнопки **PROG**, **CC mode**, **BANK**, **Pitch ▲▼**, стрелки при проверке
не отправляли MIDI-сообщений (это локальные функции клавиатуры), поэтому
в скрипте они не задействованы.

### Требования

- FL Studio 20.8+ (рекомендуется 21+), Windows или macOS.
- Worlde Panda Mini, подключённый по USB и включённый как MIDI-вход.
- Скрипт использует только встроенный Python FL Studio — ставить Python
  отдельно не нужно.

### Установка

1. Скопируй папку `Worlde Panda Mini` (с `device_PandaMini.py`) в:
   - **Windows:** `Documents\Image-Line\FL Studio\Settings\Hardware\`
   - **macOS:** `~/Documents/Image-Line/FL Studio/Settings/Hardware/`
2. В FL Studio открой **Options → MIDI Settings**.
3. Выбери Worlde Panda Mini в списке входов.
4. Включи вход (**Enable**) и назначь ему скрипт:
   **Controller type → Worlde Panda Mini**.
5. Нажми **Update script** (или перезапусти FL Studio).
6. В логе `midi_log.txt` появится строка `===== LOADED vX.X =====` —
   значит, скрипт загрузился.

### Настройка

Основные параметры — в начале `device_PandaMini.py`:

| Параметр | По умолчанию | Что делает |
|---|---|---|
| `LEARN` | `True` | Подробный вывод в консоль и лог |
| `LOG_TO_FILE` | `True` | Писать лог в `midi_log.txt` |
| `LOG_NOTES` | `True` | Логировать приходящие ноты |
| `SHOW_HINT` | `True` | Показывать подсказки в hint-панели FL |
| `PAN_BIPOLAR` | `True` | Панорама −1…1 (иначе 0…1) |
| `PITCH_SCALE` | `1.0` | Масштаб pitch (1.0 — весь диапазон) |
| `DEBUG_PITCH` | `True` | Логировать фактические значения pitch |

Назначения ручек и фейдеров задаются словарями `KNOB_ACTIONS` и
`FADER_ACTIONS`. Дополнительно можно сохранять привязки в JSON:
`faders.json` и `buttons.json` (создаются автоматически при захвате).

### Логи и диагностика

- Все необработанные MIDI-сообщения пишутся в `midi_log.txt`.
- Если параметр плагина не найден, скрипт выводит список параметров канала
  (`===== PARAMS канал N =====`) — по нему можно выбрать точное имя.
- При старте в логе видно версию: `===== LOADED vX.X =====`.

### Статус

- [x] Ручка 1 — громкость
- [x] Ручка 2 — панорама
- [x] Ручка 3 — pitch (плавно)
- [x] Ручка 4 — Delay/Echo параметра плагина (поиск по имени)
- [x] Фейдер 1 — громкость активного трека
- [x] Фейдеры 2–4 — EQ Low/Mid/High
- [x] Кнопка MOD — запись: arm → авто-Play → стоп
- [ ] Остальные кнопки (CC mode, BANK, PROG, Pitch, стрелки)
- [ ] Пэды (ремап/банки)

### Лицензия

Проект распространяется под **GNU General Public License v3.0 (GPL-3.0)**.
Полный текст — в файле [`LICENSE`](LICENSE).

Это значит: скрипт можно свободно использовать, изучать, изменять и
распространять, но производные работы тоже должны быть открыты под GPL-3.0.
Программа предоставляется «как есть», без каких-либо гарантий.

Официальный текст лицензии: <https://www.gnu.org/licenses/gpl-3.0.html>

---

## 🇬🇧 English

### About

`device_PandaMini.py` is an FL Studio device script that turns the **Worlde
Panda Mini** into a compact controller for the selected channel and the active
mixer track. It is written in Python and uses the official FL Studio MIDI
Scripting API (`device`, `channels`, `mixer`, `transport`, `plugins`, `ui`).

Unlike a generic controller + "Link to controller" setup, the logic lives in
the script: smooth parameter handling, smart recording with auto-start, and a
detailed log of every incoming MIDI message.

### Features

**Knobs**

| Knob | CC | Function |
|---|---|---|
| 1 | 14 | Selected channel volume |
| 2 | 15 | Selected channel pan (−1…1) |
| 3 | 16 | Selected channel pitch, smooth (−1…1 × `PITCH_SCALE`) |
| 4 | 17 | Delay/Echo of the selected plugin (parameter matched by name) |

Knob 4 looks for a parameter with a matching name inside the selected
channel's plugin (`delay mix`, `echo mix`, `delay`, `echo`, `mix`, `w/p`,
`feedback` — in priority order) and sets it to 0…100%. The available
parameters depend on the plugin; if none matches, the script dumps the
channel's parameter list to `midi_log.txt`.

**Faders**

| Fader | CC | Function |
|---|---|---|
| 1 | 3 | Active (selected) mixer track volume |
| 2 | 4 | Active track EQ Low |
| 3 | 5 | Active track EQ Mid |
| 4 | 6 | Active track EQ High |

EQ uses `mixer.setEqGain(track, band, 0…1)`, bands 0/1/2, roughly ±18 dB.

**Buttons**

| Button | CC | Function |
|---|---|---|
| MOD | 1 | Record: 1st press arms, 2nd press stops record + playback |

**MOD** behaviour:

1. Press **MOD** → recording is armed.
2. Play the first note → **Play** starts automatically and notes are recorded.
3. Press **MOD** again → recording stops and playback stops.

**Pads and keys** send plain MIDI notes with no remapping — map them in FL as
usual.

The **PROG**, **CC mode**, **BANK**, **Pitch ▲▼** and arrow buttons did not send
any MIDI messages during testing (they are local keyboard functions), so they
are not mapped in the script.

### Requirements

- FL Studio 20.8+ (21+ recommended), Windows or macOS.
- Worlde Panda Mini connected over USB and enabled as a MIDI input.
- Uses FL Studio's built-in Python — no separate Python install required.

### Installation

1. Copy the `Worlde Panda Mini` folder (with `device_PandaMini.py`) into:
   - **Windows:** `Documents\Image-Line\FL Studio\Settings\Hardware\`
   - **macOS:** `~/Documents/Image-Line/FL Studio/Settings/Hardware/`
2. In FL Studio open **Options → MIDI Settings**.
3. Select Worlde Panda Mini in the input list.
4. **Enable** the input and set **Controller type → Worlde Panda Mini**.
5. Click **Update script** (or restart FL Studio).
6. `midi_log.txt` should contain `===== LOADED vX.X =====`, confirming the
   script is loaded.

### Configuration

Main options are at the top of `device_PandaMini.py`:

| Option | Default | Purpose |
|---|---|---|
| `LEARN` | `True` | Verbose console/file logging |
| `LOG_TO_FILE` | `True` | Write the log to `midi_log.txt` |
| `LOG_NOTES` | `True` | Log incoming notes |
| `SHOW_HINT` | `True` | Show hints in FL's hint panel |
| `PAN_BIPOLAR` | `True` | Pan −1…1 (otherwise 0…1) |
| `PITCH_SCALE` | `1.0` | Pitch scale (1.0 = full range) |
| `DEBUG_PITCH` | `True` | Log actual pitch values |

Control assignments live in the `KNOB_ACTIONS` and `FADER_ACTIONS` dicts.
Bindings can additionally be persisted to `faders.json` and `buttons.json`
(created automatically during capture).

### Logging & troubleshooting

- All unhandled MIDI messages are written to `midi_log.txt`.
- If a plugin parameter is not found, the script dumps the channel's parameter
  list (`===== PARAMS channel N =====`) so you can pick the exact name.
- The log shows the loaded version at startup: `===== LOADED vX.X =====`.

### Status

- [x] Knob 1 — volume
- [x] Knob 2 — pan
- [x] Knob 3 — pitch (smooth)
- [x] Knob 4 — plugin Delay/Echo parameter (matched by name)
- [x] Fader 1 — active track volume
- [x] Faders 2–4 — EQ Low/Mid/High
- [x] MOD button — record: arm → auto-Play → stop
- [ ] Remaining buttons (CC mode, BANK, PROG, Pitch, arrows)
- [ ] Pads (remap/banks)

### License

This project is released under the **GNU General Public License v3.0
(GPL-3.0)**. The full text is in the [`LICENSE`](LICENSE) file.

You are free to use, study, modify and redistribute the script, but derivative
works must also be open source under GPL-3.0. The software is provided "as is",
without warranty of any kind.

Official license text: <https://www.gnu.org/licenses/gpl-3.0.html>
