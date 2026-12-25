"""
Автоматические тесты для лабораторной работы №3 «Дневник тренировок».

Запуск из папки labs/lab-04:
    python -m pip install pytest
    python -m pytest -v

Исходный код приложения не изменяется. Путь к src ЛР3 добавляется только
для того, чтобы тесты могли импортировать модули проекта.
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

LAB3_DIR = Path(__file__).resolve().parents[2] / "lab-03"
SRC_DIR = LAB3_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import main as app
import stats
import storage
import ui
import workout


# ---------------------------------------------------------------------------
# Вспомогательные данные
# ---------------------------------------------------------------------------

def make_workout(
    workout_id: int = 1,
    workout_date: str = "2026-11-15",
    kind: str = "Бег",
    duration: int = 30,
    note: str = "",
) -> workout.Workout:
    return workout.Workout(
        id=workout_id,
        date=workout_date,
        kind=kind,
        duration=duration,
        note=note,
    )


@pytest.fixture
def sample_workouts() -> list[workout.Workout]:
    return [
        make_workout(1, "2026-11-15", "Бег", 35, "Парк"),
        make_workout(2, "2026-11-16", "Силовая", 50, "Ноги"),
        make_workout(3, "2026-11-18", "Плавание", 40),
        make_workout(4, "2026-11-19", "Бег", 28),
        make_workout(5, "2026-11-20", "Йога", 30, "Растяжка"),
    ]


# ===========================================================================
# workout.py — модель и операции со списком
# ===========================================================================

def test_workout_to_dict():
    item = make_workout(7, "2026-11-15", "Бег", 45, "Утро")
    assert item.to_dict() == {
        "id": 7,
        "date": "2026-11-15",
        "kind": "Бег",
        "duration": 45,
        "note": "Утро",
    }


def test_workout_from_dict_normalizes_kind_and_note():
    item = workout.Workout.from_dict({
        "id": 1,
        "date": "2026-11-15",
        "kind": "  силовая   тренировка ",
        "duration": 60,
        "note": "  Ноги и спина  ",
    })
    assert item.kind == "Силовая тренировка"
    assert item.note == "Ноги и спина"


def test_workout_from_dict_allows_missing_or_null_note():
    base = {"id": 1, "date": "2026-11-15", "kind": "Бег", "duration": 20}
    assert workout.Workout.from_dict(base).note == ""
    assert workout.Workout.from_dict({**base, "note": None}).note == ""


@pytest.mark.parametrize("raw", [None, [], "строка", 10])
def test_workout_from_dict_rejects_non_object(raw):
    with pytest.raises(ValueError):
        workout.Workout.from_dict(raw)


@pytest.mark.parametrize("field,value", [
    ("id", 0), ("id", -1), ("id", True), ("id", "1"), ("id", 1.5),
    ("duration", 0), ("duration", -10), ("duration", True),
    ("duration", "30"), ("duration", 2.5),
])
def test_workout_from_dict_rejects_invalid_positive_integer(field, value):
    raw = {"id": 1, "date": "2026-11-15", "kind": "Бег", "duration": 30}
    raw[field] = value
    with pytest.raises(ValueError):
        workout.Workout.from_dict(raw)


@pytest.mark.parametrize("raw_date", [None, 20261115, "15.11.2026", "2026-02-30", "не дата"])
def test_workout_from_dict_rejects_invalid_date(raw_date):
    raw = {"id": 1, "date": raw_date, "kind": "Бег", "duration": 30}
    with pytest.raises(ValueError):
        workout.Workout.from_dict(raw)


@pytest.mark.parametrize("kind", ["", "   ", None, 123])
def test_workout_from_dict_rejects_empty_or_non_string_kind(kind):
    raw = {"id": 1, "date": "2026-11-15", "kind": kind, "duration": 30}
    with pytest.raises(ValueError):
        workout.Workout.from_dict(raw)


def test_workout_from_dict_rejects_non_string_note():
    raw = {"id": 1, "date": "2026-11-15", "kind": "Бег", "duration": 30, "note": 123}
    with pytest.raises(ValueError):
        workout.Workout.from_dict(raw)


def test_normalize_kind():
    assert workout.normalize_kind("  утренняя   пробежка ") == "Утренняя пробежка"


def test_next_id_for_empty_list():
    assert workout.next_id([]) == 1


def test_next_id_uses_maximum_id_not_list_length():
    items = [make_workout(2), make_workout(10), make_workout(4)]
    assert workout.next_id(items) == 11


def test_add_workout_appends_and_returns_item():
    items = [make_workout(3)]
    added = workout.add_workout(items, "2026-11-21", "  бег ", 25, "  парк  ")
    assert added.id == 4
    assert added.kind == "Бег"
    assert added.note == "парк"
    assert items[-1] is added
    assert len(items) == 2


def test_delete_workout_removes_existing_id(sample_workouts):
    removed = workout.delete_workout(sample_workouts, 3)
    assert removed is not None
    assert removed.id == 3
    assert all(item.id != 3 for item in sample_workouts)
    assert len(sample_workouts) == 4


def test_delete_workout_returns_none_for_missing_id(sample_workouts):
    before = sample_workouts.copy()
    assert workout.delete_workout(sample_workouts, 999) is None
    assert sample_workouts == before


@pytest.mark.parametrize(
    "query,expected_ids",
    [
        ("бег", [1, 4]),
        ("ПАРК", [1]),
        ("2026-11-18", [3]),
        ("18.11.2026", [3]),
        ("18/11/2026", [3]),
        ("сил", [2]),
    ],
)
def test_find_workouts_by_kind_date_or_note(sample_workouts, query, expected_ids):
    assert [item.id for item in workout.find_workouts(sample_workouts, query)] == expected_ids


def test_find_workouts_empty_query_returns_copy(sample_workouts):
    result = workout.find_workouts(sample_workouts, "   ")
    assert result == sample_workouts
    assert result is not sample_workouts


def test_find_workouts_without_matches_returns_empty(sample_workouts):
    assert workout.find_workouts(sample_workouts, "несуществующее") == []


def test_sort_workouts_newest_first(sample_workouts):
    result = workout.sort_workouts(sample_workouts)
    assert [item.id for item in result] == [5, 4, 3, 2, 1]
    assert [item.id for item in sample_workouts] == [1, 2, 3, 4, 5]


def test_sort_workouts_oldest_first(sample_workouts):
    result = workout.sort_workouts(sample_workouts, newest_first=False)
    assert [item.id for item in result] == [1, 2, 3, 4, 5]


# ===========================================================================
# storage.py — чтение и запись JSON
# ===========================================================================

def test_load_workouts_missing_file_returns_empty_list_and_message(tmp_path):
    items, messages = storage.load_workouts(tmp_path / "missing.json")
    assert items == []
    assert len(messages) == 1
    assert "не найден" in messages[0]


def test_load_workouts_empty_file_returns_empty_without_error(tmp_path):
    path = tmp_path / "workouts.json"
    path.write_text("   \n", encoding="utf-8")
    items, messages = storage.load_workouts(path)
    assert items == []
    assert messages == []


def test_load_workouts_reads_valid_json(tmp_path):
    path = tmp_path / "workouts.json"
    payload = [{
        "id": 1, "date": "2026-11-15", "kind": "бег",
        "duration": 35, "note": "Парк",
    }]
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    items, messages = storage.load_workouts(path)
    assert messages == []
    assert len(items) == 1
    assert items[0].kind == "Бег"
    assert items[0].duration == 35


def test_load_workouts_skips_invalid_record_but_keeps_valid_ones(tmp_path):
    path = tmp_path / "workouts.json"
    payload = [
        {"id": 1, "date": "2026-11-15", "kind": "Бег", "duration": 30},
        {"id": 2, "date": "не дата", "kind": "Йога", "duration": 20},
        {"id": 3, "date": "2026-11-17", "kind": "Плавание", "duration": 40},
    ]
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    items, messages = storage.load_workouts(path)
    assert [item.id for item in items] == [1, 3]
    assert len(messages) == 1
    assert "Запись 2 пропущена" in messages[0]


def test_load_workouts_skips_duplicate_ids(tmp_path):
    path = tmp_path / "workouts.json"
    payload = [
        {"id": 1, "date": "2026-11-15", "kind": "Бег", "duration": 30},
        {"id": 1, "date": "2026-11-16", "kind": "Йога", "duration": 20},
    ]
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    items, messages = storage.load_workouts(path)
    assert len(items) == 1
    assert items[0].kind == "Бег"
    assert any("ID 1 уже используется" in message for message in messages)


@pytest.mark.parametrize("contents", ["{не JSON", '{"id": 1}', "null", "42"])
def test_load_workouts_invalid_json_or_non_list_creates_backup(tmp_path, contents):
    path = tmp_path / "workouts.json"
    path.write_text(contents, encoding="utf-8")
    items, messages = storage.load_workouts(path)
    assert items == []
    assert messages
    assert (tmp_path / "workouts.json.bak").read_text(encoding="utf-8") == contents


def test_load_workouts_invalid_utf8_creates_backup(tmp_path):
    path = tmp_path / "workouts.json"
    path.write_bytes(b"\xff\xfe\xfa")
    items, messages = storage.load_workouts(path)
    assert items == []
    assert messages
    assert (tmp_path / "workouts.json.bak").read_bytes() == b"\xff\xfe\xfa"


def test_save_workouts_creates_json_file_and_can_be_loaded_again(tmp_path, sample_workouts):
    path = tmp_path / "nested" / "workouts.json"
    ok, message = storage.save_workouts(sample_workouts, path)
    assert ok is True
    assert "Сохранено записей: 5" in message
    assert path.exists()
    assert not path.with_name(path.name + ".tmp").exists()

    loaded, messages = storage.load_workouts(path)
    assert messages == []
    assert [item.to_dict() for item in loaded] == [
        item.to_dict() for item in sample_workouts
    ]


def test_save_workouts_writes_utf8_and_preserves_cyrillic(tmp_path):
    path = tmp_path / "workouts.json"
    items = [make_workout(note="Пробежка в парке")]
    ok, _ = storage.save_workouts(items, path)
    assert ok
    text = path.read_text(encoding="utf-8")
    assert "Пробежка в парке" in text
    assert "\\u" not in text


def test_save_workouts_reports_filesystem_error(tmp_path):
    parent_file = tmp_path / "not_a_directory"
    parent_file.write_text("file", encoding="utf-8")
    path = parent_file / "workouts.json"
    ok, message = storage.save_workouts([], path)
    assert ok is False
    assert "Не удалось сохранить данные" in message


# ===========================================================================
# stats.py — статистика
# ===========================================================================

def test_build_summary_groups_by_kind(sample_workouts):
    result = stats.build_summary(sample_workouts)
    assert set(result) == {"Бег", "Силовая", "Плавание", "Йога"}
    assert result["Бег"].count == 2
    assert result["Бег"].total_minutes == 63
    assert result["Бег"].average_minutes == 31.5


def test_build_summary_empty_list():
    assert stats.build_summary([]) == {}


def test_kind_summary_average_is_zero_when_empty():
    assert stats.KindSummary("Бег").average_minutes == 0.0


def test_total_minutes(sample_workouts):
    assert stats.total_minutes(sample_workouts) == 183


def test_total_minutes_empty_list():
    assert stats.total_minutes([]) == 0


@pytest.mark.parametrize(
    "minutes,expected",
    [
        (0, "0 мин"),
        (1, "1 мин"),
        (59, "59 мин"),
        (60, "1 ч"),
        (61, "1 ч 1 мин"),
        (90, "1 ч 30 мин"),
        (1440, "24 ч"),
    ],
)
def test_format_duration(minutes, expected):
    assert stats.format_duration(minutes) == expected


def test_longest_workout(sample_workouts):
    result = stats.longest_workout(sample_workouts)
    assert result is not None
    assert result.id == 2
    assert result.duration == 50


def test_longest_workout_returns_none_for_empty_list():
    assert stats.longest_workout([]) is None


def test_most_common_kind(sample_workouts):
    result = stats.most_common_kind(stats.build_summary(sample_workouts))
    assert result is not None
    assert result.kind == "Бег"
    assert result.count == 2


def test_most_common_kind_returns_none_for_empty_summary():
    assert stats.most_common_kind({}) is None


# ===========================================================================
# ui.py — ввод и вывод
# ===========================================================================

def test_read_line_returns_entered_text(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _prompt: "пример")
    assert ui.read_line("Введите: ") == "пример"


@pytest.mark.parametrize("exception", [EOFError, KeyboardInterrupt])
def test_read_line_converts_interrupt_to_input_cancelled(monkeypatch, exception):
    def interrupted(_prompt):
        raise exception

    monkeypatch.setattr("builtins.input", interrupted)
    with pytest.raises(ui.InputCancelled):
        ui.read_line("Введите: ")


def test_read_text_repeats_until_non_empty(monkeypatch, capsys):
    answers = iter(["   ", "  Бег  "])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert ui.read_text("Вид: ") == "Бег"
    assert "Пустая строка" in capsys.readouterr().out


def test_read_text_allows_empty_when_not_required(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _prompt: "   ")
    assert ui.read_text("Заметка: ", required=False) == ""


def test_read_int_repeats_after_invalid_and_out_of_range_values(monkeypatch, capsys):
    answers = iter(["", "abc", "0", "1441", "60"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert ui.read_int("Минуты: ", 1, 1440) == 60
    output = capsys.readouterr().out
    assert "Введите число" in output
    assert "не целое число" in output
    assert "от 1 до 1440" in output


@pytest.mark.parametrize("value", [1, 1440])
def test_read_int_accepts_range_boundaries(monkeypatch, value):
    monkeypatch.setattr("builtins.input", lambda _prompt: str(value))
    assert ui.read_int("Минуты: ", 1, 1440) == value


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("2026-11-15", date(2026, 11, 15)),
        ("15.11.2026", date(2026, 11, 15)),
        ("15/11/2026", date(2026, 11, 15)),
    ],
)
def test_parse_date_supported_formats(raw, expected):
    assert ui.parse_date(raw) == expected


@pytest.mark.parametrize("raw", ["", "31.02.2026", "15-11-2026", "not a date"])
def test_parse_date_rejects_invalid_values(raw):
    assert ui.parse_date(raw) is None


def test_read_date_rejects_future_date_and_accepts_today(monkeypatch, capsys):
    future = (date.today() + timedelta(days=1)).isoformat()
    today = date.today().isoformat()
    answers = iter([future, today])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert ui.read_date("Дата: ") == today
    assert "Дата не может быть в будущем" in capsys.readouterr().out


def test_read_duration_uses_allowed_limits(monkeypatch):
    answers = iter(["0", "1441", "1440"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))
    assert ui.read_duration("Минуты: ") == 1440


def test_print_table_outputs_headers_and_rows(capsys):
    ui.print_table(["Имя", "Минуты"], [["Бег", "30"], ["Йога", "45"]])
    output = capsys.readouterr().out
    assert "Имя" in output
    assert "Минуты" in output
    assert "Бег" in output
    assert "45" in output


def test_print_menu_contains_all_commands(capsys):
    ui.print_menu()
    output = capsys.readouterr().out
    for command in ["Показать все тренировки", "Добавить тренировку",
                    "Найти тренировки", "Удалить тренировку",
                    "Статистика", "Сохранить сейчас", "Выход"]:
        assert command in output


# ===========================================================================
# main.py — основные пользовательские сценарии
# ===========================================================================

def test_print_workouts_empty_list(capsys):
    app.print_workouts([])
    assert "Записей нет" in capsys.readouterr().out


def test_print_workouts_shows_count_and_truncates_long_note(capsys):
    item = make_workout(note="А" * 50)
    app.print_workouts([item])
    output = capsys.readouterr().out
    assert "Всего записей: 1" in output
    assert "..." in output


def test_show_all_displays_newest_first(sample_workouts, capsys):
    app.show_all(sample_workouts)
    output = capsys.readouterr().out
    assert output.index("2026-11-20") < output.index("2026-11-15")


def test_show_stats_displays_totals_and_kind_breakdown(sample_workouts, capsys):
    app.show_stats(sample_workouts)
    output = capsys.readouterr().out
    assert "Всего тренировок: 5" in output
    assert "Суммарное время: 3 ч 3 мин" in output
    assert "Самая длинная: Силовая" in output
    assert "Чаще всего: Бег" in output


def test_show_stats_handles_empty_list(capsys):
    app.show_stats([])
    assert "Пока нет тренировок" in capsys.readouterr().out


def test_menu_loop_handles_unknown_choice_and_exit(monkeypatch, capsys):
    answers = iter(["999", "0"])
    monkeypatch.setattr(app, "read_line", lambda _prompt: next(answers))
    app.menu_loop([])
    output = capsys.readouterr().out
    assert "Нет такого пункта меню" in output


def test_add_new_adds_and_saves_without_changing_source_data(
    monkeypatch, capsys
):
    items = []
    saved = []
    monkeypatch.setattr(app, "read_date", lambda _prompt: "2026-11-21")
    text_answers = iter(["бег", "утренняя пробежка"])
    monkeypatch.setattr(app, "read_text", lambda _prompt, required=True: next(text_answers))
    monkeypatch.setattr(app, "read_duration", lambda _prompt: 25)

    def fake_save(workouts):
        saved.extend(workouts)
        return True, f"Сохранено записей: {len(workouts)}."

    monkeypatch.setattr(app, "save_workouts", fake_save)
    app.add_new(items)

    assert len(items) == 1
    assert items[0].kind == "Бег"
    assert items[0].duration == 25
    assert saved == items
    assert "Добавлена тренировка #1" in capsys.readouterr().out


def test_remove_does_not_save_when_id_is_not_found(monkeypatch, capsys):
    items = [make_workout()]
    monkeypatch.setattr("builtins.input", lambda _prompt: "999")
    saved = []
    monkeypatch.setattr(app, "save_workouts", lambda workouts: saved.append(True))
    monkeypatch.setattr(app, "read_int", lambda *_args: 999)
    app.remove(items)
    assert len(items) == 1
    assert saved == []
    assert "не найдена" in capsys.readouterr().out


def test_remove_empty_list_does_not_request_input(monkeypatch, capsys):
    def unexpected(*_args, **_kwargs):
        pytest.fail("Ввод не должен запрашиваться для пустого списка")

    monkeypatch.setattr(app, "read_int", unexpected)
    app.remove([])
    assert "Удалять пока нечего" in capsys.readouterr().out


def test_main_saves_on_exit(monkeypatch, capsys):
    items = [make_workout()]
    monkeypatch.setattr(app, "load_workouts", lambda: (items, []))
    monkeypatch.setattr(app, "menu_loop", lambda _items: None)
    saved = []
    monkeypatch.setattr(
        app, "save_workouts",
        lambda workouts: (saved.append(list(workouts)) is None, "Сохранено записей: 1."),
    )
    assert app.main() == 0
    assert saved == [items]
    assert "До встречи" in capsys.readouterr().out


def test_main_saves_after_input_cancelled(monkeypatch, capsys):
    items = [make_workout()]
    monkeypatch.setattr(app, "load_workouts", lambda: (items, []))

    def cancel(_items):
        raise ui.InputCancelled

    monkeypatch.setattr(app, "menu_loop", cancel)
    saved = []
    monkeypatch.setattr(
        app, "save_workouts",
        lambda workouts: (saved.append(list(workouts)) is None, "Сохранено записей: 1."),
    )
    assert app.main() == 0
    assert saved == [items]
    assert "Ввод прерван" in capsys.readouterr().out
