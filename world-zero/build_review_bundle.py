"""Package the checked-in world source into two review modes, without duplicate tracked HTML."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
NAME = "ORIGINS-Quebrada-Ciega-Revision.zip"
ATLAS = "ORIGINS-Atlas.html"
WALK = "ORIGINS-Quebrada-Ciega-Encuentro.html"
GUIDE = """ORIGINS · Quebrada Ciega
Extrae todos los archivos en la misma carpeta.
Abre ORIGINS-Atlas.html para el mapa, o ORIGINS-Quebrada-Ciega-Encuentro.html para recorrerlo a pie.
No requiere red, Minecraft ni instalar software. Ambas vistas provienen de los mismos datos editables.
Quebrada Ciega es un sector de prueba: no representa el continente construido. Hunts y recursos son propuestas.
La galería tiene un encuentro de navegador, no un jefe, fauna o instalación multijugador de Minecraft.
"""

def run(name, *args):
    subprocess.run([sys.executable, str(ROOT / name), *map(str, args)], check=True)

def make(out):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    run("world.py", out)
    geometry = out / "Quebrada-Ciega.json"
    digest = sha256(geometry.read_bytes()).hexdigest()
    run("build_atlas.py", "--geometry", geometry, "--source-ref", digest, "--output", out / ATLAS)
    run("build_encounter.py", "--out", out / WALK)
    parts = [(ATLAS, (out / ATLAS).read_bytes()), (WALK, (out / WALK).read_bytes()),
             ("LEEME.txt", GUIDE.encode())]
    with ZipFile(out / NAME, "w") as archive:
        for name, payload in parts:
            member = ZipInfo(name, (2026, 12, 16, 0, 0, 0))
            member.external_attr = 0o100644 << 16
            archive.writestr(member, payload, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(out / NAME) as archive:
        assert archive.testzip() is None and archive.namelist() == [p[0] for p in parts]
        for name, payload in parts:
            assert archive.read(name) == payload
    print("Geometry SHA-256:", digest)
    print("Review ZIP:", out / NAME)

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build")
    make(parser.parse_args().output_dir)
