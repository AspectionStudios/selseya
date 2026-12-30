# Flow 8 baseline

[Download the offline Studio](https://github.com/AspectionStudios/selseya/releases/tag/flow-8) and check its SHA-256 against SHA256SUMS. Compare.wav plays Flow 7 then Flow 8 for Fenrir, then repeats that order for Heart.

The commands in Results.md use the extracted release layout. In this repository run these commands from the root at tag flow-8 in a POSIX shell with Python 3.11 or later.

    export PYTHONPATH="$PWD:$PWD/tts:$PWD/tts/studio"
    python tts/studio/ingest.py
    cd tts/milestones/flow-8
    python probe.py
    python verify_exports.py
