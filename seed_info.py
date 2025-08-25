import subprocess
import sys
import os
import re
import matplotlib.pyplot as plt

REPO_DIR = "cubiomes"

STRUCTURE_IDS = {
    "village": 5,
    "monument": 8,
    "outpost": 10,
    "fortress": 17
}

def run_executable(exe, args):
    try:
        result = subprocess.run([f"./{exe}"] + args, cwd=REPO_DIR, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print("❌ Error al ejecutar", exe)
        print(e.stderr)
        return ""



def parse_coordinates(output):
    coords = []
    for line in output.splitlines():
        match = re.search(r"x=(-?\d+),?\s*z=(-?\d+)", line)
        if match:
            x = int(match.group(1))
            z = int(match.group(2))
            coords.append((x, z))
    return coords


def find_strongholds(seed):
    output = run_executable("findstrong", [str(seed)])
    coords = parse_coordinates(output)
    return coords

def find_structure(seed, structure_name):
    structure_id = STRUCTURE_IDS.get(structure_name.lower())
    if structure_id is None:
        print(f"❌ Estructura '{structure_name}' no reconocida.")
        return None

    exe = "findfortress" if structure_name.lower() == "fortress" else "findstructure"
    output = run_executable(exe, [str(seed)] if exe == "findfortress" else [str(seed), str(structure_id)])
    coords = parse_coordinates(output)
    return coords[0] if coords else None

def find_all_structures(seed):
    mapa = {"spawn": (0, 0)}
    print(f"\n📡 Estructuras más cercanas para la seed {seed}:\n")

    strongholds = find_strongholds(seed)
    for i, (x, z) in enumerate(strongholds):
        key = f"stronghold_{i+1}"
        mapa[key] = (x, z)
        print(f"🌀 {key}: x={x}, z={z}")

    for name in STRUCTURE_IDS:
        coord = find_structure(seed, name)
        if coord:
            mapa[name] = coord
            print(f"🏰 {name.capitalize()}: x={coord[0]}, z={coord[1]}")
        else:
            print(f"⚠️ No se encontró {name}.")

    return mapa

def make_map(structures):
    plt.figure(figsize=(10, 10))
    
    for name, (x, z) in structures.items():
        # Invertimos z para que -Z quede arriba
        plt.scatter(x, -z, label=name.capitalize())
        plt.text(x + 20, -z + 20, name.capitalize(), fontsize=9)

    plt.axhline(0, color='gray', linestyle='--', linewidth=0.5)
    plt.axvline(0, color='gray', linestyle='--', linewidth=0.5)
    plt.grid(True)
    plt.title("Map of Structures for Seed " + str(seed))
    plt.xlabel("X (Este →)")
    plt.ylabel("Z (Norte ↑)")
    plt.legend()
    plt.axis('equal')
    plt.show()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python find.py <seed>")
        sys.exit(1)

    seed = int(sys.argv[1])
    estructura_mapa = find_all_structures(seed)
    make_map(estructura_mapa)
