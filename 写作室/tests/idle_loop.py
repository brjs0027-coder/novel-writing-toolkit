"""Read-only desktop idle loop regression. Pass a frames directory to audit an older export."""
from math import sqrt
from pathlib import Path
import sys

from PIL import Image


FRAMES = Path(__file__).resolve().parents[1] / 'desktop' / 'frames'
COUNT = 36


def measure(path):
    with Image.open(path) as im:
        assert im.size in ((256, 288), (512, 576)) and 'A' in im.getbands(), path
        w,scale = im.width, im.width / 256
        alpha = im.getchannel('A').tobytes()
    # A single horn, ear or loose hair can cross a pixel boundary when the
    # head tilts. Average the highest 800 opaque-pixel equivalents instead.
    rows = [sum(alpha[i:i + w]) / (255*scale**2) for i in range(0, len(alpha), w)]
    remaining, moment = 800, 0
    for y, opacity in enumerate(rows):
        amount = min(opacity, remaining)
        moment += (y + .5) * amount / scale
        remaining -= amount
        if not remaining:
            break
    assert remaining == 0, f'empty or incomplete sprite: {path}'
    # Linear size is proportional to sqrt(opaque area) under uniform zoom.
    return moment / 800, sqrt(sum(rows))


def deltas(values):
    # Include the playback seam 035 -> 000, not just the 35 interior steps.
    return [values[(i + 1) % COUNT] - value for i, value in enumerate(values)]


def check(folder):
    errors = []
    for name in ('GPT', 'Claude', 'Gemini'):
        paths = sorted((folder / name / 'idle').glob('*.png'))
        assert [p.name for p in paths] == [f'{i:03d}.png' for i in range(COUNT)], name
        heights, sizes = zip(*(measure(p) for p in paths))
        dy = deltas(heights)
        peak = max(range(COUNT), key=lambda i: abs(dy[i]))
        scale_span = 100 * (max(sizes) / min(sizes) - 1)
        scale_step = 100 * max(map(abs, deltas(sizes))) / min(sizes)
        print(f'{name}: peak Y {dy[peak]:+.3f}px ({peak:03d}->{(peak+1)%COUNT:03d}), '
              f'seam {dy[-1]:+.3f}px, scale span {scale_span:.3f}%, peak step {scale_step:.3f}%')
        if abs(dy[peak]) > 1.0:
            errors.append(f'{name} vertical step above 1px')
        if scale_span > 1.5 or scale_step > .5:
            errors.append(f'{name} scale change above 1.5% per loop or 0.5% per step')
    if errors:
        raise AssertionError(', '.join(errors))


if __name__ == '__main__':
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else FRAMES)

def check_jump():
    # Count airborne intervals in the actual exported PNGs, independent of
    # the curve in JavaScript. Only count opaque feet in the centre strip.
    for actor in ('GPT', 'Claude', 'Gemini'):
        floor = []
        for path in sorted((FRAMES / actor / 'cheer').glob('*.png')):
            with Image.open(path) as image:
                assert image.size == (512,576), path
                alpha=image.getchannel('A').tobytes()
                floor.append(next(y for y in range(575,280,-1)
                                  if sum(a>160 for a in alpha[y*512+205:y*512+302])>=6))
        assert len(floor)==20 and abs(floor[-1]-floor[0])<=1
        air=[y<floor[0]-2 for y in floor]
        takeoffs=sum(active and not prev for prev,active in zip([False]+air,air))
        lift=floor[0]-min(floor)
        assert takeoffs==1 and 11<=lift<=16,(actor,floor)
        print('PASS',actor,'one gentle hop, lift',lift,'HD pixels, no second bounce')


if __name__=='__main__' and len(sys.argv)==1:
    check_jump()
