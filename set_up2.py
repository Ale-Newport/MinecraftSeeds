import subprocess
import os

REPO_URL = "https://github.com/Cubitect/cubiomes.git"
REPO_DIR = "cubiomes"
STRONGHOLD_C = "find_stronghold.c"
STRUCTURE_C = "find_structure.c"
FORTRESS_C = "find_fortress.c"
BIOME_C = "check_biome.c"

STRONGHOLD_CODE = """
#include "finders.h"
#include "generator.h"
#include <stdio.h>
#include <stdint.h>

int main(int argc, char **argv){
    if(argc != 2){
        return 1;
    }

    uint64_t seed = strtoull(argv[1], NULL, 10);
    Generator g;
    setupGenerator(&g, MC_1_21, 0);
    applySeed(&g, DIM_OVERWORLD, seed);

    StrongholdIter iter;
    initFirstStronghold(&iter, MC_1_21, seed);

    for (int i = 0; i < 3; i++) {
        nextStronghold(&iter, &g);
        Pos exact = iter.pos;
        printf("x=%d z=%d\\n", exact.x, exact.z);
    }

    return 0;
}
"""

STRUCTURE_CODE = """
#include "finders.h"
#include "generator.h"
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>

int main(int argc, char **argv){
    if(argc != 5){
        fprintf(stderr, "Uso: %s <seed> <structure_type_id> <targetX> <targetZ>\\n", argv[0]);
        return 1;
    }

    uint64_t seed = strtoull(argv[1], NULL, 10);
    int structure = atoi(argv[2]);
    int targetX = atoi(argv[3]);
    int targetZ = atoi(argv[4]);
    int mc_version = MC_1_21;

    int dim = DIM_OVERWORLD;
    if (structure == Fortress || structure == Bastion)
        dim = DIM_NETHER;
    else if (structure == End_City || structure == End_Gateway || structure == End_Island)
        dim = DIM_END;

    Generator g;
    setupGenerator(&g, mc_version, 0);
    applySeed(&g, dim, seed);

    StructureConfig config;
    if (!getStructureConfig(structure, mc_version, &config)) {
        return 1;
    }

    const int regionRadius = 50;
    double closestDist = 1e12;
    int closestX = 0, closestZ = 0;

    for (int rx = -regionRadius; rx <= regionRadius; rx++) {
        for (int rz = -regionRadius; rz <= regionRadius; rz++) {
            Pos pos;
            if (getStructurePos(structure, mc_version, seed, rx, rz, &pos)) {
                if (isViableStructurePos(structure, &g, pos.x, pos.z, 0)) {
                    double dx = pos.x - targetX;
                    double dz = pos.z - targetZ;
                    double dist = sqrt(dx * dx + dz * dz);
                    if (dist < closestDist) {
                        closestDist = dist;
                        closestX = pos.x;
                        closestZ = pos.z;
                    }
                }
            }
        }
    }

    if (closestDist < 1e12) {
        printf("x=%d z=%d\\n", closestX, closestZ);
    }

    return 0;
}
"""

FORTRESS_CODE = """
#include "finders.h"
#include "generator.h"
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "Uso: %s <seed> <targetX> <targetZ>\\n", argv[0]);
        return 1;
    }

    uint64_t seed = strtoull(argv[1], NULL, 10);
    int targetX = atoi(argv[2]);
    int targetZ = atoi(argv[3]);

    // Convertir coordenadas Overworld -> Nether
    double netherTargetX = targetX / 8.0;
    double netherTargetZ = targetZ / 8.0;

    Generator g;
    setupGenerator(&g, MC_1_21, 0);
    applySeed(&g, DIM_NETHER, seed);

    double closestDist = 1e12;
    int closestX = 0, closestZ = 0;

    for (int rx = -150; rx <= 150; rx++) {
        for (int rz = -150; rz <= 150; rz++) {
            Pos pos;
            if (getStructurePos(Fortress, MC_1_21, seed, rx, rz, &pos)) {
                if (isViableStructurePos(Fortress, &g, pos.x, pos.z, 0)) {
                    double dx = pos.x - netherTargetX;
                    double dz = pos.z - netherTargetZ;
                    double dist = sqrt(dx * dx + dz * dz);
                    if (dist < closestDist) {
                        closestDist = dist;
                        closestX = pos.x;
                        closestZ = pos.z;
                    }
                }
            }
        }
    }

    if (closestDist < 1e12) {
        // Devolver en coordenadas Overworld
        printf("x=%d z=%d\\n", closestX * 8, closestZ * 8);
    }

    return 0;
}
"""

BIOME_CODE = """
#include "generator.h"
#include <stdio.h>
#include <stdint.h>

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "Uso: %s <seed> <x> <z>\\n", argv[0]);
        return 1;
    }

    uint64_t seed = strtoull(argv[1], NULL, 10);
    int x = atoi(argv[2]);
    int z = atoi(argv[3]);

    Generator g;
    setupGenerator(&g, MC_1_21, 0);
    applySeed(&g, DIM_OVERWORLD, seed);

    int biome = getBiomeAt(&g, 4, x, 64, z); // Altura fija a 64

    printf("%d\\n", biome);
    return 0;
}
"""

def run(cmd, cwd=None):
    print("Ejecutando:", " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)

def setup():
    if not os.path.exists(REPO_DIR):
        run(["git", "clone", REPO_URL])

    with open(os.path.join(REPO_DIR, STRONGHOLD_C), "w") as f:
        f.write(STRONGHOLD_CODE.strip())

    with open(os.path.join(REPO_DIR, STRUCTURE_C), "w") as f:
        f.write(STRUCTURE_CODE.strip())

    with open(os.path.join(REPO_DIR, FORTRESS_C), "w") as f:
        f.write(FORTRESS_CODE.strip())
    
    with open(os.path.join(REPO_DIR, BIOME_C), "w") as f:
        f.write(BIOME_CODE.strip())

    run(["make"], cwd=REPO_DIR)

    run(["gcc", "-O3", "-I.", "-o", "findstrong", STRONGHOLD_C, "libcubiomes.a", "-lm"], cwd=REPO_DIR)
    run(["gcc", "-O3", "-I.", "-o", "findnearest", STRUCTURE_C, "libcubiomes.a", "-lm"], cwd=REPO_DIR)
    run(["gcc", "-O3", "-I.", "-o", "findfortress", FORTRESS_C, "libcubiomes.a", "-lm"], cwd=REPO_DIR)
    run(["gcc", "-O3", "-I.", "-o", "checkbiome", BIOME_C, "libcubiomes.a", "-lm"], cwd=REPO_DIR)

if __name__ == "__main__":
    setup()
