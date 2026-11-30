"""Credential guard for this Unit, distributed by the home harness. `pre-commit` runs it.

Do not edit it here: a local edit stops the next release at a conflict. Known false positives go in
`agent-workflow/hooks/known-false-positives.txt`, which belongs to this Unit.

A commit stops for two reasons:
- A staged file whose name is `.env`, `.env.<anything>` or `<name>.env`, compared without regard to
  case (`.env.example`, `.env.sample`, `.env.template` and `.env.dist` pass). A random token with no
  prefix cannot be recognised by its value, so the file that usually holds one is refused by name.
- New content that matches a known credential shape, or that assigns a long opaque value to a name
  containing secret, token, password or api key. For a modified or renamed text file only the added
  lines are read; a new, copied or type-changed file, and a UTF-16 file with a byte-order mark, is read whole. Other binary
  content is not read.

The value found is never printed, and a path is printed with any credential-shaped part masked, so a
stopped commit does not copy a credential into a terminal log or an agent's conversation. Paths are
never passed to another process: content is read by object id. Anything that keeps the check from
running stops the commit too.

Allowlist entries are read from the staged copy of the allowlist, so an exception lands in the same
commit as the file it excuses. A line equal to a staged path exempts that file from both checks; any
other line is the exact matched text of a false positive. A private-key header can be excused only
by path, because the header text is the same in every key.
"""

from __future__ import annotations

import codecs
import re
import subprocess
import sys

ALLOWLIST = b"agent-workflow/hooks/known-false-positives.txt"
ENV_ALLOWED_SUFFIXES = (b".example", b".sample", b".template", b".dist")
FILE_MODES = (b"100644", b"100755", b"120000")

