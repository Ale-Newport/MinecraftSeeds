import subprocess
import sys
import os
import re
import math
import matplotlib.pyplot as plt


REPO_DIR = "cubiomes"

STRUCTURE_IDS = {
    "village": 5,
    "monument": 8,
    "outpost": 10,
    "fortress": 17,
    "ancient_city": 13,
}
BIOME_NAMES = {
    0: "ocean",
    1: "plains",
    2: "desert",
    3: "windswept_hills",
    4: "forest",
    5: "taiga",
    6: "swamp",
    7: "river",
    10: "frozen_ocean",
    11: "frozen_river",
    12: "snowy_plains",
    13: "snowy_mountains",
    26: "snowy_taiga",
    30: "mountains",
    32: "jungle",
    33: "sparse_jungle",
    34: "badlands",
    35: "wooded_badlands",
    36: "savanna",
    37: "savanna_plateau",
    38: "windswept_savanna",
    39: "windswept_gravelly_hills",
    40: "windswept_forest",
    43: "mushroom_fields",
    44: "dripstone_caves",
    45: "lush_caves",
    48: "deep_dark",
    # ... puedes seguir añadiendo más según cubiomes
}


def run_executable(exe, args):
    try:
        result = subprocess.run(
            [f"./{exe}"] + args,
            cwd=REPO_DIR,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al ejecutar {exe} con args {args}")
        print(e.stderr)
        return ""

def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def parse_coordinates(output):
    coords = []
    for line in output.strip().splitlines():
        match = re.search(r"x=(-?\d+),?\s*z=(-?\d+)", line)
        if match:
            x = int(match.group(1))
            z = int(match.group(2))
            coords.append((x, z))
    return coords

def get_biome(seed, x, z):
    output = run_executable("checkbiome", [str(seed), str(x), str(z)])
    try:
        biome_id = int(output.strip())
        biome_name = BIOME_NAMES.get(biome_id, f"unknown_{biome_id}")
        return biome_id, biome_name
    except:
        return None, None


def get_strongholds(seed):
    output = run_executable("findstrong", [str(seed)])
    return parse_coordinates(output)

def find_nearest_structure(seed, structure_id, tx, tz):
    args = [str(seed), str(structure_id), str(tx), str(tz)]
    output = run_executable("findnearest", args)
    coords = parse_coordinates(output)
    return coords[0] if coords else None

def find_nearest_fortress(seed, tx, tz):
    nether_x = tx // 8
    nether_z = tz // 8
    args = [str(seed), str(tx), str(tz)]
    output = run_executable("findfortress", args)
    coords = parse_coordinates(output)
    if coords:
        fx, fz = coords[0]
        return fx, fz
    return None

def find_all_structures_near_strongholds(seed):
    mapa = {"spawn": (0, 0)}
    strongholds = get_strongholds(seed)

    if not strongholds:
        print("❌ No se encontraron strongholds.")
        return mapa

    print(f"\n📡 Estructuras más cercanas para la seed {seed}:\n")

    for i, (sx, sz) in enumerate(strongholds):
        sh_name = f"stronghold_{i+1}"
        mapa[sh_name] = (sx, sz)
        print(f"🌀 {sh_name}: x={sx}, z={sz} (biome = {get_biome(seed, sx, sz)})")

        for name, sid in STRUCTURE_IDS.items():
            if name == "fortress":
                coords = find_nearest_fortress(seed, sx, sz)
                if coords:
                    fx, fz = coords[0], coords[1]
                    nx, nz = coords[0]//8, coords[1]//8
                    key = f"{name}_{i+1}"
                    mapa[key] = (fx, fz)
                    print(f"   ✅ {name.capitalize():<9}: x={fx}, z={fz} (Nether: x={nx}, z={nz}) (d={distance((sx, sz), (fx, fz)):.2f})")
                else:
                    print(f"   ⚠️  {name.capitalize():<9} no encontrado.")
            else:
                coords = find_nearest_structure(seed, sid, sx, sz)
                if coords:
                    key = f"{name}_{i+1}"
                    mapa[key] = coords
                    print(f"   ✅ {name.capitalize():<9}: x={coords[0]}, z={coords[1]} (d={distance((sx, sz), coords):.2f})")
                else:
                    print(f"   ⚠️  {name.capitalize():<9} no encontrado.")

    return mapa

def make_map(structures, seed):
    import matplotlib.cm as cm
    import matplotlib.colors as mcolors

    plt.figure(figsize=(12, 12))

    # Asignar colores únicos por tipo de estructura
    base_types = sorted(set(name.split("_")[0] if "_" in name else name for name in structures))
    color_map = dict(zip(base_types, plt.cm.tab10.colors))  # Usa colores del cmap 'tab10'

    for name, (x, z) in structures.items():
        base = name.split("_")[0] if "_" in name else name
        color = color_map.get(base, "black")  # color por tipo
        label = name

        plt.scatter(x, -z, label=label, s=100, alpha=0.8, color=color)
        plt.text(x + 20, -z + 20, label, fontsize=10, color=color)

    plt.axhline(0, color='gray', linestyle='--', linewidth=0.5)
    plt.axvline(0, color='gray', linestyle='--', linewidth=0.5)
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.title(f"Mapa de estructuras para la seed {seed}", fontsize=16)
    plt.xlabel("Coordenada X (Este →)", fontsize=12)
    plt.ylabel("Coordenada Z (Norte ↑)", fontsize=12)
    plt.axis('equal')

    # Crear leyenda con solo una entrada por tipo
    handles = []
    seen = set()
    for name in structures:
        base = name.split("_")[0] if "_" in name else name
        if base not in seen:
            seen.add(base)
            handles.append(plt.Line2D([0], [0], marker='o', color='w', label=base,
                                      markerfacecolor=color_map[base], markersize=10))
    plt.legend(handles=handles, loc='best', fontsize=9, title="Estructuras")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python find.py <seed>")
        sys.exit(1)

    seed = int(sys.argv[1])
    estructura_mapa = find_all_structures_near_strongholds(seed)
    make_map(estructura_mapa, seed)
