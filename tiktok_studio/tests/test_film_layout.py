import numpy as np
from PIL import Image

from studio.film.layout import PANEL_H, PANEL_Y, paper_frame


def test_paper_frame_has_title_box_and_warm_paper(tmp_path):
    p = paper_frame("What If You Never Slept Again?", "", tmp_path / "f.png")
    img = np.asarray(Image.open(p).convert("RGB")).astype(int)
    assert img.shape == (1920, 1080, 3)
    above = img[PANEL_Y - 200:PANEL_Y - 20, 200:880]
    assert (above.max(axis=-1) < 30).mean() > 0.3  # black title box
    assert (above.min(axis=-1) > 225).mean() > 0.02  # white title text
    top = img[40:300].reshape(-1, 3).mean(axis=0)
    assert top[0] > top[2] + 40  # warm orange/cream paper, not teal


def test_part_pill_only_when_given(tmp_path):
    below = slice(PANEL_Y + PANEL_H + 20, PANEL_Y + PANEL_H + 100)
    a = np.asarray(Image.open(paper_frame("T", "", tmp_path / "a.png")).convert("L"))[below, 480:600]
    b = np.asarray(Image.open(paper_frame("T", "Part 2", tmp_path / "b.png")).convert("L"))[below, 480:600]
    assert (a < 30).mean() < 0.05 and (b < 30).mean() > 0.3


def test_frame_labels_the_story_as_fiction(tmp_path):
    img = np.asarray(Image.open(paper_frame("T", "", tmp_path / "f.png")).convert("L")).astype(int)
    band = img[1690:1790, 240:840]
    assert (band < 40).mean() > 0.02  # dark "FICTIONAL STORY" label on the paper


def test_end_card_is_a_small_panel_on_a_clear_frame(tmp_path):
    from studio.film.layout import end_card
    im = Image.open(end_card({"TikTok": "@afterthedoor", "YouTube": "Spider.e99"}, "Follow the story", tmp_path / "c.png"))
    assert im.size == (1080, 1920) and im.getpixel((540, 300))[3] == 0 and im.getpixel((150, 1100))[3] > 200
