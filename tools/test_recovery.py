"""Exercise the Windows autosave guard only in a private copy of a clean GPU build."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from capture_checkpoint import digest, prepare_package
from check_release import require


def check_recovery(args):
    package, output, exe, _, env = prepare_package(args)
    with tempfile.TemporaryDirectory(dir=output, prefix="game-") as temp:
        game = Path(temp)/"first"
        shutil.copytree(package, game)
        for src, name in [(args.rom, "test.gba"), (args.bios, "bios.bin"), (args.save, "test.sav")]:
            shutil.copyfile(src, game/name)

        def command():
            return [game/exe, "--rom", game/"test.gba", "--bios", game/"bios.bin",
                    "--save-path", game/"test.sav", "--volume", "0", "--view-width", "240"]

        with (output/"interrupted.log").open("wb") as stream:
            proc = subprocess.Popen(command(), cwd=game, env=env, stdout=stream, stderr=subprocess.STDOUT)
            try:
                deadline = time.monotonic() + 240
                marker = game/"test.suspend.pending"
                while time.monotonic() < deadline:
                    require(proc.poll() is None, "Premature exit")
                    if marker.exists() and marker.stat().st_size >= 42:
                        break
                    time.sleep(0.25)
                else:
                    raise TimeoutError("No complete autosave marker")
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.wait(timeout=15)
        pending = marker.read_bytes()
        snapshot = (game/"test.suspend.state").read_bytes()
        frame, fingerprint = pending.decode().split()
        require(fingerprint == digest(args.save, "sha1"), "Autosave does not match the input save")
        require(int(frame) >= 1800 and snapshot, "Missing periodic snapshot")
        game = game.rename(Path(temp)/"moved package")

        def restart(name, expected):
            log = output/(name+".log")
            with log.open("wb") as stream:
                subprocess.run(command()+["--exit-at-frame", "12"], cwd=game, env=env, stdout=stream,
                               stderr=subprocess.STDOUT, timeout=90, check=True)
            data = log.read_text(errors="replace")
            require(("suspend_resumed " in data) == expected, name+" resume mismatch")
            require(not (game/"test.suspend.pending").exists(), name+" marker not cleared")
            require(digest(game/"test.sav") == digest(args.save), name+" battery save changed")

        restart("resume", True)
        restart("clean", False)
        (game/"test.suspend.state").write_bytes(snapshot)
        (game/"test.suspend.pending").write_bytes((frame+"\n"+"0"*40+"\n").encode())
        restart("unmatched", False)
        report = {"frame": int(frame), "exe": digest(game/exe), "save": digest(args.save),
                  "snapshot": hashlib.sha256(snapshot).hexdigest(),
                  "resumed_after_move": True, "clean_start": True, "stale_marker_ignored": True}
        (output/"report.json").write_text(json.dumps(report, indent=2))
        print("PASS moved resume, clean restart, stale marker, unchanged EEPROM")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("package", "rom", "bios", "save", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    check_recovery(cli.parse_args())
