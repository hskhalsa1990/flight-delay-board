"""Windows app: opens the bundled app.html in the default browser (works offline)."""
import shutil, sys, webbrowser
from pathlib import Path

src = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "app.html"
dst = Path.home() / "FlightDelayBoard" / "app.html"
dst.parent.mkdir(exist_ok=True)
shutil.copy(src, dst)
webbrowser.open(dst.as_uri())
