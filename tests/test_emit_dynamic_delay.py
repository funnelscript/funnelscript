"""BL-008: `emit Event(...) after <StateExpression>` schedules from the pre-event snapshot.

The delay used to be a literal only. These tests pin the dynamic form: a state field, an
arithmetic expression, the two static rejections (string and bool), and the two run-time
rejections (negative and non-finite) that a literal can never reach.
"""

from __future__ import annotations

import math

import pytest

from funnelscript.compiler.world_ast import WorldTypeError
from funnelscript.core import Event
from funnelscript.parser import Parser
from funnelscript.runtime.world_executor import WorldExecutionError, WorldExecutor

SNAPSHOT_WORLD = """world W { entity A {
  state lag: int = 3;
  state seen: int = 0;
  event Go();
  event Ping();
  rule Schedule on event Go {
    transition lag = lag + 100;
    emit Ping() after lag;
  }
  rule Land on event Ping { transition seen = seen + 1; }
} }"""

ARITHMETIC_WORLD = """world W { entity A {
  state base: int = 2;
  state jitter: int = 3;
  state seen: int = 0;
  event Go();
  event Ping();
  rule Schedule on event Go { emit Ping() after base + jitter; }
  rule Land on event Ping { transition seen = seen + 1; }
} }"""

FRACTIONAL_WORLD = """world W { entity A {
  state lag: float = 0.25;
  state seen: int = 0;
  event Go();
  event Ping();
  rule Schedule on event Go { emit Ping() after lag; }
  rule Land on event Ping { transition seen = seen + 1; }
} }"""

PAYLOAD_WORLD = """world W { entity A {
  state seen: int = 0;
  event Go(lag: float);
  event Ping();
  rule Schedule on event Go { emit Ping() after payload.lag; }
  rule Land on event Ping { transition seen = seen + 1; }
} }"""


def parse(tmp_path, source: str):
    path = tmp_path / "world.fnls"
    path.write_text(source)
    return Parser.from_file(path)


def scheduled_time(tmp_path, source: str, payload: dict | None = None) -> float:
    trace = []
    WorldExecutor(parse(tmp_path, source)).run(
        [Event(10.0, "A.Go", payload)], trace=trace
    )
    pings = [step for step in trace if step.event.name == "A.Ping"]
    assert len(pings) == 1, f"expected one scheduled Ping, got {[s.event.name for s in trace]}"
    return pings[0].event.time


def test_state_field_delay_uses_the_pre_event_value(tmp_path):
    """The rule also moves `lag` to 103; the emission must still wait 3, not 103."""
    result = WorldExecutor(parse(tmp_path, SNAPSHOT_WORLD)).run([Event(10.0, "A.Go")])
    assert scheduled_time(tmp_path, SNAPSHOT_WORLD) == 13.0
    assert result.state["A"] == {"lag": 103, "seen": 1}


def test_arithmetic_delay_sums_two_state_fields(tmp_path):
    assert scheduled_time(tmp_path, ARITHMETIC_WORLD) == 15.0


def test_fractional_state_delay_keeps_sub_unit_precision(tmp_path):
    assert scheduled_time(tmp_path, FRACTIONAL_WORLD) == 10.25


def test_payload_delay_is_evaluated_at_run_time(tmp_path):
    assert scheduled_time(tmp_path, PAYLOAD_WORLD, {"lag": 4.5}) == 14.5


@pytest.mark.parametrize("state_type, value", [("string", '"soon"'), ("bool", "true")])
def test_non_numeric_delay_is_rejected_at_check_time(tmp_path, state_type, value):
    source = """world W { entity A {
      state lag: %s = %s;
      event Go();
      event Ping();
      rule Schedule on event Go { emit Ping() after lag; }
      rule Land on event Ping { }
    } }""" % (state_type, value)
    with pytest.raises(WorldTypeError, match="must be numeric"):
        parse(tmp_path, source)


def test_negative_state_delay_fails_at_run_time(tmp_path):
    source = """world W { entity A {
      state lag: int = -5;
      event Go();
      event Ping();
      rule Schedule on event Go { emit Ping() after lag; }
      rule Land on event Ping { }
    } }"""
    with pytest.raises(WorldExecutionError, match="finite non-negative"):
        WorldExecutor(parse(tmp_path, source)).run([Event(0.0, "A.Go")])


@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan])
def test_non_finite_payload_delay_is_rejected(tmp_path, value):
    """Source cannot spell a non-finite delay: the lexer has no exponent form and the
    static check rejects literal infinities. A non-finite value arriving in a payload is
    stopped by payload validation, before the delay is evaluated; the executor keeps its
    own finite/non-negative delay guard as a second line."""
    with pytest.raises(WorldExecutionError, match="must be finite"):
        WorldExecutor(parse(tmp_path, PAYLOAD_WORLD)).run([Event(0.0, "A.Go", {"lag": value})])
