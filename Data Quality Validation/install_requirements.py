
import subprocess
import sys

packages = ["pyodbc", "sqlalchemy"]

for package in packages:
    print(f"Installing {package}...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", package
    ])

print("\nAll packages installed successfully!")
