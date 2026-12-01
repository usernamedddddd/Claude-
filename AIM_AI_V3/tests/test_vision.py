import numpy as np
import pytest

from app.vision import recording

cv2 = pytest.importorskip("cv2")


def test_recording_analysis_finds_motion(tmp_path):
    path = tmp_path / "clip.avi"
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 20, (160, 90))
    for i in range(200):  # 10 s; a bright block moves only between 4 s and 5 s
        frame = np.zeros((90, 160, 3), np.uint8)
        x = 10 + (i - 80) * 6 if 80 <= i < 100 else 10
        frame[30:60, x:x + 30] = 255
        out.write(frame)
    out.release()
    r = recording.analyse(path, sample_fps=10, top=3)
    assert 9 <= r["duration_s"] <= 11
    assert any(3.5 <= m <= 5.5 for m in r["moments"])


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        recording.analyse(tmp_path / "nope.mp4")
