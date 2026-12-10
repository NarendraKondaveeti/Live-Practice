import json
from pathlib import Path

def read_json_file(file_name):
    file = next(Path.cwd().rglob(file_name))
    with file.open('r', encoding='utf-8') as file:
        data = json.load(file)
    return data