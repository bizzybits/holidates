"""Inline the trusted public config of a staged static site before publication."""
import argparse
from pathlib import Path


def embed(stage):
    page = stage / "index.html"
    markup = page.read_text(encoding="utf-8")
    config = (stage / "config.js").read_text(encoding="utf-8")
    if "HOLIDATES_FORM_URL" in config:
        raise ValueError("Remove the private form setting before publishing")
    if "</script" in config.lower():
        raise ValueError("Escape < in public JSON before embedding")
    start = "<!-- HOLIDATES_PUBLIC_START -->"
    end = "<!-- HOLIDATES_PUBLIC_END -->"
    if start in markup or end in markup:
        if markup.count(start) != 1 or markup.count(end) != 1:
            raise ValueError("Invalid public configuration markers")
        before, rest = markup.split(start)
        _, after = rest.split(end)
    else:
        before, after = markup.split('<script src="config.js"></script>')
    page.write_text(f"{before}{start}<script>{config}</script>{end}{after}", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path, help="Deployment copy containing index.html and config.js")
    embed(parser.parse_args().stage)
