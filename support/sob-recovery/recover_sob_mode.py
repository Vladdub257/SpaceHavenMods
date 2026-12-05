"""Create a separate local manual save with the historical SOB mode cleared."""
import argparse
import ctypes
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import uuid
import xml.etree.ElementTree as ET


MODE = "thisismyshipnow.dismantleMode"
ORIGIN = "scraporblocks.dismantleSource"
MODES = {"scrap": "1", "blocks": "2"}
NATIVE_ENTRY = re.compile(rb'<l[ \t]+vn="thisismyshipnow\.dismantleMode"[ \t]+v="[12]"[ \t]*/>')


class Refused(Exception):
    """Fixed diagnostic for an unsupported or changed input."""


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def path_type(path):
    entry = path.lstat()
    require(not path.is_symlink() and not entry.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            "Linked, redirected or cloud-placeholder paths are unsupported.")
    require(stat.S_ISREG(entry.st_mode) or stat.S_ISDIR(entry.st_mode), "Unsupported filesystem entry.")
    return entry


def checkpoint_path(argument):
    selected = Path(argument)
    require(selected.is_absolute() and ".." not in selected.parts and not selected.drive.startswith("\\"),
            "Select an absolute path on a local Windows drive.")
    require(all(":" not in part and part.rstrip(". ") == part for part in selected.parts[1:]),
            "Alternate streams and ambiguous Windows names are unsupported.")
    require(selected.name == "save" and selected.parent.parent.name == "savegames",
            "Select a manual checkpoint at savegames/<slot>/save.")
    require(selected.parent.name.casefold() not in ("_temp",), "Temporary slots are unsupported.")
    for component in (*reversed(selected.parents), selected):
        require(stat.S_ISDIR(path_type(component).st_mode), "The selected checkpoint path is not a directory.")
    real = selected.resolve(strict=True)
    require(real == selected, "Select the canonical checkpoint path.")
    root = ctypes.windll.kernel32
    fs_name = ctypes.create_unicode_buffer(32)
    require(root.GetDriveTypeW(str(real.anchor)) == 3 and root.GetVolumeInformationW(
        str(real.anchor), None, 0, None, None, None, fs_name, len(fs_name)
    ) and fs_name.value == "NTFS", "Recovery requires a fixed local NTFS volume.")
    return real


def manifest(directory):
    require(stat.S_ISDIR(path_type(directory).st_mode), "Checkpoint directory is unavailable.")
    result = {}
    pending = [directory]
    while pending:
        for path in sorted(pending.pop().iterdir()):
            require(":" not in path.name and path.name.rstrip(". ") == path.name, "Ambiguous checkpoint filename.")
            relative = path.relative_to(directory)
            if stat.S_ISDIR(path_type(path).st_mode):
                pending.append(path)
                result[relative] = None
            else:
                result[relative] = hashlib.sha256(path.read_bytes()).digest()
    return result


def xml(data):
    require(b"\x00" not in data and not re.search(br"<!\s*(?:DOCTYPE|ENTITY)", data, re.I),
            "Unsupported XML encoding or declaration.")
    try:
        data.decode("utf-8")
        parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True))
        return ET.fromstring(data, parser=parser)
    except (UnicodeError, ET.ParseError, LookupError) as error:
        raise Refused("Malformed or unsupported native XML.") from error


def one(parent, name):
    children = parent.findall(name)
    require(len(children) == 1, "Missing or ambiguous native XML structure.")
    return children[0]


def cleared_game(data, expected):
    root = xml(data)
    require(root.tag == "game", "Unexpected native checkpoint root.")
    values = one(one(root, "gamedata"), "valuesForGame")
    entries = [e for e in values if e.tag == "l" and e.get("vn") == MODE]
    require(len(entries) == 1, "Expected exactly one saved dismantling mode assignment.")
    require(not any(e.get("vn") == ORIGIN for e in values), "This mode has a provenance marker and is ineligible.")
    entry = entries[0]
    require(entry.attrib == {"vn": MODE, "v": expected} and len(entry) == 0 and not entry.text,
            "The saved mode does not match the requested historical value.")
    matches = list(NATIVE_ENTRY.finditer(data))
    require(len(matches) == 1, "The exact native mode entry is missing or ambiguous.")
    match = matches[0]
    changed = data[:match.start()] + data[match.end():]
    index = list(values).index(entry)
    if entry.tail:
        if index:
            previous = values[index - 1]
            previous.tail = (previous.tail or "") + entry.tail
        else:
            values.text = (values.text or "") + entry.tail
    values.remove(entry)
    require(ET.tostring(root) == ET.tostring(xml(changed)), "XML verification rejected an unrelated structural change.")
    return changed


