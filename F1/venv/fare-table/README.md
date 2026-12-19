# fare-table

Prints a small table of Kochi travel fares. It needs one package, `tabulate`, so it is a good first project to practise virtual environments.

## Set up and run (WSL / Mac)

```bash
cd fare-table
python3 -m venv .venv            # 1. make the virtual environment (once)
source .venv/bin/activate        # 2. switch it on (every new terminal)
pip install -r requirements.txt  # 3. install the packages this project needs
python3 fares.py                 # 4. run
deactivate                       # 5. switch it off when you are done
```

If you see `ModuleNotFoundError: No module named 'tabulate'`, the venv is not active or step 3 was skipped.
