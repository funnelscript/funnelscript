"""Strategy semantic errors are located and carry FNL-S30x codes, never pydantic internals (#39)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from funnelscript.check_runner import check_files
from funnelscript.parser import Parser, ParserError

ENTITIES = (
    "entities {\n"
    "  budget b { total = 100; }\n"
    "  audience buyers { size = 100; }\n"
    '  touchpoint ads { type = "paid_traffic"; }\n'
    '  touchpoint shop { type = "conversion_surface"; }\n'
    '  touchpoint mail { type = "retargeting_channel"; }\n'
    "}\n"
)


def _strategy(flow: str, entities: str = ENTITIES, tail: str = "") -> str:
    return f"strategy S {{\n{entities}flow {{\n{flow}\n}}\n{tail}}}\n"


def _fail(tmp_path: Path, source: str) -> ParserError:
    path = tmp_path / "s.fnls"
    path.write_text(source, encoding="utf-8")
    with pytest.raises(ParserError) as exc_info:
        Parser.from_file(path)
    return exc_info.value


def _position(error: ParserError) -> tuple[int, int, str]:
    assert error.token is not None
    return error.token.line, error.token.column, str(error.token.value)


@pytest.mark.parametrize(
    ("flow", "message", "column"),
    [
        ("trigger T from nobody via ads to shop;",
         "undefined audience 'nobody' used as the trigger source; declared audiences: buyers", 16),
        ("trigger T from buyers via tv to shop;",
         "undefined touchpoint 'tv' used as the trigger 'via' channel; declared touchpoints: ads, mail, shop", 27),
        ("trigger T from buyers via ads to shp;",
         "undefined touchpoint 'shp' used as the trigger destination; did you mean 'shop'?", 34),
    ],
)
def test_undefined_trigger_reference_points_at_the_name(tmp_path, flow, message, column) -> None:
    error = _fail(tmp_path, _strategy(flow))
    assert (error.code, error.message) == ("FNL-S302", message)
    assert _position(error)[:2] == (10, column)


def test_reference_of_the_wrong_kind_says_what_it_is(tmp_path) -> None:
    error = _fail(tmp_path, _strategy("trigger T from ads via ads to shop;"))
    assert error.code == "FNL-S302"
    assert error.message == "'ads' is a touchpoint, but the trigger source must be an audience"


def test_undefined_retargeting_channel_in_either_branch(tmp_path) -> None:
    for branch in ("{ retarget sms { conversion_boost = 0.1; } } else { do_nothing; }",
                   "{ do_nothing; } else { retarget sms { conversion_boost = 0.1; } }"):
        flow = f'trigger T from buyers via ads to shop;\nwhen (user_action == "AbandonCart") {branch}'
        error = _fail(tmp_path, _strategy(flow))
        assert error.code == "FNL-S302"
        assert error.message.startswith("undefined touchpoint 'sms' used as the retargeting channel")
        assert _position(error)[2] == "sms"


def test_audiences_and_touchpoints_share_one_namespace(tmp_path) -> None:
    entities = ENTITIES.replace("touchpoint mail", "touchpoint buyers")
    error = _fail(tmp_path, _strategy("trigger T from buyers via ads to shop;", entities))
    assert error.code == "FNL-S303"
    assert error.message == "'buyers' is already declared as an audience on line 4"
    assert _position(error)[:2] == (7, 14)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("total = 100", "total = 0", "'total' must be greater than 0, got 0"),
        ("size = 100", "size = 0", "'size' must be at least 1, got 0"),
        ("size = 100", "size = 100; affinity = 1.5", "'affinity' must be between 0 and 1, got 1.5"),
        ('type = "paid_traffic"', 'type = "paid_traffic"; base_cpc = -1',
         "'base_cpc' must be at least 0, got -1"),
        ('type = "conversion_surface"', 'type = "conversion_surface"; conversion_rate = 2',
         "'conversion_rate' must be between 0 and 1, got 2"),
    ],
)
def test_out_of_range_values_point_at_the_value(tmp_path, old, new, message) -> None:
    error = _fail(tmp_path, _strategy("trigger T from buyers via ads to shop;", ENTITIES.replace(old, new)))
    assert (error.code, error.message) == ("FNL-S301", message)
    assert str(error.token.value) in new


def test_simulate_values_are_range_checked(tmp_path) -> None:
    error = _fail(tmp_path, _strategy("trigger T from buyers via ads to shop;", tail="simulate { agents = 0; }\n"))
    assert (error.code, error.message) == ("FNL-S301", "'agents' must be at least 1, got 0")


def test_check_prints_a_located_error_without_pydantic_text(tmp_path, capsys) -> None:
    path = tmp_path / "s.fnls"
    path.write_text(_strategy("trigger T from nobody via ads to shop;"), encoding="utf-8")
    assert check_files([str(path)]) == 1
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert lines[0].startswith("error[FNL-S302]: undefined audience 'nobody'")
    assert lines[1] == f"  --> {path}:10:16"
    for leaked in ("validation error", "Value error", "CompileError", "<root>"):
        assert leaked not in out


def test_json_ir_errors_drop_the_validator_prefixes(tmp_path, capsys) -> None:
    ir = json.loads(json.dumps({
        "strategy_name": "S",
        "entities": {
            "budgets": {"total_budget": 10},
            "audiences": [{"id": "a", "estimated_size": 5}],
            "touchpoints": [{"id": "t", "type": "paid_traffic"}],
        },
        "logic_flow": [{"step": 1, "action": "TriggerTraffic", "source": "x", "via": "t", "destination": "t"}],
    }))
    path = tmp_path / "s.json"
    path.write_text(json.dumps(ir), encoding="utf-8")
    assert check_files([str(path)]) == 1
    out = capsys.readouterr().out
    assert "error[FNL-T202]: <root>: Undefined audience source 'x' in logic step" in out


def test_valid_strategy_still_compiles(tmp_path) -> None:
    path = tmp_path / "s.fnls"
    flow = ('trigger T from buyers via ads to shop;\n'
            'when (user_action == "AbandonCart") { retarget mail { conversion_boost = 0.1; } }')
    path.write_text(_strategy(flow), encoding="utf-8")
    ast = Parser.from_file(path)
    assert [a.id for a in ast.entities.audiences] == ["buyers"]
