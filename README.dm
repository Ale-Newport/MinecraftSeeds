🌍 Minecraft Seed Finder
This project uses Cubiomes and custom C + Python integration to find Minecraft seeds where specific structures spawn near strongholds under given conditions.
✨ Features
Finds Minecraft seeds where at least one stronghold meets all conditions:
A village within 100 blocks
An ocean monument within 500 blocks
A pillager outpost within 500 blocks
A nether fortress within 500 blocks (adjusted for Nether coordinates)
The stronghold is NOT in an icy biome
Uses optimized structure search via Cubiomes
Generates a visual map with all found structures (optional)
📦 Requirements
1. System
Python 3.9+
GCC / Clang compiler
make
2. Python Packages
pip install matplotlib
⚙️ Installation
# Clone this repository
git clone https://github.com/yourusername/minecraft-seed-finder.git
cd minecraft-seed-finder

# Clone cubiomes (automatically handled by setup script)
python set_up2.py
The set_up2.py script will:
Clone the Cubiomes repository.
Generate the required C helper files:
findstrong
findnearest
findfortress
checkbiome
Compile everything into executable binaries inside cubiomes/.
🚀 Usage
Once installed and compiled, you can run:
python seed_finder.py
By default, the program starts checking seeds from 50000.
You can modify this in the script:
if __name__ == "__main__":
    seed = 50000   # Starting seed
The script will test seeds one by one until it finds one matching all the criteria.
🗺 Example Output
🔎 Probando seed: 50021
🔎 Probando seed: 50022
🔎 Probando seed: 50023
✅ ¡Seed encontrada!: 50024
🛠 Project Structure
minecraft-seed-finder/
├── cubiomes/                # Cloned automatically, contains C libraries
├── set_up2.py               # Setup & build script for cubiomes helpers
├── seed_finder.py           # Main Python script
├── README.md                # Project documentation
└── requirements.txt         # Python dependencies
🧠 How It Works
Strongholds Search → Uses findstrong to locate the 3 nearest strongholds.
Structure Search → Uses findnearest & findfortress to find the closest:
Villages
Monuments
Outposts
Nether Fortresses (adjusted by dividing Overworld coords by 8).
Biome Check → Uses checkbiome to ensure the stronghold is not in an icy biome.
Seed Validation → If all criteria are satisfied for any stronghold, the seed is accepted.
📌 To-Do
 Add multi-threading for faster seed search.
 Add GUI visualization.
 Save found seeds into a CSV file.
 Generate automatic heatmaps for structure density.
📜 License
This project is based on Cubiomes (MIT License) and is distributed under the same terms.