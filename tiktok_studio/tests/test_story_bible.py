"""Story bible: per-story cast, sets, props, shots, SFX and pacing."""
import numpy as np


def test_bible_models_tolerate_unknown_names():
    from studio.models import Scene, Script, SetSpec
    s = Scene(narration="a", props=["phone", "sword"], sfx=["door", "laser"], shot="drone")
    assert s.props == ["phone"] and s.sfx == ["door"] and s.shot == "auto"
    assert SetSpec(id="a", kind="castle_moat", time="noonish").kind == "apartment"
    assert SetSpec(id="a", kind="hospital", time="noonish").time == "night"
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[], scenes=[s])
    assert sc.cast == [] and sc.sets == []


def _bible_renderer(scenes_data, sets, cast=None, scale=0.2):
    from studio.models import CharacterSpec
    from studio.render.compositor import RenderPlan, Renderer, TimedScene
    cast = cast or {"Maya": CharacterSpec(name="Maya", outfit_type="hoodie")}
    amp = np.zeros(2000)
    scenes = [TimedScene(i, i, i + 1, {"speaker": next(iter(cast)), "on_screen_text": "", **d},
                         [{"word": "hey", "start": i + 0.1, "end": i + 0.6}], amp) for i, d in enumerate(scenes_data)]
    plan = RenderPlan(scenes, len(scenes), {}, cast, next(iter(cast)), extra={"style": "cinematic", "sets": sets})
    return Renderer(plan, scale=scale)


def test_every_set_kind_shot_and_transition_renders():
    from typing import get_args

    from studio.models import CharacterSpec, OutfitType, SetKind
    kinds = get_args(SetKind)
    shots = ["establishing", "wide", "medium", "close", "ots", "auto"]
    trans = ["door", "focus", "match", "flash", "whip", "cut"]
    props = [["phone"], ["laptop", "lamp"], ["money"], ["keys", "tv"], [], ["documents"]]
    sets = {k: {"id": k, "kind": k, "time": ["day", "dusk", "night", "neon"][i % 4], "props": ["door", "plant", "shelf"]}
            for i, k in enumerate(kinds)}
    data = [{"set": k, "shot": shots[i % 6], "transition": trans[i % 6], "props": props[i % 6],
             "layout": "dialogue" if i % 3 == 0 else "character"} for i, k in enumerate(kinds)]
    cast = {o: CharacterSpec(name=o, outfit_type=o) for o in get_args(OutfitType)}
    r = _bible_renderer(data, sets, cast)
    for i in range(len(kinds)):
        for t in (i + 0.05, i + 0.5):
            img = r.frame(t)
            assert img.size == r.size
            lo, hi = img.convert("L").getextrema()
            assert hi - lo > 20, (kinds[i], t)


def test_missing_set_id_falls_back():
    r = _bible_renderer([{"set": "nope", "environment": "office", "shot": "close"}], {})
    assert r.frame(0.5).size == r.size


def test_captions_inside_safe_area():
    from studio.render import cinematic
    from studio.render.compositor import SAFE
    assert SAFE[1] < cinematic.CAPTION_Y < SAFE[3]


def test_character_sheet_has_a_row_per_character(tmp_path):
    from PIL import Image

    from studio.models import CharacterSpec
    from studio.render.sheet import character_sheet
    cast = [CharacterSpec(name="Maya", role="night nurse", outfit_type="uniform"), CharacterSpec(name="Theo", outfit_type="suit"),
            CharacterSpec(name="Grandma June", outfit_type="dress", hair_style="bun")]
    one = Image.open(character_sheet(cast[:1], tmp_path / "one.png"))
    three = Image.open(character_sheet(cast, tmp_path / "three.png"))
    assert one.width == three.width == 1080 and three.height > one.height


def test_repair_bible_fills_gaps():
    from studio.agents.creative import repair_bible
    from studio.models import CharacterSpec, Scene, Script, SetSpec
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[],
                cast=[CharacterSpec(name="Maya")], sets=[SetSpec(id="apt", kind="apartment")],
                scenes=[Scene(narration="a", speaker="Maya", set="apt", props=["keys"]),
                        Scene(narration="b", speaker="Stranger", set="x", environment="office", props=["laptop"])])
    sc = repair_bible(sc)
    assert [c.name for c in sc.cast] == ["Maya", "Stranger"]
    sets = {s.id: s for s in sc.sets}
    assert "keys" in sets["apt"].props and sets["x"].kind == "office" and "laptop" in sets["x"].props


