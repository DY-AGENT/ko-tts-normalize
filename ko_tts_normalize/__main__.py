"""python -m ko_tts_normalize "text"   or   echo text | python -m ko_tts_normalize"""

import sys

from .normalize import normalize


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1:
        print(normalize(" ".join(sys.argv[1:])))
    else:
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")
        for line in sys.stdin:
            sys.stdout.write(normalize(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
