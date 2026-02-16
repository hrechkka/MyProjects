# Quick Start Guide

## Step 1: Install Dependencies

Open Terminal and run:

```bash
cd /Users/Chamomile/Desktop/organizations/MedProjects
./install_dependencies.sh
```

Or manually:
```bash
python3 -m pip install --break-system-packages pandas matplotlib numpy
```

## Step 2: Run the Program

```bash
python3 main.py
```

## That's it! 🎉

The program will show you a menu with options:
1. Interactive dosage calculation
2. Run test data
3. Create age norms charts
4. Exit

## Troubleshooting

- **Error: "python: command not found"** → Use `python3` instead of `python`
- **Error: "No module named pandas"** → Run Step 1 to install dependencies
- **In VS Code**: Make sure you're running `main.py`, not other files

