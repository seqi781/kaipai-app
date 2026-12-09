"""开拍 (Kaipai) v2."""

# True in the packaged desktop build, where lev is compiled into one native module (Nuitka sets __compiled__).
COMPILED = "__compiled__" in globals()


def _dist() -> dict:
    """How this copy was installed: deploy/npm/build.py writes _dist.json ({"dist": "npm", "version"}) into the
    npm package; a source checkout has none ({})."""
    import json
    from pathlib import Path
    try:
        d = json.loads((Path(__file__).resolve().parent / "_dist.json").read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


DIST = _dist()
INSTALLED = COMPILED or bool(DIST)  # an installed build (desktop or npm), not a developer's source checkout

_RUN = ("import sys, importlib; m = importlib.import_module(sys.argv.pop(1)); "
        "(getattr(m, 'main', None) or m.mcp.run)()")


def module_args(module: str, *args: str) -> list[str]:
    """What comes after `python` to run one of our modules (a plugin server, lev.cli …). Usually `-m module`;
    a compiled build can't run a module with -m, so it imports it and calls main() (or the plugin's mcp.run())."""
    # -P: don't look in the current folder first (a folder called lev there would win over the compiled one)
    return (["-P", "-c", _RUN, module] if COMPILED else ["-m", module]) + list(args)
