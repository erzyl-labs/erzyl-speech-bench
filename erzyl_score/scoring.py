import inspect
import json
import random
from hashlib import sha256
from importlib.metadata import version
from statistics import median

import jiwer

from erzyl_score.normalizer import clean, load_spelling_map, normalize

# with fewer clips a range says more about luck than about the model
clips_for_range = 10


def short_hash(value: list, extra: bytes = b"") -> str:
    return sha256(json.dumps(value).encode() + extra).hexdigest()[:12]


def count_errors(reference: str, answer: str) -> tuple[int, int, int, int]:
    """word errors, words, character errors and characters of one clip"""
    words = jiwer.process_words(reference, answer)
    letters = jiwer.process_characters(reference, answer)
    return (
        words.substitutions + words.deletions + words.insertions,
        len(reference.split()),
        letters.substitutions + letters.deletions + letters.insertions,
        len(reference),
    )


def measure(clips: list[tuple[int, int, int, int]]) -> dict[str, float]:
    """averages are total errors over total length, medians are the middle clip's own score

    capped means a clip can't count for more errors than it has words
    """
    words = sum(clip[1] for clip in clips)
    return {
        "wer": sum(clip[0] for clip in clips) / words,
        "wer_capped": sum(min(clip[0], clip[1]) for clip in clips) / words,
        "median_wer": median(clip[0] / clip[1] for clip in clips),
        "median_wer_capped": median(min(clip[0] / clip[1], 1) for clip in clips),
        "cer": sum(clip[2] for clip in clips) / sum(clip[3] for clip in clips),
    }


def score(pairs: list[tuple[str, str]]) -> dict:
    """every measure with a 95% range, from scoring 1000 random redraws of the same clips"""
    clips = [count_errors(*pair) for pair in pairs]
    pick = random.Random(0)
    redraws = [measure(pick.choices(clips, k=len(clips))) for _ in range(1000)] if len(clips) >= clips_for_range else []
    result = {"clips": len(clips)}
    for name, value in measure(clips).items():
        spread = sorted(redraw[name] for redraw in redraws)
        result[name] = value
        result[f"{name}_range"] = [spread[25], spread[974]] if spread else None
    return result


def score_texts(pairs: list[tuple[str, str]], spelling: dict[str, str] | None = None) -> dict:
    """score pairs of reference and transcript as they were written, one pair for each clip"""
    spelling = load_spelling_map() if spelling is None else spelling
    pairs = [(normalize(reference, spelling), normalize(transcript, spelling)) for reference, transcript in pairs]
    empty = [str(number) for number, (reference, _) in enumerate(pairs, 1) if not reference]
    if empty or not pairs:
        raise ValueError(f"no words in the reference of clip {', '.join(empty)}" if empty else "there is nothing to score")
    return score(pairs)


def score_versions(spelling: dict[str, str]) -> dict[str, str]:
    """a hash of the spelling map and one of the code here, scores only compare when both are the same"""
    code = [inspect.getsource(part) for part in (clean, normalize, count_errors, measure, score)]
    return {
        "spelling_map_version": short_hash(sorted(spelling.items())),
        "score_version": short_hash([*code, clips_for_range, version("jiwer")]),
    }
