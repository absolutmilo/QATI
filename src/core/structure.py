import os
from pathlib import Path

def create_structure():
    base_path = Path(".")
    
    directories = [
        "src/agent",
        "src/database",
        "src/core",
        "src/api",
        "tests",
        "migrations/versions",
        "notebooks"
    ]
    
    for dir_path in directories:
        path = base_path / dir_path
        path.mkdir(parents=True, exist_ok=True)
        # Create __init__.py in all src subdirectories
        if dir_path.startswith("src"):
            (path / "__init__.py").touch()
            
    # Create main __init__.py
    (base_path / "src" / "__init__.py").touch()
    
    print("Project structure created successfully.")

if __name__ == "__main__":
    create_structure()