def test_story_cast_replaces_recurring_hosts(tmp_path):
    from studio.agents.base import Context
    from studio.agents.creative import ArtDirector
    from studio.models import CharacterSpec, Scene, Script
    from studio.pipeline import Orchestrator
    from tests.conftest import make_settings
    ctx = Context.create(make_settings(tmp_path))
    acct = Orchestrator(ctx).default_account()
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[],
                cast=[CharacterSpec(name="Maya", outfit_type="uniform")],
                scenes=[Scene(narration="a"), Scene(narration="b", speaker="Maya"), Scene(narration="c", layout="outro")])
    pid = ctx.db.insert("projects", account_id=acct, title="t", format="horror", niche="", status="queued", stage="storyboard",
                        script=sc.model_dump(), created_at=0, updated_at=0)
    ArtDirector(ctx).execute(project_id=pid)
    board = ctx.db.get("projects", pid)["storyboard"]
    assert board["host"] == "Maya" and [c["name"] for c in board["characters"]] == ["Maya"]
    assert board["characters"][0]["outfit_type"] == "uniform"


def test_new_sfx_kinds_are_audible():
    from studio.render import audio as A
    for kind in ("footsteps", "door", "phone", "impact", "riser"):
        assert np.max(np.abs(A.sfx(kind, 1))) > 0.05, kind
    mixed = A.mix_track(3.0, [], [(1.0, "silence")], np.full(3 * A.SR, 0.5, np.float32))
    assert abs(mixed[int(1.5 * A.SR)]) < 1e-3 and abs(mixed[int(0.5 * A.SR)]) > 0.05


def test_prompt_states_new_pacing():
    from studio.agents.creative import SCRIPT_SYSTEM
    assert "45-65" in SCRIPT_SYSTEM and "110-160" in SCRIPT_SYSTEM
    assert "170-300" not in SCRIPT_SYSTEM and "30-50" not in SCRIPT_SYSTEM
    assert "sets" in SCRIPT_SYSTEM and "shot" in SCRIPT_SYSTEM


def test_bible_problems_name_each_gap():
    from studio.agents.qa import bible_problems
    from studio.models import CharacterSpec, Scene, Script, SetSpec
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[],
                cast=[CharacterSpec(name="Maya")], sets=[SetSpec(id="apt")],
                scenes=[Scene(narration="a", speaker="Ghost", set="apt", props=["keys"]), Scene(narration="b", set="nowhere")])
    probs = bible_problems(sc)
    assert any("Ghost" in p for p in probs) and any("nowhere" in p for p in probs) and any("keys" in p for p in probs)
    assert bible_problems(Script(title="t", format="facts", hook="h", cta="c", caption="c", hashtags=[], scenes=[sc.scenes[1]])) == []


