# 🌍 Minecraft Seed Finder

This project uses [**Cubiomes**](https://github.com/Cubitect/cubiomes) and custom **C + Python integration** to find Minecraft seeds where specific structures spawn **near strongholds** under given conditions.

---

## ✨ Features

- Finds Minecraft seeds where **at least one stronghold** meets **all conditions**:
  - 🏘 **Village** within **100 blocks**
  - 🌊 **Ocean Monument** within **500 blocks**
  - 🏹 **Pillager Outpost** within **500 blocks**
  - 🔥 **Nether Fortress** within **500 blocks** *(adjusted for Nether coordinates)*
  - 🚫 Stronghold **not located in an icy biome**
- Uses **Cubiomes**'s efficient world generation API
- Integrates optimized **C executables** with Python
- Optionally visualizes structures on a map

---

## 📦 Requirements

### **1. System**
- Python **3.9+**
- GCC or Clang compiler
- `make`

### **2. Python Packages**
```bash
pip install matplotlib
```

## ⚙️ Installation
1. Clone this repository
```bash
git clone https://github.com/yourusername/minecraft-seed-finder.git
cd minecraft-seed-finder
```

2. Clone cubiomes (automatically handled by setup script)
```bash
python set_up2.py
```

3. The set_up2.py script will:
Clone the Cubiomes repository.

4. Generate the required C helper files:
findstrong
findnearest
findfortress
checkbiome

5. Compile everything into executable binaries inside cubiomes/.

## 🚀 Usage
Once installed and compiled, you can run:
```bash
python seed_finder.py
```
By default, the program starts checking seeds from 50000.
You can modify this in the script:
```bash
if __name__ == "__main__":
    seed = 50000   # Starting seed
```
The script will test seeds one by one until it finds one matching all the criteria.

### 🗺 Example Output:
```bash
🔎 Probando seed: 50021
🔎 Probando seed: 50022
🔎 Probando seed: 50023
✅ ¡Seed encontrada!: 50024
```

## 🛠 Project Structure
minecraft-seed-finder/
├── cubiomes/                # Cloned automatically, contains C libraries
├── set_up2.py               # Setup & build script for cubiomes helpers
├── seed_finder.py           # Main Python script
├── README.md                # Project documentation
└── requirements.txt         # Python dependencies

## 🧠 How It Works
Strongholds Search → Uses findstrong to locate the 3 nearest strongholds.
Structure Search → Uses findnearest & findfortress to find the closest:
Villages
Monuments
Outposts
Nether Fortresses (adjusted by dividing Overworld coords by 8).
Biome Check → Uses checkbiome to ensure the stronghold is not in an icy biome.
Seed Validation → If all criteria are satisfied for any stronghold, the seed is accepted.

## 📌 To-Do
 Add multi-threading for faster seed search.
 Add GUI visualization.
 Save found seeds into a CSV file.
 Generate automatic heatmaps for structure density.

## 📜 License
This project is based on Cubiomes (MIT License) and is distributed under the same terms.