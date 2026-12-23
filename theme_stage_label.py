"""Copy a WordPress stylesheet while labelling its conventional theme header."""
import argparse
from pathlib import Path
import re
import sys

_HEADER_BUDGET = 8192
_OPEN = re.compile(rb"\A(?:\xef\xbb\xbf)?[ \t\r\n]*/\*")
_LINE = rb"^[ \t*]*%s[ \t]*:[ \t]*(?P<value>[^\r\n]*?)[ \t]*(?=\r?$)"


def staging_copy(data: bytes) -> bytes:
    """Edit only the unique Theme Name in the leading multiline CSS comment."""
    header = data[:_HEADER_BUDGET]
    opened = _OPEN.match(header)
    end = header.find(b"*/", opened.end()) if opened else -1
    if end < 0:
        raise ValueError("expected a complete leading CSS comment in the first 8 KiB")
    content = header[opened.end():end]
    names = list(re.finditer(_LINE % b"Theme Name", content, re.M | re.I))
    versions = list(re.finditer(_LINE % b"Version", content, re.M | re.I))
    if len(names) != 1 or not names[0]["value"] or len(versions) > 1:
        raise ValueError("expected one nonempty Theme Name and at most one Version")
    name = names[0]["value"]
    marker = b" [staging]"
    if name.endswith(marker):
        return data
    if versions and versions[0]["value"]:
        version = re.escape(versions[0]["value"])
        name = re.sub(rb" - [vV]?" + version + rb"$", b"", name)
    if end + len(name) + len(marker) - len(names[0]["value"]) + 2 > _HEADER_BUDGET:
        raise ValueError("staging label would move the header past the first 8 KiB")
    start, stop = names[0].span("value")
    return data[:opened.end() + start] + name + marker + data[opened.end() + stop:]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("new_output", type=Path, help="new file; existing files are never overwritten")
    args = parser.parse_args(argv)
    try:
        result = staging_copy(args.source.read_bytes())
        with args.new_output.open("xb") as output:
            output.write(result)
    except (OSError, ValueError) as exc:
        print(f"theme-stage-label: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