def test_flicker_detector(tmp_path):
    from PIL import Image

    from studio.agents.qa import flicker_jumps
    from studio.render.compositor import encode_frames
    frames = [Image.new("RGB", (64, 112), (255, 255, 255) if (i // 5) % 2 else (0, 0, 0)) for i in range(90)]
    steady = [Image.new("RGB", (64, 112), (90, 90, 90)) for _ in range(90)]
    encode_frames(iter(frames), 90, (64, 112), 30, tmp_path / "f.mp4")
    encode_frames(iter(steady), 90, (64, 112), 30, tmp_path / "s.mp4")
    assert flicker_jumps(str(tmp_path / "f.mp4")) >= 5 and flicker_jumps(str(tmp_path / "s.mp4")) == 0


def test_new_set_or_shot_is_not_a_repeated_wide_shot(tmp_path):
    from studio.agents.base import Context
    from studio.agents.creative import ArtDirector
    from studio.models import CharacterSpec, Scene, Script, SetSpec
    from studio.pipeline import Orchestrator
    from tests.conftest import make_settings
    ctx = Context.create(make_settings(tmp_path))
    acct = Orchestrator(ctx).default_account()
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[], cast=[CharacterSpec(name="Maya")],
                sets=[SetSpec(id="a"), SetSpec(id="b")],
                scenes=[Scene(narration="a", set="a", shot="close"), Scene(narration="b", set="a", shot="wide"),
                        Scene(narration="c", set="b", shot="wide"), Scene(narration="d", layout="outro")])
    pid = ctx.db.insert("projects", account_id=acct, title="t", format="horror", niche="", status="queued", stage="storyboard",
                        script=sc.model_dump(), created_at=0, updated_at=0)
    ArtDirector(ctx).execute(project_id=pid)
    assert [s["layout"] for s in ctx.db.get("projects", pid)["storyboard"]["scenes"]][:3] == ["character"] * 3


def test_opening_scene_is_never_a_static_card(tmp_path):
    from studio.agents.base import Context
    from studio.agents.creative import ArtDirector
    from studio.models import Scene, Script
    from studio.pipeline import Orchestrator
    from tests.conftest import make_settings
    ctx = Context.create(make_settings(tmp_path))
    acct = Orchestrator(ctx).default_account()
    sc = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[],
                scenes=[Scene(narration="a", layout="title", on_screen_text="NEVER ANSWER|CHANNEL FOUR"),
                        Scene(narration="b", layout="title"), Scene(narration="c", layout="outro")])
    pid = ctx.db.insert("projects", account_id=acct, title="t", format="horror", niche="", status="queued", stage="storyboard",
                        script=sc.model_dump(), created_at=0, updated_at=0)
    ArtDirector(ctx).execute(project_id=pid)
    p = ctx.db.get("projects", pid)
    scenes, script = p["storyboard"]["scenes"], p["script"]["scenes"]
    assert scenes[0]["layout"] == "character" and script[0]["shot"] == "close"
    assert scenes[1]["layout"] == "title"  # only the opener is forced


def test_first_frame_is_not_faded_in():
    r = _bible_renderer([{"layout": "character", "shot": "close", "on_screen_text": "NEVER ANSWER"},
                         {"layout": "character"}], {})
    from PIL import ImageStat
    first, later = (ImageStat.Stat(r.frame(t).convert("L")).mean[0] for t in (0.0, 0.6))
    assert first > 0.85 * later


def test_opener_headline_shows_from_frame_zero():
    from PIL import ImageChops, ImageStat
    with_text = _bible_renderer([{"layout": "character", "on_screen_text": "NEVER ANSWER|CHANNEL FOUR"}, {}], {}, scale=0.5)
    without = _bible_renderer([{"layout": "character"}, {}], {}, scale=0.5)
    box = (0, 75, with_text.size[0], 160)  # the headline band (y 150-320 at full size)
    diff = ImageChops.difference(with_text.frame(0.0).crop(box), without.frame(0.0).crop(box)).convert("L")
    assert ImageStat.Stat(diff).mean[0] > 2


def test_horror_look_is_dark_desaturated_and_alive():
    from PIL import ImageStat
    data = [{"layout": "character", "set": "a"}, {}]
    sets = {"a": {"id": "a", "kind": "apartment", "time": "day"}}
    plain = _bible_renderer(data, sets)
    horror = _bible_renderer(data, sets)
    horror.plan.extra["format"] = "horror"
    p, h = plain.frame(0.5), horror.frame(0.5)
    sat = lambda im: float(np.ptp(np.asarray(im.convert("RGB"), float), axis=2).mean())  # chroma; HSV S overrates dark pixels
    luma = lambda im: ImageStat.Stat(im.convert("L")).mean[0]
    assert sat(h) < 0.7 * sat(p) and luma(h) < luma(p)
    lo, hi = h.convert("L").getextrema()
    assert hi - lo > 40  # graded, not crushed flat
    assert horror.frame(0.5).tobytes() != horror.frame(0.6).tobytes()  # grain and fog move


def test_parallel_render_matches_serial():
    data = [{"layout": "character", "set": "a", "transition": t} for t in ("cut", "fade", "whip", "door")]
    sets = {"a": {"id": "a", "kind": "apartment", "time": "night"}}
    r = _bible_renderer(data, sets, scale=0.1)
    r.fps = 12
    n = int(r.plan.duration * r.fps)
    serial = [r.frame(i / r.fps).tobytes() for i in range(n)]
    fresh = _bible_renderer(data, sets, scale=0.1)
    fresh.fps = 12
    par = [im.tobytes() for im in fresh.frames(n, workers=3, block=5)]  # blocks start mid-scene, mid-transition
    assert par == serial



def test_like_subscribe_popup_in_last_seconds_only():
    from studio.render.compositor import END_CARD_S
    data = [{"layout": "character", "set": "a"}] * 4
    sets = {"a": {"id": "a", "kind": "apartment", "time": "night"}}
    r = _bible_renderer(data, sets, scale=0.2)
    end = r.plan.duration
    assert r._end_card(r._frame(1.5), 1.5).tobytes() == r._frame(1.5).tobytes()  # nothing before the end
    t = end - 0.3
    raw, shown = np.asarray(r._frame(t), np.int16), np.asarray(r.frame(t), np.int16)
    diff = np.abs(shown - raw).sum(axis=2) > 30
    assert diff.mean() > 0.01  # popup drawn
    ys = np.nonzero(diff.any(axis=1))[0]
    assert ys.min() > r.size[1] * 0.6 and ys.max() < r.size[1] * 0.9  # below captions, above platform UI
    assert END_CARD_S >= 2


def test_story_must_resolve_before_outro():
    from studio.agents.qa import open_ending, story_ending
    from studio.models import Scene, Script
    sc = lambda n, lay="character": Scene(narration=n, layout=lay)
    s = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[],
               scenes=[sc("The door opened."), sc("It was my own voice on the tape the whole time."), sc("Follow.", "outro")])
    assert story_ending(s).startswith("It was my own voice") and not open_ending(story_ending(s))
    assert open_ending("But who was knocking?") and open_ending("To be continued.") and open_ending("")


def test_only_the_last_part_must_resolve():
    from studio.models import Scene, Script
    s = Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[], part=1, parts=2,
               scenes=[Scene(narration="Then the knocking started again. To be continued.")])
    assert s.part < s.parts and Script(title="t", format="horror", hook="h", cta="c", caption="c", hashtags=[], scenes=[]).parts == 1