# name, pattern, may an exact matched text excuse it
SHAPES = (
    ("OpenAI-style key", re.compile(rb"(?<![A-Za-z0-9_\-])sk-[A-Za-z0-9_\-]{16,}"), True),
    ("GitHub token", re.compile(rb"gh[pousr]_[A-Za-z0-9]{20,}"), True),
    ("GitHub fine-grained token", re.compile(rb"github_pat_[A-Za-z0-9_]{20,}"), True),
    ("AWS access key", re.compile(rb"(?:A3T[A-Z0-9]|AKIA|ASIA)[0-9A-Z]{12,}"), True),
    ("Slack token", re.compile(rb"xox[abprs]-[A-Za-z0-9\-]{16,}"), True),
    ("Google API key", re.compile(rb"AIza[A-Za-z0-9_\-]{30,}"), True),
    ("private key", re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"), False),
)
ASSIGNED_KIND = "secret assigned a long value"
_KEYWORD = re.compile(rb"secret|token|passw(?:or)?d|api[_\-]?key", re.IGNORECASE)
_NAME = re.compile(rb"[A-Za-z0-9_.\-]+")
# From the end of the name: an optional closing quote, the assignment, then the value.
_AFTER_NAME = re.compile(
    rb"[\"']?[ \t]*(?::|=)[ \t]*"
    rb"(?:(?P<q>[\"'])(?P<quoted>[A-Za-z0-9+/_=.~\-]{32,})(?P=q)"
    rb"|(?P<bare>[A-Za-z0-9+/_=.~\-]{32,})(?=[ \t]*(?:$|[#,;\r])))"
)
_DIGIT = re.compile(rb"[0-9]")
_LETTER = re.compile(rb"[A-Za-z]")
_UPPER = re.compile(rb"[A-Z]")
_FILE_LIKE = re.compile(rb"\.[A-Za-z]{1,5}$")
_REFERENCE = re.compile(rb"[A-Za-z_$][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)+")
# For display only: anything a credential could hide in, without the detection boundaries.
_DISPLAY_MASKS = tuple(re.compile(p) for p in (
    rb"sk-[A-Za-z0-9_\-]{16,}", rb"gh[pousr]_[A-Za-z0-9]{20,}", rb"github_pat_[A-Za-z0-9_]{20,}",
    rb"(?:A3T[A-Z0-9]|AKIA|ASIA)[0-9A-Z]{12,}", rb"xox[abprs]-[A-Za-z0-9\-]{16,}", rb"AIza[A-Za-z0-9_\-]{30,}",
))
_OPAQUE_RUN = re.compile(rb"[A-Za-z0-9+_=\-]{24,}")
_VALUE_RUN = re.compile(rb"[A-Za-z0-9+_=.~\-]{32,}")


class GuardError(Exception):
    """The check could not run; the commit stops without saying more than the cause."""


def is_null(object_id: str) -> bool:
    return set(object_id) == {"0"}


def git(*args: str, data: bytes | None = None) -> bytes:
    try:
        result = subprocess.run(["git", *args], input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError as error:
        raise GuardError(f"git could not be started ({error.__class__.__name__})") from None
    if result.returncode != 0:
        raise GuardError(f"git {args[0]} failed")
    return result.stdout


def changes():
    """(status, new mode, old id, new id, path) for each staged change, read NUL-delimited."""
    fields = git("diff", "--cached", "--raw", "-z", "-M", "--no-abbrev", "--no-ext-diff").split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    index = 0
    while index < len(fields):
        meta = fields[index]
        if not meta.startswith(b":"):
            raise GuardError("unexpected git diff --raw output")
        _old_mode, new_mode, old_id, new_id, status = meta[1:].split(b" ")
        status = status[:1]
        if status in (b"R", b"C"):
            path = fields[index + 2]
            index += 3
        else:
            path = fields[index + 1]
            index += 2
        yield status, new_mode, old_id.decode(), new_id.decode(), path


def read_blobs(ids: list[str]) -> dict[str, bytes]:
    """Every blob in one `git cat-file --batch`; a missing object stops the check."""
    wanted = sorted(set(ids))
    if not wanted:
        return {}
    out = git("cat-file", "--batch", data=("\n".join(wanted) + "\n").encode())
    blobs: dict[str, bytes] = {}
    position = 0
    for object_id in wanted:
        end = out.index(b"\n", position)
        header = out[position:end].split(b" ")
        if len(header) != 3 or header[1] != b"blob" or header[0].decode() != object_id:
            raise GuardError("an object could not be read")
        size = int(header[2])
        body_end = end + 1 + size
        if body_end >= len(out) or out[body_end:body_end + 1] != b"\n":
            raise GuardError("an object was read incompletely")
        blobs[object_id] = out[end + 1:body_end]
        position = body_end + 1
    if position != len(out):
        raise GuardError("git cat-file returned more than was asked")
    return blobs


def staged_allowlist() -> bytes:
    listed = git("ls-files", "-z", "-s", "--", ALLOWLIST.decode()).split(b"\0")
    entry = next((line for line in listed if line.endswith(b"\t" + ALLOWLIST)), None)
    if entry is None:
        return b""
    object_id = entry.split(b" ")[1].decode()
    return read_blobs([object_id])[object_id]


def utf16_text(data: bytes) -> bytes | None:
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        try:
            return data.decode("utf-16").encode("utf-8")
        except UnicodeDecodeError:
            raise GuardError("a UTF-16 file could not be decoded") from None
    return None


def is_binary(data: bytes) -> bool:
    return b"\0" in data[:8000]


def whole(data: bytes):
    for number, line in enumerate(data.split(b"\n"), start=1):
        yield number, line


def added_in_diff(old_id: str, new_id: str):
    """Lines a blob-to-blob diff adds; no path is involved, so no attribute changes how it reads."""
    patch = git("diff", "-U0", "--inter-hunk-context=0", "--no-color", "--no-ext-diff", "--no-textconv",
                "-a", old_id, new_id)
    number = 0
    in_hunk = False
    for raw in patch.split(b"\n"):
        if raw.startswith(b"@@ "):
            number = int(raw.split(b" ")[2][1:].split(b",")[0])
            in_hunk = True
        elif not in_hunk:
            continue
        elif raw.startswith(b"+"):
            yield number, raw[1:]
            number += 1
        elif raw.startswith(b" "):
            number += 1


def assigned_secrets(line: bytes):
    """Long opaque values assigned to a name containing a secret-like word."""
    # Each name is scanned once, so a long line costs time in proportion to its length.
    for name in _NAME.finditer(line):
        if not _KEYWORD.search(name.group(0)):
            continue
        start, end = name.span()
        match = _AFTER_NAME.match(line, end)
        if match is None:
            continue
        value = match.group("quoted") or match.group("bare")
        if not (_DIGIT.search(value) and _LETTER.search(value)):
            continue
        if _REFERENCE.fullmatch(value) and not value.startswith(b"eyJ"):
            continue  # a code reference such as process.env.SOME_NAME_2026
        if (b"/" in value and not _UPPER.search(value)) or value.startswith((b"./", b"../", b"~/")):
            continue  # a path
        if _FILE_LIKE.search(value):
            continue  # a file name
        yield line[start:match.end()]


def hits(line: bytes):
    """(kind, matched text, excusable by text) for one line of new content."""
    for name, pattern, excusable in SHAPES:
        for match in pattern.finditer(line):
            yield name, match.group(0), excusable
    for text in assigned_secrets(line):
        yield ASSIGNED_KIND, text, True


def masked(path: bytes) -> str:
    """A path safe to print: credential-shaped parts hidden, control characters escaped."""
    for pattern in _DISPLAY_MASKS:
        path = pattern.sub(b"***", path)
    # A prefix-less token: anything the assignment check could take for a value (32 or more value
    # characters with letters and digits; a name cannot hold "/"), and shorter runs of 24 or more
    # with digits and either capitals or no word separators.
    path = _VALUE_RUN.sub(lambda m: b"***" if _DIGIT.search(m.group(0)) and _LETTER.search(m.group(0))
                          else m.group(0), path)
    path = _OPAQUE_RUN.sub(lambda m: b"***" if _DIGIT.search(m.group(0)) and (
        _UPPER.search(m.group(0)) or not re.search(rb"[_\-]", m.group(0))) else m.group(0), path)
    text = path.decode("utf-8", "replace")
    return "".join(ch if ch.isprintable() else f"\\x{ord(ch):02x}" for ch in text)


def is_env_name(path: bytes) -> bool:
    base = path.rsplit(b"/", 1)[-1].lower()
    if base == b".env" or (base.endswith(b".env") and len(base) > 4):
        return True
    if base.startswith(b".env."):
        return base[4:] not in ENV_ALLOWED_SUFFIXES
    return False


def main() -> int:
    allowed = {line for line in staged_allowlist().replace(b"\r\n", b"\n").split(b"\n")
               if line.strip() and not line.lstrip().startswith(b"#")}

    entries = [entry for entry in changes() if entry[0] != b"D" and entry[4] not in allowed]
    readable = [entry for entry in entries if entry[1] in FILE_MODES and not is_null(entry[3])]
    blobs = read_blobs([e[3] for e in readable] + [e[2] for e in readable if e[0] in (b"M", b"R") and not is_null(e[2])])

    report: list[str] = []
    for status, _mode, _old_id, _new_id, path in entries:
        if is_env_name(path):
            report.append(f"{masked(path)}: a .env file")

    for status, _mode, old_id, new_id, path in readable:
        new = blobs[new_id]
        decoded = utf16_text(new)
        if decoded is not None:
            lines = whole(decoded)
        elif is_binary(new):
            continue
        elif status in (b"M", b"R") and not is_null(old_id) and not is_binary(blobs[old_id]) \
                and not blobs[old_id].startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
            lines = added_in_diff(old_id, new_id)
        else:
            lines = whole(new)
        seen = set()
        for number, line in lines:
            for kind, text, excusable in hits(line):
                if excusable and text in allowed:
                    continue
                entry = f"{masked(path)}:{number}: {kind}"
                if entry not in seen:
                    seen.add(entry)
                    report.append(entry)

    if report:
        print("pre-commit: the credential guard stopped this commit (values are not shown):", file=sys.stderr)
        for entry in report:
            print(f"  {entry}", file=sys.stderr)
        print("Take the value out and keep it outside Git. For a known false positive, stage a line in\n"
              f"{ALLOWLIST.decode()} with the exact matched text, or the file's path, and a\n"
              "comment line above it saying why. Do not make --no-verify a habit.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Git writes paths as UTF-8; match it rather than the console code page Python would pick.
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except GuardError as error:
        print(f"pre-commit: the credential guard could not check this commit: {error}. Commit stopped.",
              file=sys.stderr)
        sys.exit(1)
    except Exception as error:  # noqa: BLE001 - any failure must stop the commit, and must not echo data
        print(f"pre-commit: the credential guard failed ({error.__class__.__name__}). Commit stopped.",
              file=sys.stderr)
        sys.exit(1)
