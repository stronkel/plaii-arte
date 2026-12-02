#!/usr/bin/env python3
"""Rehace indice.json (y la lista.json de cada consola en juegos/) con la huella SHA-256 de cada imagen.

Uso:  python herramientas/indice.py               (desde la raíz del repositorio)
      python herramientas/indice.py --comprobar   (solo revisa; no escribe)

Plaii baja indice.json al arrancar y, con él, el arte de consola nuevo o cambiado y las listas de
juegos. Las imágenes de cada juego las baja cuando las necesita.
No hace falta lanzarlo a mano: la acción de GitHub lo hace en cada subida.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Arte de consola: carpeta → extensiones admitidas.
CONSOLA = {"sistemas": ("png", "jpg"), "marcos": ("png",), "heroes": ("png", "jpg"), "logos": ("svg",)}
# Arte de juego: juegos/<consola>/<carpeta>/<Nombre>.png|jpg
# (juegos/todas/<carpeta>/: sin separar por consola; Plaii lo busca por nombre si la consola no lo tiene)
JUEGO = ("cajas", "iconos", "logos", "banners", "sonidos")
# Extensiones admitidas por carpeta de juego (sonidos: clips de audio en Ogg Vorbis)
EXT_JUEGO = {"sonidos": (".ogg",)}
ID = re.compile(r"^[a-z0-9_-]+$")
# Identificadores que Plaii conoce hoy (los demás se aceptan, pero se avisa).
CONOCIDOS = {
    "3ds", "arcade", "dc", "epic", "gb", "gba", "gbc", "gc", "gg", "gog", "md", "ms", "n64", "nds",
    "neogeo", "nes", "pce", "pcecd", "ps1", "ps2", "ps3", "psp", "saturn", "snes", "steam", "switch",
    "wii", "wiiu", "windows", "switch2", "ps4", "ps5", "xbox", "xbox360", "xboxone", "xboxseries",
}


def huella(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def escribir(destino: Path, datos: dict, solo_comprobar: bool) -> bool:
    texto = json.dumps(datos, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if solo_comprobar or (destino.exists() and destino.read_text(encoding="utf-8") == texto):
        return False
    destino.write_text(texto, encoding="utf-8")
    return True


def main() -> int:
    solo_comprobar = "--comprobar" in sys.argv
    archivos = {}
    errores = []
    avisos = set()
    # --- Consolas ---
    for tipo, exts in CONSOLA.items():
        carpeta = RAIZ / tipo
        if not carpeta.is_dir():
            continue
        vistos = {}
        for f in sorted(carpeta.iterdir()):
            if f.name.startswith(".") or f.is_dir():
                continue
            ext = f.suffix[1:]
            if not ID.match(f.stem) or ext not in exts:
                errores.append(f"{tipo}/{f.name}: debe llamarse <consola>.{' o .'.join(exts)}, en minúsculas y sin espacios")
                continue
            if f.stem in vistos:
                errores.append(f"{tipo}/{f.name}: ya está {tipo}/{vistos[f.stem]} (deja solo uno)")
                continue
            vistos[f.stem] = f.name
            if f.stem not in CONOCIDOS:
                avisos.add(f.stem)
            archivos[f"{tipo}/{f.name}"] = huella(f)
    # --- Colecciones (sagas): colecciones/colecciones.json + colecciones/<slug>.png|jpg ---
    carpeta = RAIZ / "colecciones"
    if carpeta.is_dir():
        vistos = {}
        for f in sorted(carpeta.iterdir()):
            if f.name.startswith(".") or f.is_dir():
                continue
            if f.name == "colecciones.json":
                try:
                    datos = json.loads(f.read_text(encoding="utf-8"))
                    assert isinstance(datos.get("colecciones"), list)
                except Exception as e:  # noqa: BLE001
                    errores.append(f"colecciones/colecciones.json: no es válido ({e})")
                    continue
                archivos["colecciones/colecciones.json"] = huella(f)
                continue
            if not ID.match(f.stem) or f.suffix not in (".png", ".jpg"):
                errores.append(f"colecciones/{f.name}: debe llamarse <slug>.png o .jpg, en minúsculas y sin espacios")
                continue
            if f.stem in vistos:
                errores.append(f"colecciones/{f.name}: ya está colecciones/{vistos[f.stem]} (deja solo uno)")
                continue
            vistos[f.stem] = f.name
            archivos[f"colecciones/{f.name}"] = huella(f)
    # --- Juegos ---
    total_juegos = 0
    raiz_j = RAIZ / "juegos"
    if raiz_j.is_dir():
        for sis in sorted(raiz_j.iterdir()):
            if not sis.is_dir() or sis.name.startswith("."):
                continue
            if not ID.match(sis.name):
                errores.append(f"juegos/{sis.name}: la carpeta debe ser el identificador de la consola (gba, snes…)")
                continue
            if sis.name not in CONOCIDOS and sis.name != "todas":
                avisos.add(sis.name)
            lista = {}
            for c in JUEGO:
                carpeta = sis / c
                if not carpeta.is_dir():
                    continue
                vistos = {}
                for f in sorted(carpeta.iterdir()):
                    if f.name.startswith(".") or f.is_dir():
                        continue
                    exts = EXT_JUEGO.get(c, (".png", ".jpg"))
                    if f.suffix not in exts:
                        errores.append(f"juegos/{sis.name}/{c}/{f.name}: solo {' o '.join(exts)} (en minúsculas)")
                        continue
                    if "\\" in f.name or ".." in f.name:
                        errores.append(f"juegos/{sis.name}/{c}/{f.name}: nombre no válido")
                        continue
                    if f.stem in vistos:
                        errores.append(f"juegos/{sis.name}/{c}/{f.name}: ya está {vistos[f.stem]} (deja solo uno)")
                        continue
                    vistos[f.stem] = f.name
                    lista.setdefault(c, {})[f.name] = huella(f)
                    total_juegos += 1
            for c in [d.name for d in sis.iterdir() if d.is_dir() and d.name not in JUEGO and not d.name.startswith(".")]:
                errores.append(f"juegos/{sis.name}/{c}: carpeta desconocida (valen: {', '.join(JUEGO)})")
            ruta_lista = sis / "lista.json"
            if lista:
                escribir(ruta_lista, lista, solo_comprobar)
                archivos[f"juegos/{sis.name}/lista.json"] = huella(ruta_lista) if ruta_lista.exists() else ""
            elif ruta_lista.exists() and not solo_comprobar:
                ruta_lista.unlink()
    for a in sorted(avisos):
        print(f"aviso: Plaii aún no tiene la consola «{a}» (se usará cuando la tenga)")
    for e in errores:
        print("ERROR " + e)
    if errores:
        print(f"{len(errores)} error(es): corrígelos y vuelve a subir.")
        return 1
    n_col = sum(1 for k in archivos if k.startswith("colecciones/"))
    resumen = f"{sum(1 for k in archivos if not k.startswith(('juegos/', 'colecciones/')))} de consola, {n_col} de colecciones, {total_juegos} de juegos"
    if solo_comprobar:
        print(f"OK: {resumen}.")
        return 0
    cambiado = escribir(RAIZ / "indice.json", {"version": 1, "archivos": archivos}, False)
    print(("indice.json actualizado: " if cambiado else "indice.json ya estaba al día: ") + resumen + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
