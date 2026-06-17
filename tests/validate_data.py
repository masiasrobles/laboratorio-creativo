import json
import re
import os

def test_data():
    if not os.path.exists("data.js"):
        print("FAIL: data.js does not exist")
        exit(1)
        
    with open("data.js", "r") as f:
        content = f.read()

    # Buscar la declaración: const SOUND_DATA = [...]
    match = re.search(r'const\s+SOUND_DATA\s*=\s*(\[.*?\]);', content, re.DOTALL)
    if not match:
        print("FAIL: SOUND_DATA array not found or not formatted correctly in data.js")
        exit(1)

    json_str = match.group(1)
    # Reemplazar comillas simples o no-comillas en claves si no es JSON directo
    # Asumimos que data.js contiene un JSON compatible
    try:
        data = json.loads(json_str)
    except Exception as e:
        print(f"FAIL: JSON Parse Error on SOUND_DATA: {e}")
        exit(1)

    required_keys = ['id', 'student', 'title', 'description', 'zone', 'x', 'y', 'audioUrl', 'date']
    valid_zones = ['forest', 'bay', 'cliff', 'valley']
    
    if len(data) == 0:
        print("FAIL: SOUND_DATA is empty")
        exit(1)

    for index, item in enumerate(data):
        for key in required_keys:
            if key not in item:
                print(f"FAIL: Missing key '{key}' at index {index}")
                exit(1)
        if item['zone'] not in valid_zones:
            print(f"FAIL: Invalid zone '{item['zone']}' at index {index}")
            exit(1)
        if not isinstance(item['x'], (int, float)) or not isinstance(item['y'], (int, float)):
            print(f"FAIL: Coords (x, y) must be numeric at index {index}")
            exit(1)

    print("PASS: data.js schema is correct")

if __name__ == "__main__":
    test_data()
