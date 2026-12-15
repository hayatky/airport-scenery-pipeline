import os
from pathlib import Path


def font_path():
    if override := os.getenv("RJNW_SIGN_FONT"):
        path = Path(override).expanduser()
        if not path.is_file():
            raise FileNotFoundError(path)
        return path
    roots = [
        Path("/System/Library/Fonts"),
        Path("/Library/Fonts"),
        Path.home() / "Library/Fonts",
        Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts",
        Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData/Local"))
        / "Microsoft/Windows/Fonts",
        Path("/usr/share/fonts"),
        Path.home() / ".local/share/fonts",
    ]
    for root in roots:
        if root.is_dir():
            for pat in (
                "ヒラギノ角ゴシック W6.ttc",
                "Hiragino*Sans*",
                "NotoSansJP*",
                "Noto Sans JP*",
                "NotoSansCJK*jp*",
                "NotoSansCJK*",
                "meiryob.ttc",
                "meiryo.ttc",
                "YuGoth*.ttc",
            ):
                for p in sorted(root.rglob(pat)):
                    if p.suffix.lower() in {".ttc", ".otf", ".ttf"}:
                        return p
    raise FileNotFoundError("Install Hiragino Sans, Noto Sans JP, Meiryo or Yu Gothic")
