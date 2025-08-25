import subprocess
import re
import math

REPO_DIR = "cubiomes"

STRUCTURE_IDS = {
    "fortress": 17,
    "outpost": 10,
    "ancient_city": 13,
    "monument": 8,
}

DISTANCE_LIMITS = {
    "monument": 500,
    "outpost": 500,
    "fortress": 500,
    "ancient_city": 500,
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
            coords.append((int(match.group(1)), int(match.group(2))))
    return coords

def get_strongholds(seed):
    output = run_executable("findstrong", [str(seed)])
    return parse_coordinates(output)

def find_nearest_structure(seed, structure_id, tx, tz):
    output = run_executable("findnearest", [str(seed), str(structure_id), str(tx), str(tz)])
    coords = parse_coordinates(output)
    return coords[0] if coords else None

def find_nearest_fortress(seed, tx, tz):
    nether_x, nether_z = tx // 8, tz // 8
    output = run_executable("findfortress", [str(seed), str(tx), str(tz)])
    coords = parse_coordinates(output)
    if coords:
        fx, fz = coords[0]
        return fx, fz
    return None

def stronghold_meets_criteria(seed, sx, sz):
    for name in STRUCTURE_IDS:
        sid = STRUCTURE_IDS[name]

        if name == "fortress":
            coords = find_nearest_fortress(seed, sx, sz)
        else:
            coords = find_nearest_structure(seed, sid, sx, sz)

        if not coords:
            return False

        dist = distance((sx, sz), coords)
        if dist > DISTANCE_LIMITS[name]:
            return False

    return True

def check_seed(seed):
    strongholds = get_strongholds(seed)
    for sx, sz in strongholds:
        if stronghold_meets_criteria(seed, sx, sz):
            return True
    return False


if __name__ == "__main__":
    seed = 50000
    while True:
        print(f"🔎 Probando seed: {seed}", end='\r', flush=True)
        if check_seed(seed):
            print(f"\n✅ ¡Seed encontrada!: {seed}")
            break
        seed += 1

