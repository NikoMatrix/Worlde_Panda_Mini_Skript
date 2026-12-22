# -*- coding: utf-8 -*-
# name= Worlde Panda Mini
# url=
#
# Worlde Panda Mini -> FL Studio device script
# v2.21 — MOD (CC1): короткий тап = запись (ждёт любую ноту) / стоп, удержание = модуляция
#   ручка 1 (CC14) -> громкость выбранного канала        [скрипт]
#   ручка 2 (CC15) -> панорама выбранного канала         [скрипт]
#   ручка 3 (CC16) -> pitch выбранного канала, плавно    [скрипт]
#   ручка 4 (CC17) -> delay/echo выбранного плагина      [скрипт, тест]
#   фейдеры 1-4 (CC3-6) -> громкость / EQ Low/Mid/High   [скрипт]
#   MOD (CC1) -> тап: запись (ждёт любую ноту) / стоп; удержание: модуляция  [скрипт+нативно]
#   PITCH DOWN/UP -> каналы; в Playlist — паттерны; в Piano Roll — Undo/Redo  [скрипт]
#   остальное      -> в лог midi_log.txt

import os
import json
import time
import device
import mixer
import transport
import midi
import channels
import plugins
import patterns
import general
import ui

# ---------------------------------------------------------------------------
# НАСТРОЙКИ
# ---------------------------------------------------------------------------

LEARN = True
LOG_TO_FILE = True
LOG_NOTES = True
SHOW_HINT = True

BASE_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Image-Line",
                        "FL Studio", "Settings", "Hardware", "Worlde Panda Mini")
LOG_PATH = os.path.join(BASE_DIR, "midi_log.txt")
FADER_CONFIG_PATH = os.path.join(BASE_DIR, "faders.json")
BUTTON_CONFIG_PATH = os.path.join(BASE_DIR, "buttons.json")

# Панорама: True = -1..1 (центр 0), False = 0..1 (центр 0.5)
PAN_BIPOLAR = True

# Pitch: нормализованное значение -1..1 (как pan), умноженное на PITCH_SCALE.
# 1.0 = полный диапазон канала; 0.25 = примерно +/-12 полутонов
PITCH_SCALE = 1.0

# Писать в лог значения pitch (для проверки плавности)
DEBUG_PITCH = True

# Имена параметров плагина для поиска (порядок важен: первое совпадение выигрывает)
DELAY_NAMES = ["delay mix", "echo mix", "delay", "echo", "mix", "w/p", "feedback"]
CUTOFF_NAMES = ["cutoff", "filter freq", "filter frequency", "freq", "frequency"]
RESO_NAMES = ["resonance", "reso", "filter q"]

# ---------------------------------------------------------------------------
# КАРТА РУЧЕК
# ---------------------------------------------------------------------------

KNOB_ACTIONS = {
    14: "channel_volume",     # ручка 1
    15: "channel_pan",        # ручка 2
    16: "channel_pitch",      # ручка 3
    17: "plugin_delay",       # ручка 4
}

# Фейдеры: CC -> (функция, номер трека / полоса эквалайзера)
# 0 = Master, 1.. = Insert-треки, "active" = выделенный трек
FADER_ACTIONS = {
    3: ("mixer_volume", "active"),   # фейдер 1 -> громкость активного трека
    4: ("mixer_eq", 0),              # фейдер 2 -> EQ Low
    5: ("mixer_eq", 1),              # фейдер 3 -> EQ Mid
    6: ("mixer_eq", 2),              # фейдер 4 -> EQ High
}

# Захват больше не нужен: все фейдеры известны.
FADER_CAPTURE = []

# Кнопки: CC / Program Change -> действие
# MOD (CC1) не назначена — скрипт её не перехватывает, CC1 идёт в FL нативно.
BUTTON_ACTIONS = {
    # 1: "record",      # MOD (CC1) -> запись вкл/выкл (вернуть, если понадобится)
}
BUTTON_PC_ACTIONS = {}    # Program number -> action
# LISTEN: True = только слушаем кнопки (ничего не назначаем)
LISTEN_MODE = False
BUTTON_CAPTURE = False    # авто-захват выключен
BUTTON_CAPTURE_ACTION = "record"

# Запись включена (arm), Play стартует с первой ноты
REC_ARMED = False

# MOD (CC1): кнопка шлёт 127 при нажатии и 0 при отпускании; CC1 всегда идёт
# в FL нативно (модуляция в активном VST). Скрипт только замеряет длительность:
#   короткий тап (< MOD_TAP_MS) -> переключатель записи: нажал — запись (ждёт любую ноту), нажал — стоп
#   удержание (>= MOD_TAP_MS)  -> ничего не переключает, работает модуляция
MOD_TAP_MS = 350        # мс: порог "тап / удержание"
MOD_PRESSED = False     # MOD сейчас зажата
MOD_PRESS_T = 0.0       # время нажатия (time.monotonic)

