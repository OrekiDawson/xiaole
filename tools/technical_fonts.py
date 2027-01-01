"""Load the actual MiSans faces used in the project's technical diagrams."""

from functools import lru_cache
from os import environ
from pathlib import Path

from PIL import ImageFont


@lru_cache(maxsize=2)
def misans_face(style):
    directory = Path(environ.get('XIAOLE_MISANS_DIR', Path.home() / '.local/share/fonts/MiSans'))
    path = directory / f'MiSans-{style}.ttf'
    try:
        path = path.resolve(strict=True)
        face = ImageFont.truetype(str(path), 16)
    except OSError as error:
        raise SystemExit(f'无法加载 MiSans {style} 字体 {path}（{error}）') from error
    if face.getname() != ('MiSans', style):
        raise SystemExit(f'{path} 应为 MiSans {style}，实际为 {face.getname()}')
    print(f'MiSans {style}：{path}')
    return face


@lru_cache(maxsize=32)
def misans(size, *, title=False):
    return misans_face('Medium' if title else 'Regular').font_variant(size=size)
