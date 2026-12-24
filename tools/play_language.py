"""Local language selector. Each language has a separate persistent save directory."""
import argparse
import os
import hashlib
from pathlib import Path
import subprocess
import tempfile

from check_release import ROOT, require
from capture_checkpoint import digest
from language_pack import restore, validate, USA


def run(args):
    locale = args.locale
    if not locale:
        choice = input("1. English (USA)\n2. Español latino\n3. Español de España\n> ").strip()
        require(choice in ("1","2","3"), "Selecciona 1, 2 o 3")
        locale = {"1":"en-US","2":"es-419","3":"es-ES"}[choice]
    exe = args.exe.resolve(strict=True)
    bios = args.bios.resolve(strict=True)
    require(digest(bios,"sha1") == "300c20df6731a33952ded8c436f7f186d25d3492", "Wrong BIOS")
    data = args.data.resolve()/locale
    require(not data.is_relative_to(ROOT), "Keep saves outside source")
    usa = validate(args.usa.read_bytes(), USA)
    image = restore(usa,args.pack.read_bytes()) if locale != "en-US" else usa
    env = os.environ.copy()
    env.pop("BF_SPAIN_TEXT", None)
    overlay = None
    if locale == "es-ES":
        overlay = args.pack.resolve().with_name("es-ES.v8.bftext")
        require(overlay.is_file() and hashlib.sha1(overlay.read_bytes()).hexdigest() ==
                "c1903b481ef8a0ba5b9a54d3f97ccf1c17defe2d", "Revisa el paquete de español de España")
        require(b"BF_SPAIN_TEXT" in exe.read_bytes() or
                "BF_SPAIN_TEXT".encode("utf-16le") in exe.read_bytes(),
                "Actualiza el ejecutable para usar el español de España")
        env["BF_SPAIN_TEXT"] = str(overlay)
    data.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bf-lang-") as temp:
        rom = Path(temp)/"game.gba"
        rom.write_bytes(image)
        if args.check_save:
            from first_save import ROUTES, LOAD_IMAGE, verify
            from replay_route import run as replay
            output = data/"restart"
            replay(argparse.Namespace(exe=exe,config=args.config,rom=rom,bios=bios,
                   save=args.check_save,inputs=ROUTES/"load-slot-one.txt",resume=None,
                   shortcuts=False,overlay=overlay,frames=1050,output=output,reference=None,expect_save=False))
            identity = dict(exe=digest(exe),config=digest(args.config),rom=digest(rom))
            key = "ES" if locale != "en-US" else "USA"
            require(verify(output,identity,"load-slot-one.txt",1050,LOAD_IMAGE[key]) ==
                    digest(args.check_save), "Unexpected save")
            print("PASS",locale,"localized restart")
            return
        subprocess.run([exe,"--rom",rom,"--bios",bios,"--save-path",data/"game.sav",
                        "--state-dir",data],cwd=exe.parent,check=True,env=env)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("usa","pack","data","exe","bios"):
        cli.add_argument("--"+name, type=Path, required=True)
    cli.add_argument("--locale", choices=["en-US","es-419","es-ES"])
    cli.add_argument("--config", type=Path)
    cli.add_argument("--check-save",type=Path)
    args = cli.parse_args()
    require(not args.check_save or args.config, "Verification requires --config")
    run(args)
