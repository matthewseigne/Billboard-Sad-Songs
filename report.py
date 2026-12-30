"""Print a script's output and save the same text in results/."""
import io
from contextlib import redirect_stdout
from pathlib import Path

RESULTS = Path(__file__).parent / "results"


def save_report(main, name):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        main()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / name).write_text(buffer.getvalue(), encoding="utf-8")
    print(buffer.getvalue(), end="")