def game_closed():
    command = (
        "$ErrorActionPreference='Stop'; "
        "$p=@(Get-CimInstance Win32_Process | Where-Object { "
        "$_.Name -ieq 'SpaceHaven.exe' -or ($_.Name -match '^javaw?\\.exe$' "
        "-and (!$_.CommandLine -or $_.CommandLine -match 'spacehaven|StartPhase5')) }); "
        "if ($p.Count) { exit 3 }"
    )
    try:
        probe = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Refused("Could not verify that Space Haven is closed.") from error
    require(probe.returncode == 0, "Close Space Haven and retry. A game process is present or process validation failed.")


def create_recovery(checkpoint, expected, prompt=input):
    game_closed()
    original = manifest(checkpoint)
    info_file = Path("info")
    game_file = Path("game")
    require(original.get(info_file) is not None and original.get(game_file) is not None
            and not any(p.name.casefold() == "away_game" for p in original), "Incomplete or unsupported manual checkpoint.")
    info_bytes = (checkpoint / info_file).read_bytes()
    game_bytes = (checkpoint / game_file).read_bytes()
    require(hashlib.sha256(info_bytes).digest() == original[info_file]
            and hashlib.sha256(game_bytes).digest() == original[game_file], "The checkpoint changed while it was inspected.")
    info = xml(info_bytes)
    require(info.tag == "info" and info.get("version") == "21" and info.get("away", "0") == "0",
            "Recovery supports native format 21 manual checkpoints without an active away mission.")
    changed = cleared_game(game_bytes, MODES[expected])
    savegames = checkpoint.parent.parent
    destination = savegames / ("SOB-Recovered-" + uuid.uuid4().hex)
    print(f"Selected checkpoint: {checkpoint}")
    print(f"Saved mode: {expected}. The new slot {destination.name} will inherit dismantling mode from the external configuration.")
    print("The original checkpoint, historical Recycler multiplier and accounting are preserved.")
    if prompt("With Space Haven closed and cloud or folder sync paused, type RECOVER to create the copy: ") != "RECOVER":
        return None

    game_closed()
    require(manifest(checkpoint) == original, "The source checkpoint changed after confirmation.")
    with tempfile.TemporaryDirectory(prefix="sob-recovery-", dir=savegames.parent) as temp:
        stage = Path(temp) / "slot"
        staged_checkpoint = stage / "save"
        staged_checkpoint.mkdir(parents=True)
        for relative, digest in sorted(original.items(), key=lambda item: len(item[0].parts)):
            source = checkpoint / relative
            target = staged_checkpoint / relative
            mode = path_type(source).st_mode
            if digest is None:
                require(stat.S_ISDIR(mode), "Source directory changed during copying.")
                target.mkdir()
            else:
                require(stat.S_ISREG(mode), "Source file changed during copying.")
                shutil.copyfile(source, target)
        require(manifest(staged_checkpoint) == original, "The staged checkpoint differs from the verified source.")
        (staged_checkpoint / game_file).write_bytes(changed)
        wanted = dict(original)
        wanted[game_file] = hashlib.sha256(changed).digest()
        game_closed()
        require(path_type(savegames) and manifest(checkpoint) == original and manifest(staged_checkpoint) == wanted,
                "Source or staged contents changed before publication.")
        # Windows rename on this volume fails if any entry already occupies the destination.
        try:
            os.rename(stage, destination)
        except FileExistsError as error:
            raise Refused("The new slot name already exists. The existing slot was preserved.") from error
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, help="Absolute path to the exact savegames/<slot>/save folder.")
    parser.add_argument("--expected-mode", required=True, choices=tuple(MODES))
    options = parser.parse_args()
    require(os.name == "nt", "This helper requires Windows.")
    require(__import__("sys").stdin.isatty(), "Run in an interactive terminal.")
    result = create_recovery(checkpoint_path(options.checkpoint), options.expected_mode)
    if result is None:
        print("Cancelled. No recovery slot was written.")
    else:
        print(f"Created {result.name}. Select it in Space Haven's stock Load Game menu.")


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        raise SystemExit(f"Recovery stopped: {error}") from None
    except (OSError, EOFError, KeyboardInterrupt):
        raise SystemExit("Recovery stopped. Check local access and whether a destination already exists.") from None
