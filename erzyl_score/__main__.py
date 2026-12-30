import argparse
import json
import sys
from pathlib import Path

from erzyl_score import load_spelling_map, score_texts, score_versions


def main() -> None:
    parser = argparse.ArgumentParser(prog="erzyl_score", description="score transcripts against what was said")
    parser.add_argument("references", type=Path, help="what was said, one clip on each line")
    parser.add_argument("transcripts", type=Path, help="what the model wrote, in the same order")
    args = parser.parse_args()
    try:
        references, transcripts = (
            path.read_text(encoding="utf-8").splitlines() for path in (args.references, args.transcripts)
        )
        # a blank transcript is a model that heard nothing, but a missing line would shift every clip after it
        pairs = list(zip(references, transcripts, strict=True))
        spelling = load_spelling_map()
        result = score_versions(spelling) | {"scores": score_texts(pairs, spelling)}
    except (OSError, ValueError) as error:
        sys.exit(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
