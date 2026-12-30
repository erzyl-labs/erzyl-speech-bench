import json
import re
import unicodedata
from pathlib import Path

spelling_map_path = Path(__file__).resolve().parent / "spelling_map.json"
apostrophes = "'\u2018\u2019\u201b\u02bb\u02bc\u2032\uff07`\u00b4"


def clean(text: str) -> str:
    """lowercase words with single spaces and no punctuation"""
    # apostrophes go first since nfkc splits some of them into a space and an accent
    text = text.translate(str.maketrans("", "", apostrophes))
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join(re.sub(r"[^\w\s]|_", " ", text).split())


def normalize(text: str, spelling: dict[str, str]) -> str:
    """clean text with every known variant swapped for its canonical spelling"""
    return " ".join(spelling.get(word, word) for word in clean(text).split())


def refuse_repeats(pairs: list[tuple]) -> dict:
    """json object hook, plain json would silently keep only the last repeated key"""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"{key}: listed twice")
        result[key] = value
    return result


def load_spelling_map(path: Path = spelling_map_path) -> dict[str, str]:
    """return each variant with its canonical spelling, refusing an unclear map"""
    try:
        text = Path(path).read_text(encoding="utf-8")
        return check_spelling_map(json.loads(text, object_pairs_hook=refuse_repeats))
    except ValueError as error:
        raise ValueError(f"{path}, {error}") from None


def check_spelling_map(entries: dict[str, list[str]]) -> dict[str, str]:
    if not isinstance(entries, dict):
        # load_spelling_map only catches value errors
        raise ValueError("the spelling map must be an object")  # noqa: TRY004
    spelling = {}
    for canonical, variants in entries.items():
        if not isinstance(variants, list) or not all(isinstance(word, str) for word in variants):
            raise ValueError(f"{canonical}: variants must be a list of words")
        for word in [canonical, *variants]:
            if clean(word).split() != [word]:
                raise ValueError(f"{word!r}: must be one lowercase word without punctuation")
        for variant in variants:
            if variant in entries:
                raise ValueError(f"{variant}: is both a variant and a canonical spelling")
            if variant in spelling:
                raise ValueError(f"{variant}: listed twice")
            spelling[variant] = canonical
    return spelling
