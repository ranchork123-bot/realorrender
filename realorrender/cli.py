from __future__ import annotations
import argparse, json, sys
from . import __version__

GIT_URL = "git+https://github.com/ranchork123-bot/realorrender.git"
PIP_WEB = f'pip install "realorrender[web] @ {GIT_URL}"'


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="realorrender", description="Check before you post. Signals, not proof.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd")
    c = sub.add_parser("check", help="check a file (image, text, pdf, docx, video)")
    c.add_argument("path")
    c.add_argument("--json", action="store_true", help="print JSON")
    c.add_argument("--c2pa-only", action="store_true", help="only read Content Credentials; no models, instant")
    t = sub.add_parser("text", help="check pasted text (use - to read stdin)")
    t.add_argument("text")
    t.add_argument("--json", action="store_true")
    s = sub.add_parser("serve", help="start the local web app (installable PWA)")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    a = p.parse_args(argv)
    try:
        if a.cmd == "check":
            from .analyze import analyze_file
            r = analyze_file(a.path, c2pa_only=a.c2pa_only)
        elif a.cmd == "text":
            from .analyze import analyze_text
            r = analyze_text(sys.stdin.read() if a.text == "-" else a.text)
        elif a.cmd == "serve":
            try:
                import uvicorn
            except ImportError:
                print("Web extras missing. Run: " + PIP_WEB, file=sys.stderr)
                return 2
            print(f"RealOrRender running at http://{a.host}:{a.port}  (files are processed on this machine)")
            uvicorn.run("realorrender.server:app", host=a.host, port=a.port, log_level="warning")
            return 0
        else:
            p.print_help()
            return 0
    except FileNotFoundError:
        print(f"No such file: {a.path}", file=sys.stderr)
        return 2
    except RuntimeError as e:  # missing model extras, no frames read, etc. One line, no traceback.
        print(str(e), file=sys.stderr)
        return 2
    print(json.dumps(r.to_dict(), indent=2) if a.json else r.to_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