# PITCH DOWN/UP = переключение канала в Channel Rack или паттерна.
# Режим "auto": если активно окно Playlist или Piano Roll — листаем паттерны,
# в остальных окнах (Channel Rack, плагин, микшер...) — каналы.
PITCH_BUTTON_MODE = "auto"   # "auto" | "channels" | "patterns" | "undo"
# Что делают кнопки в каждом активном окне (режим "auto"):
#   2 = Playlist, 3 = Piano Roll; всё остальное -> "channels"
PITCH_WINDOW_ACTIONS = {
    2: "patterns",   # Playlist -> паттерны
    3: "undo",       # Piano Roll -> Undo/Redo
}
PB_THRESHOLD = 0.08     # порог (доля от 1.0) для определения нажатия
PB_DIR = 0              # 1 = PITCH UP зажат, -1 = PITCH DOWN зажат, 0 = отпущено


def _load_faders():
    global FADER_ACTIONS, FADER_CAPTURE
    try:
        with open(FADER_CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in data.items():
            FADER_ACTIONS[int(k)] = (v[0], v[1])
    except Exception:
        pass
    assigned = set()
    for act, tgt in FADER_ACTIONS.values():
        if act == "mixer_eq":
            assigned.add(tgt)
    FADER_CAPTURE = [(a, t) for (a, t) in FADER_CAPTURE if t not in assigned]


def _save_faders():
    try:
        with open(FADER_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump({str(k): [v[0], v[1]] for k, v in sorted(FADER_ACTIONS.items())},
                      f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("FADER CONFIG SAVE ERROR:", e)


def _load_buttons():
    global BUTTON_ACTIONS, BUTTON_PC_ACTIONS, BUTTON_CAPTURE
    try:
        with open(BUTTON_CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in data.get("cc", {}).items():
            BUTTON_ACTIONS[int(k)] = v
        for k, v in data.get("pc", {}).items():
            BUTTON_PC_ACTIONS[int(k)] = v
    except Exception:
        pass
    if BUTTON_ACTIONS or BUTTON_PC_ACTIONS:
        BUTTON_CAPTURE = False


def _save_buttons():
    try:
        with open(BUTTON_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump({"cc": {str(k): v for k, v in sorted(BUTTON_ACTIONS.items())},
                       "pc": {str(k): v for k, v in sorted(BUTTON_PC_ACTIONS.items())}},
                      f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("BUTTON CONFIG SAVE ERROR:", e)

_dumped_params = set()

# ---------------------------------------------------------------------------
# ЛОГ
# ---------------------------------------------------------------------------

def _write_raw(text):
    if not LOG_TO_FILE:
        return
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception as e:
        print("LOG ERROR:", e)


def _log(text):
    if not LEARN:
        return
    line = "%s  %s" % (time.strftime("%H:%M:%S"), text)
    print(line)
    _write_raw(line)

# ---------------------------------------------------------------------------
# ПЛАГИН
# ---------------------------------------------------------------------------

def _find_param(channel_idx, names):
    try:
        count = plugins.getParamCount(channel_idx)
    except Exception as e:
        _log("PARAM COUNT ERROR: %s" % e)
        return -1
    # сначала самый приоритетный вариант имени, потом менее приоритетные
    for n in names:
        for p in range(count):
            try:
                nm = plugins.getParamName(p, channel_idx)
            except Exception:
                continue
            if not nm:
                continue
            if n in nm.lower():
                return p
    return -1


def _dump_params(channel_idx):
    if channel_idx in _dumped_params:
        return
    _dumped_params.add(channel_idx)
    try:
        count = plugins.getParamCount(channel_idx)
        lines = ["===== PARAMS канал %d =====" % (channel_idx + 1)]
        for p in range(count):
            try:
                lines.append("%3d  %s" % (p, plugins.getParamName(p, channel_idx)))
            except Exception:
                pass
        _write_raw("\n".join(lines))
        _log("PARAM DUMP: параметр не найден, список записан в лог")
    except Exception as e:
        _log("DUMP ERROR: %s" % e)


def _set_plugin_param(channel_idx, names, unit, label):
    p = _find_param(channel_idx, names)
    if p < 0:
        _dump_params(channel_idx)
        if SHOW_HINT:
            ui.setHintMsg("%s: параметр не найден" % label)
        return
    try:
        plugins.setParamValue(unit, p, channel_idx)
        if SHOW_HINT:
            ui.setHintMsg("%s: %d%% (param %d)" % (label, round(unit * 100), p))
    except Exception as e:
        _log("PARAM SET ERROR: %s" % e)

# ---------------------------------------------------------------------------
# ПРИМЕНЕНИЕ
# ---------------------------------------------------------------------------

def _apply(action, val, target=None):
    unit = val / 127.0
    idx = channels.selectedChannel()

    if action == "channel_volume":
        if idx >= 0:
            channels.setChannelVolume(idx, unit)
            if SHOW_HINT:
                ui.setHintMsg("Громкость канала %d: %d%%" % (idx + 1, round(unit * 100)))

    elif action == "channel_pan":
        if idx >= 0:
            pan = (unit * 2.0 - 1.0) if PAN_BIPOLAR else unit
            channels.setChannelPan(idx, pan)
            if SHOW_HINT:
                ui.setHintMsg("Панорама канала %d: %d" % (idx + 1, round(pan * 100)))

    elif action == "channel_pitch":
        if idx >= 0:
            value = (unit * 2.0 - 1.0) * PITCH_SCALE
            channels.setChannelPitch(idx, value)
            if DEBUG_PITCH:
                try:
                    cents = channels.getChannelPitch(idx, 2)
                except Exception:
                    cents = "err"
                _log("PITCH set=%+.4f  read_cents=%s" % (value, cents))
            if SHOW_HINT:
                ui.setHintMsg("Pitch канала %d: %+d%%" % (idx + 1, round(value * 100)))

    elif action == "plugin_delay":
        if idx >= 0:
            _set_plugin_param(idx, DELAY_NAMES, unit, "Delay/Echo")

    elif action == "mixer_volume":
        if target == "active":
            track = mixer.trackNumber()
        elif target is None:
            track = 0
        else:
            track = target
        mixer.setTrackVolume(track, unit)
        if SHOW_HINT:
            ui.setHintMsg("Громкость трека %d: %d%%" % (track, round(unit * 100)))

    elif action == "mixer_pan":
        track = 0 if target is None else target
        pan = (unit * 2.0 - 1.0) if PAN_BIPOLAR else unit
        mixer.setTrackPan(track, pan)
        if SHOW_HINT:
            ui.setHintMsg("Панорама трека %d: %d" % (track, round(pan * 100)))

    elif action == "mixer_eq":
        track = mixer.trackNumber()
        band = 0 if target is None else target
        try:
            mixer.setEqGain(track, band, unit)
        except Exception:
            try:
                mixer.setEqGain(band, unit, track)
            except Exception as e:
                _log("EQ SET ERROR: %s" % e)
                return
        if SHOW_HINT:
            db = (unit * 2.0 - 1.0) * 18.0
            names = ("Low", "Mid", "High")
            ui.setHintMsg("EQ %s (трек %d): %+.1f дБ" % (names[band] if band < 3 else "?", track, db))

# ---------------------------------------------------------------------------
# FL CALLBACKS
# ---------------------------------------------------------------------------

def _pb_channel(direction):
    """PITCH UP (+1) / PITCH DOWN (-1): следующий/предыдущий канал Channel Rack."""
    count = channels.channelCount()
    if count <= 0:
        return
    cur = channels.selectedChannel(1)      # 1 = вернуть -1, если ничего не выбрано
    if cur < 0:
        cur = 0
    idx = (cur + direction) % count        # по кругу: с последнего на первый и назад
    channels.selectOneChannel(idx)
    name = ""
    try:
        name = channels.getChannelName(idx) or ""
    except Exception:
        pass
    if SHOW_HINT:
        ui.setHintMsg("Канал %d/%d: %s" % (idx + 1, count, name))
    _log("PITCH BTN %s -> канал %d/%d (%s)"
         % ("UP" if direction > 0 else "DOWN", idx + 1, count, name))


def _pb_pattern(direction):
    """PITCH UP (+1) / PITCH DOWN (-1): следующий/предыдущий паттерн (без перехода за края)."""
    cur = patterns.patternNumber()
    try:
        maxp = patterns.patternMax()
    except Exception:
        maxp = cur
    if direction > 0:
        nxt = cur + 1 if cur < maxp else cur
    else:
        nxt = cur - 1 if cur > 1 else cur
    if nxt != cur:
        patterns.jumpToPattern(nxt)
    name = ""
    try:
        name = patterns.getPatternName(nxt) or ""
    except Exception:
        pass
    if SHOW_HINT:
        ui.setHintMsg("Паттерн %d/%d: %s" % (nxt, maxp, name))
    _log("PITCH BTN %s -> паттерн %d/%d (%s)"
         % ("UP" if direction > 0 else "DOWN", nxt, maxp, name))


def _pb_focused():
    """Индекс активного окна FL (0 микшер, 1 Channel Rack, 2 Playlist, 3 Piano Roll, 4 Browser, 5 плагин...)."""
    for w in (2, 3, 1, 5, 0, 4, 6, 7):
        try:
            if ui.getFocused(w):
                return w
        except Exception:
            pass
    return -1


def _pb_undo(direction):
    """PITCH DOWN = Undo, PITCH UP = Redo (история FL, как Ctrl+Z)."""
    label = "Redo" if direction > 0 else "Undo"
    try:
        if direction > 0:
            r = general.undoDown()   # вперёд по истории = Redo
        else:
            r = general.undoUp()     # назад по истории = Undo
    except Exception as e:
        _log("PITCH BTN UNDO ERROR: %s" % e)
        return
    if SHOW_HINT:
        ui.setHintMsg(label)
    _log("PITCH BTN %s -> %s (результат=%s)"
         % ("UP" if direction > 0 else "DOWN", label, r))


def _pb_action(direction):
    """Выбор действия по активному окну (или принудительно из PITCH_BUTTON_MODE)."""
    mode = PITCH_BUTTON_MODE
    if mode == "auto":
        win = _pb_focused()
        # Playlist (2) -> паттерны, Piano Roll (3) -> Undo/Redo, остальное -> каналы
        mode = PITCH_WINDOW_ACTIONS.get(win, "channels")
        _log("PITCH BTN: активное окно=%d -> %s" % (win, mode))
    if mode == "patterns":
        _pb_pattern(direction)
    elif mode == "undo":
        _pb_undo(direction)
    else:
        _pb_channel(direction)


def _mod_button(val):
    """MOD (CC1): короткий тап -> запись/плей вкл/выкл; удержание -> модуляция.
    Сам CC1 не глушим — он идёт в FL нативно."""
    global MOD_PRESSED, MOD_PRESS_T
    if val > 0:
        if not MOD_PRESSED:
            MOD_PRESSED = True
            MOD_PRESS_T = time.monotonic()
        return
    if not MOD_PRESSED:
        return
    MOD_PRESSED = False
    dur_ms = (time.monotonic() - MOD_PRESS_T) * 1000.0
    if dur_ms < MOD_TAP_MS:
        _log("MOD TAP (%.0f мс) -> запись (ожидание любой ноты)" % dur_ms)
        _do_button("record")
    else:
        _log("MOD HOLD (%.0f мс) -> модуляция" % dur_ms)


def _do_button(action):
    global REC_ARMED
    if action == "record":
        rec = transport.isRecording()
        if REC_ARMED or rec:
            # стоп: снимаем запись и останавливаем воспроизведение
            try:
                transport.record()      # переключает запись (вкл -> выкл)
            except Exception:
                transport.globalTransport(midi.FPT_Record, 1)
            transport.stop()
            REC_ARMED = False
            if SHOW_HINT:
                ui.setHintMsg("Запись: СТОП")
            _log("BUTTON record -> STOP (isRec=%s)" % rec)
        else:
            # тап: включаем запись и ждём любую ноту — Play стартует с первой ноты
            try:
                transport.record()
            except Exception:
                transport.globalTransport(midi.FPT_Record, 1)
            REC_ARMED = True
            if SHOW_HINT:
                ui.setHintMsg("Запись: ВКЛ — жми любую ноту")
            _log("BUTTON record -> ARM (ожидание любой ноты, isRec=%s)" % rec)
    elif action == "play":
        transport.globalTransport(midi.FPT_Play, 1)
        if SHOW_HINT:
            ui.setHintMsg("Play")
    elif action == "stop":
        transport.globalTransport(midi.FPT_Stop, 1)
        if SHOW_HINT:
            ui.setHintMsg("Stop")
    elif action == "loop":
        transport.globalTransport(midi.FPT_Loop, 1)
    elif action == "metronome":
        transport.globalTransport(midi.FPT_Metronome, 1)

def OnInit():
    _load_faders()
    _load_buttons()
    # если лог разросся — очищаем
    try:
        if LOG_TO_FILE and os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > 1000000:
            open(LOG_PATH, "w").close()
    except Exception:
        pass

    global MOD_PRESSED, MOD_PRESS_T
    MOD_PRESSED = False
    MOD_PRESS_T = 0.0

    print("=== Panda Mini: скрипт загружен (v2.21) ===")
    _write_raw("\n===== LOADED v2.21  %s =====" % time.strftime("%Y-%m-%d %H:%M:%S"))
    if FADER_CAPTURE:
        _log("ЖДУ ФЕЙДЕРЫ: " + ", ".join("EQ%d" % t for a, t in FADER_CAPTURE))
    if LISTEN_MODE:
        _log("LISTEN: жми кнопки по очереди (пауза ~1 сек), всё пишется в лог")
    elif BUTTON_CAPTURE:
        _log("ЖДУ КНОПКУ PROG (-> %s): нажми её один раз" % BUTTON_CAPTURE_ACTION)


def OnDeInit():
    print("=== Panda Mini: скрипт выгружен ===")


def OnMidiMsg(event):
    global BUTTON_CAPTURE
    if event.midiId == 0xB0:
        cc, val = event.data1, event.data2
        if cc == 1:                     # MOD — тап = запись/плей, удержание = модуляция
            _mod_button(val)
        if cc in KNOB_ACTIONS:
            _apply(KNOB_ACTIONS[cc], val)
            event.handled = True
            return
        if cc in FADER_ACTIONS:
            action, target = FADER_ACTIONS[cc]
            _apply(action, val, target)
            event.handled = True
            return
        # авто-захват следующего фейдера (EQ-полосы)
        if FADER_CAPTURE:
            action, target = FADER_CAPTURE.pop(0)
            FADER_ACTIONS[cc] = (action, target)
            _save_faders()
            _log("CAPTURE FADER: CC %d -> %s %s" % (cc, action, target))
            _apply(action, val, target)
            event.handled = True
            return
        if cc in BUTTON_ACTIONS:
            if val > 0:
                _do_button(BUTTON_ACTIONS[cc])
            event.handled = True
            return
        # авто-захват первой неизвестной кнопки (PROG)
        if BUTTON_CAPTURE:
            BUTTON_ACTIONS[cc] = BUTTON_CAPTURE_ACTION
            BUTTON_CAPTURE = False
            _save_buttons()
            _log("CAPTURE BUTTON: CC %d -> %s" % (cc, BUTTON_CAPTURE_ACTION))
            if val > 0:
                _do_button(BUTTON_CAPTURE_ACTION)
            event.handled = True
            return
        _log("CC   ch=%d num=%3d  val=%3d" % (event.midiChan, cc, val))

    elif event.midiId == 0x90:
        if event.data2 > 0 and LOG_NOTES:
            _log("NOTE ch=%d num=%3d  vel=%3d" % (event.midiChan, event.data1, event.data2))
        # запись включена, но Play ещё не идёт -> стартуем с первой ноты
        if event.data2 > 0 and REC_ARMED and not transport.isPlaying():
            transport.globalTransport(midi.FPT_Play, 1)
            _log("AUTO PLAY (первая нота)")

    elif event.midiId == 0x80:
        if LOG_NOTES:
            _log("NOTE OFF ch=%d num=%3d" % (event.midiChan, event.data1))

    elif event.midiId == 0xE0:
        # PITCH DOWN/UP = Pitch Bend (E0, канал 1): кнопки шлют быстрый свип
        # от центра к краю и обратно. Ловим только момент нажатия (переход
        # через порог) — одно действие на нажатие, свип глушим.
        global PB_DIR
        bend = ((event.data2 & 0x7F) << 7) | (event.data1 & 0x7F)
        norm = (bend - 8192) / 8192.0          # -1.0 .. +1.0
        if PB_DIR == 0 and abs(norm) > PB_THRESHOLD:
            PB_DIR = 1 if norm > 0 else -1
            _pb_action(PB_DIR)
        elif PB_DIR != 0 and abs(norm) <= PB_THRESHOLD:
            PB_DIR = 0
        event.handled = True
        return

    elif event.midiId == 0xC0:
        num = event.data1
        if num in BUTTON_PC_ACTIONS:
            _do_button(BUTTON_PC_ACTIONS[num])
            event.handled = True
            return
        if BUTTON_CAPTURE:
            BUTTON_PC_ACTIONS[num] = BUTTON_CAPTURE_ACTION
            BUTTON_CAPTURE = False
            _save_buttons()
            _log("CAPTURE BUTTON: PC %d -> %s" % (num, BUTTON_CAPTURE_ACTION))
            _do_button(BUTTON_CAPTURE_ACTION)
            event.handled = True
            return
        _log("PROG ch=%d num=%3d" % (event.midiChan, num))

    else:
        _log("MIDI ch=%d id=0x%02X d1=%d d2=%d" % (event.midiChan, event.midiId, event.data1, event.data2))

    event.handled = False
