import os

def test_html():
    if not os.path.exists("index.html"):
        print("FAIL: index.html does not exist")
        exit(1)
        
    with open("index.html", "r") as f:
        content = f.read()

    elements = [
        '<svg', 'viewBox="0 0 800 600"',
        'id="forest"', 'id="bay"', 'id="cliff"', 'id="valley"', 'id="faro"',
        'id="sidebar"', 'id="audio-player"', 'id="upload-form"',
        '<script src="data.js"></script>',
        '<script src="app.js"></script>'
    ]
    
    for el in elements:
        if el not in content:
            print(f"FAIL: Missing element/attribute '{el}' in index.html")
            exit(1)
            
    print("PASS: index.html validation succeeded")

if __name__ == "__main__":
    test_html()
