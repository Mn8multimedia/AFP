import pytest
from PIL import Image
from pipeline.compose import headline_lines, savia_art
from pipeline.arena import SLOTS


@pytest.mark.parametrize("locale,message,expected", [
    ("en","Fresh starts, every day.",["Fresh starts,", "every day."]),
    ("es-MX","Un nuevo comienzo cada día.",["Un nuevo comienzo", "cada día."]),
])
def test_localized_lockup(locale, message, expected):
    assert headline_lines(message).splitlines() == expected
    for spec in SLOTS.values():
        if spec["layout"] == "clean":
            continue
        size = spec["w"], spec["h"]
        _, boxes = savia_art(Image.new("RGB", (50,50)), size, message,
                              "Cepillo de dientes de bambú", locale, "bamboo_toothbrush", spec["layout"])
        assert len(boxes) == 4
        for i,(x,y,w,h,_) in enumerate(boxes):
            assert 0 <= x < x+w <= size[0] and 0 <= y < y+h <= size[1]
            for a,b,c,d,_ in boxes[:i]:
                assert x+w <= a or a+c <= x or y+h <= b or b+d <= y

