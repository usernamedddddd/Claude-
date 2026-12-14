import pytest

from studio.film.models import Line
from studio.film.timing import plan_shots


def line(n):
    return Line(narration="x", shots=[{"set": "room"}] * n)


def test_shots_tile_the_line_exactly():
    times = plan_shots([line(3)], [(0.0, 4.4)])
    assert times[0].start == 0 and times[-1].end == 4.4
    assert all(a.end == b.start for a, b in zip(times, times[1:]))
    assert [t.shot for t in times] == [0, 1, 2]


def test_frames_snap_to_15fps():
    times = plan_shots([line(3), line(2)], [(0.0, 4.37), (4.37, 7.91)])
    for t in times:
        assert abs(t.frames / 15 - (t.end - t.start)) < 1e-9
    assert sum(t.frames for t in times) == round(times[-1].end * 15)


def test_clamp_min_drops_trailing_shots():
    times = plan_shots([line(4)], [(0.0, 1.2)])
    assert [t.shot for t in times] == [0, 1]
    assert all(t.end - t.start >= 0.6 - 1e-9 for t in times)


def test_overrun_rejected():
    with pytest.raises(ValueError, match="line 0"):
        plan_shots([line(1)], [(0.0, 5.0)])


def test_gaps_between_lines_go_to_previous_shot():
    times = plan_shots([line(1), line(1)], [(0.0, 2.0), (2.3, 4.0)])
    assert times[0].end == pytest.approx(2.3, abs=1 / 15) and times[1].start == times[0].end


def test_total_pins_first_cut_to_zero_and_last_to_audio_end():
    """Clips are joined from t=0, so picture must start at 0 and run to the end of the audio."""
    times = plan_shots([line(1), line(1)], [(0.3, 2.0), (2.3, 4.0)], total=4.6)
    assert times[0].start == 0 and times[-1].end == pytest.approx(4.6)
    assert times[1].start == pytest.approx(2.3, abs=1 / 15)
    assert sum(t.frames for t in times) == round(4.6 * 15)
