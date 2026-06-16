# Cartografía Sonora Interactiva - Laboratorio Creativo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir una plataforma web de repositorio digital y cartografía sonora interactiva para estudiantes en el directorio laboratorio-creativo.

**Architecture:** Aplicación de una sola página (SPA) responsiva con un mapa vectorial interactivo SVG incrustado. La interfaz se divide en un área de mapa y una barra lateral con glassmorphism que controla la reproducción, los filtros de búsqueda y la grabación de audio local.

**Tech Stack:** HTML5, CSS3 (Vanilla), JavaScript (Vanilla), MediaRecorder API, LocalStorage.

## Global Constraints

- SPA de HTML, CSS y Javascript clásico (Vainilla)
- Guardado persistente mixto (JSON estático y LocalStorage)
- Estética premium con modo oscuro, glassmorphism y HSL
- Grabación de sonido nativa integrada con MediaRecorder

---

### Task 1: Scaffolding and Static Data

**Files:**
- Create: `data.js`
- Create: `tests/validate_data.py`
- Create: `tests/generate_test_audios.py`

**Interfaces:**
- Produces: `SOUND_DATA` en el contexto global (array de objetos SoundRecord con datos de prueba).

- [ ] **Step 1: Write the failing schema test**

Create `tests/validate_data.py` with the following content:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 tests/validate_data.py`
Expected: FAIL with "data.js does not exist" or similar exit code.

- [ ] **Step 3: Write data.js and create test wav generator**

Create `data.js` with structured initial records:
```javascript
const SOUND_DATA = [
  {
    "id": "sound-static-1",
    "student": "Sofía Martínez",
    "title": "El viento en el mirador",
    "description": "Paisaje sonoro de viento grabado cerca del acantilado por la tarde.",
    "zone": "forest",
    "x": 250,
    "y": 180,
    "audioUrl": "audio/forest_sample.wav",
    "date": "2026-06-16"
  },
  {
    "id": "sound-static-2",
    "student": "Mateo Silva",
    "title": "Eco de percusiones",
    "description": "Secuencia de ritmos generados golpeando trozos de madera seca.",
    "zone": "bay",
    "x": 420,
    "y": 480,
    "audioUrl": "audio/bay_sample.wav",
    "date": "2026-06-16"
  },
  {
    "id": "sound-static-3",
    "student": "Elena Rodríguez",
    "title": "Chasquido de rocas",
    "description": "Sonidos foley creados deslizando y golpeando piedras del acantilado.",
    "zone": "cliff",
    "x": 680,
    "y": 320,
    "audioUrl": "audio/cliff_sample.wav",
    "date": "2026-06-16"
  },
  {
    "id": "sound-static-4",
    "student": "Julián Castro",
    "title": "Canto de aves locales",
    "description": "Grabación de campo de gorriones al amanecer en el valle.",
    "zone": "valley",
    "x": 160,
    "y": 410,
    "audioUrl": "audio/valley_sample.wav",
    "date": "2026-06-16"
  }
];
```

Create `tests/generate_test_audios.py` to generate functional mock audio files:
```python
import wave
import struct
import os
import math

def create_mock_wav(filename, freq):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    sample_rate = 8000
    duration = 1.5
    num_samples = int(duration * sample_rate)
    
    with wave.open(filename, "w") as w:
        w.setparams((1, 2, sample_rate, num_samples, "NONE", "not compressed"))
        for i in range(num_samples):
            val = int(16383.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
            w.writeframes(struct.pack('h', val))
    print(f"Generated {filename}")

if __name__ == "__main__":
    create_mock_wav("audio/forest_sample.wav", 440)
    create_mock_wav("audio/bay_sample.wav", 554)
    create_mock_wav("audio/cliff_sample.wav", 659)
    create_mock_wav("audio/valley_sample.wav", 880)
```
Run the generator: `python3 tests/generate_test_audios.py`

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 tests/validate_data.py`
Expected: PASS: data.js schema is correct

- [ ] **Step 5: Commit**

```bash
git add data.js tests/validate_data.py tests/generate_test_audios.py audio/
git commit -m "feat: add sound data schema and test audio generators"
```

---

### Task 2: Main HTML Structure and SVG Map

**Files:**
- Create: `index.html`
- Create: `tests/validate_html.py`

**Interfaces:**
- Consumes: `data.js` via `<script src="data.js"></script>`

- [ ] **Step 1: Write the failing HTML test**

Create `tests/validate_html.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 tests/validate_html.py`
Expected: FAIL with "index.html does not exist"

- [ ] **Step 3: Write HTML template**

Create `index.html` with SVG map paths, sidebar layout, dynamic pins container (`#pins-container`), filters, custom audio player structure, and dynamic recording form:
```html
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Laboratorio Creativo - Cartografía Sonora Interactiva</title>
  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <!-- Stylesheet -->
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="app-container">
    
    <!-- Main Map View Area -->
    <main class="map-view">
      <header class="app-header">
        <h1>Laboratorio Creativo</h1>
        <p>Cartografía Sonora del Registro Estudiantil</p>
      </header>

      <!-- Interactive Map SVG Wrapper -->
      <div class="map-wrapper" id="map-wrapper">
        <svg id="interactive-map" viewBox="0 0 800 600" preserveAspectRatio="xMidYMid meet">
          <!-- Background grids and styling -->
          <rect width="800" height="600" class="ocean-bg"></rect>
          <g class="grid-lines">
            <line x1="0" y1="200" x2="800" y2="200" stroke="rgba(255,255,255,0.03)" />
            <line x1="0" y1="400" x2="800" y2="400" stroke="rgba(255,255,255,0.03)" />
            <line x1="200" y1="0" x2="200" y2="600" stroke="rgba(255,255,255,0.03)" />
            <line x1="400" y1="0" x2="400" y2="600" stroke="rgba(255,255,255,0.03)" />
            <line x1="600" y1="0" x2="600" y2="600" stroke="rgba(255,255,255,0.03)" />
          </g>

          <!-- Island Zones Paths -->
          <g class="island-zones">
            <!-- Forest Zone (North/NorthWest) -->
            <path id="forest" class="map-zone zone-forest" d="M120,80 L420,80 L380,240 L160,260 Z" />
            <text x="250" y="140" class="zone-label">Bosque de los Susurros</text>

            <!-- Cliff Zone (East) -->
            <path id="cliff" class="map-zone zone-cliff" d="M420,80 L720,120 L680,420 L480,300 L380,240 Z" />
            <text x="560" y="220" class="zone-label">Acantilado de Foley</text>

            <!-- Bay Zone (South/SouthEast) -->
            <path id="bay" class="map-zone zone-bay" d="M480,300 L680,420 L580,540 L280,520 Z" />
            <text x="460" y="470" class="zone-label">Bahía del Ritmo</text>

            <!-- Valley Zone (West/SouthWest) -->
            <path id="valley" class="map-zone zone-valley" d="M160,260 L380,240 L480,300 L280,520 L100,440 Z" />
            <text x="220" y="380" class="zone-label">Valle de la Memoria</text>

            <!-- Center Lighthouse (Faro) -->
            <circle id="faro" cx="400" cy="270" r="45" class="map-zone zone-faro" />
            <text x="400" y="275" class="zone-label faro-label">Faro</text>
          </g>

          <!-- Dynamic Pins Container -->
          <g id="pins-container"></g>
        </svg>

        <!-- Dynamic visual helper for Click to Place Pin -->
        <div id="placement-instruction" class="placement-instruction hidden">
          <p>Haz clic en el mapa para posicionar tu marcador de sonido 📍</p>
        </div>
      </div>
    </main>

    <!-- Glassmorphic Sidebar -->
    <aside class="sidebar" id="sidebar">
      
      <!-- Repository Search and Filter -->
      <section class="search-section">
        <h2>Repositorio Sonoro</h2>
        <input type="text" id="search-input" placeholder="Buscar por estudiante o sonido...">
        <div class="filter-chips">
          <button class="chip active" data-filter="all">Todos</button>
          <button class="chip" data-filter="forest">Bosque</button>
          <button class="chip" data-filter="bay">Bahía</button>
          <button class="chip" data-filter="cliff">Acantilados</button>
          <button class="chip" data-filter="valley">Valle</button>
        </div>
      </section>

      <!-- Active Audio Player -->
      <section class="player-section" id="audio-player">
        <div class="player-card">
          <div class="player-header">
            <span class="active-badge" id="player-zone-badge">Detenido</span>
            <h3 id="player-title">Selecciona un sonido en el mapa</h3>
            <p id="player-student">O elígelo desde el repositorio</p>
          </div>
          
          <div class="waveform-visualizer">
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
            <div class="wave-bar"></div>
          </div>

          <audio id="main-audio"></audio>
          
          <div class="player-controls">
            <button id="btn-play-pause" class="btn-round" disabled>▶</button>
            <div class="progress-container">
              <span id="time-current">0:00</span>
              <input type="range" id="progress-bar" min="0" max="100" value="0">
              <span id="time-total">0:00</span>
            </div>
          </div>
          <p class="sound-desc" id="player-desc"></p>
        </div>
      </section>

      <!-- Student Sounds List -->
      <section class="list-section">
        <div class="sounds-list-header">
          <h3>Grabaciones Registradas</h3>
          <button id="btn-show-form" class="btn-primary">+ Registrar Sonido</button>
        </div>
        <div class="sounds-list" id="sounds-list">
          <!-- Populated dynamically -->
        </div>
      </section>

      <!-- Add Sound Form Overlay (Hidden by default) -->
      <section class="form-section hidden" id="upload-form">
        <div class="form-header">
          <h3>Registrar Nuevo Sonido</h3>
          <button id="btn-close-form" class="btn-close">×</button>
        </div>
        <form id="sound-registration-form" onsubmit="return false;">
          <div class="form-group">
            <label for="form-student">Tu Nombre</label>
            <input type="text" id="form-student" required placeholder="Ej. Pedro Picapiedra">
          </div>
          <div class="form-group">
            <label for="form-title">Título del Sonido</label>
            <input type="text" id="form-title" required placeholder="Ej. Grito Sagrado">
          </div>
          <div class="form-group">
            <label for="form-zone">Zona de la Isla</label>
            <select id="form-zone" required>
              <option value="forest">Bosque de los Susurros</option>
              <option value="bay">Bahía del Ritmo</option>
              <option value="cliff">Acantilado de Foley</option>
              <option value="valley">Valle de la Memoria</option>
            </select>
          </div>
          <div class="form-group">
            <label for="form-desc">Descripción / Contexto</label>
            <textarea id="form-desc" rows="3" required placeholder="Describe lo que grabaste y qué te evoca..."></textarea>
          </div>
          
          <!-- Audio source inputs -->
          <div class="audio-input-methods">
            <label>Origen del Audio</label>
            <div class="tabs">
              <button type="button" id="tab-record" class="tab-btn active">Grabar Micro</button>
              <button type="button" id="tab-file" class="tab-btn">Subir Archivo</button>
            </div>

            <!-- Tab content: Record -->
            <div id="content-record" class="tab-content">
              <div class="recorder-controls">
                <button type="button" id="btn-record-start" class="btn-action">🔴 Grabar</button>
                <button type="button" id="btn-record-stop" class="btn-action hidden">⏹ Detener</button>
                <div id="record-status" class="record-status">Listo para grabar</div>
              </div>
              <div id="audio-preview-container" class="hidden">
                <audio id="audio-preview" controls></audio>
              </div>
            </div>

            <!-- Tab content: File -->
            <div id="content-file" class="tab-content hidden">
              <div class="file-drop-zone" id="file-drop-zone">
                <p>Arrastra tu archivo .mp3/.wav aquí o haz clic para buscar</p>
                <input type="file" id="form-audio-file" accept="audio/*" class="hidden-input">
              </div>
              <div id="file-selected-name" class="file-name-display"></div>
            </div>
          </div>

          <!-- Position display -->
          <div class="position-group">
            <span id="coords-display">📍 Ubicación en el mapa: Pendiente (haz clic en el mapa)</span>
          </div>

          <button type="submit" id="btn-submit-sound" class="btn-submit" disabled>Guardar Registro Sonoro</button>
        </form>
      </section>

    </aside>

  </div>

  <!-- JS imports -->
  <script src="data.js"></script>
  <script src="app.js"></script>
</body>
</html>
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 tests/validate_html.py`
Expected: PASS: index.html validation succeeded

- [ ] **Step 5: Commit**

```bash
git add index.html tests/validate_html.py
git commit -m "feat: implement main HTML shell and interactive SVG map setup"
```

---

### Task 3: CSS Styles and Responsive Layout

**Files:**
- Create: `style.css`
- Create: `tests/validate_css.py`

**Interfaces:**
- Consumes: HTML layout styles, applies fonts, background grids, glassmorphism, responsive widths, map interactions, active pins.

- [ ] **Step 1: Write the failing CSS verification test**

Create `tests/validate_css.py`:
```python
import os

def test_css():
    if not os.path.exists("style.css"):
        print("FAIL: style.css does not exist")
        exit(1)
        
    with open("style.css", "r") as f:
        content = f.read()

    patterns = [
        "backdrop-filter",
        "rgba",
        "hsl",
        "@keyframes ripple",
        "display: grid",
        "display: flex",
        "@media"
    ]
    
    for pat in patterns:
        if pat not in content:
            print(f"FAIL: Missing pattern '{pat}' in style.css")
            exit(1)

    print("PASS: style.css features verified")

if __name__ == "__main__":
    test_css()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 tests/validate_css.py`
Expected: FAIL with "style.css does not exist"

- [ ] **Step 3: Write CSS rules**

Create `style.css` with dark palette, custom fonts, glassmorphism styling, and pulsing wave animations:
```css
/* --- CSS VARIABLES & BASE RESET --- */
:root {
  --font-title: 'Outfit', sans-serif;
  --font-body: 'Plus Jakarta Sans', sans-serif;
  
  --bg-color: #0b0f19;
  --ocean-color: #0d1425;
  --text-primary: #f8fafc;
  --text-secondary: #94a3b8;
  
  --color-forest: hsl(150, 80%, 50%);
  --color-bay: hsl(210, 90%, 55%);
  --color-cliff: hsl(25, 95%, 50%);
  --color-valley: hsl(45, 90%, 50%);
  --color-faro: hsl(0, 0%, 100%);
  
  --sidebar-width: 380px;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  background-color: var(--bg-color);
  color: var(--text-primary);
  font-family: var(--font-body);
  overflow: hidden;
  height: 100vh;
}

/* --- APP LAYOUT --- */
.app-container {
  display: flex;
  width: 100vw;
  height: 100vh;
}

.map-view {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  background-color: var(--ocean-color);
}

.app-header {
  position: absolute;
  top: 20px;
  left: 20px;
  z-index: 10;
  pointer-events: none;
}

.app-header h1 {
  font-family: var(--font-title);
  font-weight: 800;
  font-size: 2.2rem;
  letter-spacing: -0.05em;
  background: linear-gradient(135deg, #fff 30%, var(--text-secondary));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 4px;
}

.app-header p {
  font-size: 0.95rem;
  color: var(--text-secondary);
}

/* --- SVG MAP STYLING --- */
.map-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  padding: 40px;
}

#interactive-map {
  width: 100%;
  max-width: 1000px;
  max-height: 85vh;
  border-radius: 16px;
  box-shadow: 0 20px 50px rgba(0,0,0,0.5);
  background-color: #0b0f1a;
  border: 1px solid rgba(255,255,255,0.05);
}

.ocean-bg {
  fill: #0c1222;
}

.map-zone {
  fill-opacity: 0.15;
  stroke-width: 1.5;
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
  cursor: pointer;
}

.zone-forest { fill: var(--color-forest); stroke: var(--color-forest); }
.zone-cliff { fill: var(--color-cliff); stroke: var(--color-cliff); }
.zone-bay { fill: var(--color-bay); stroke: var(--color-bay); }
.zone-valley { fill: var(--color-valley); stroke: var(--color-valley); }
.zone-faro { fill: var(--color-faro); stroke: var(--color-faro); fill-opacity: 0.25; }

.map-zone:hover {
  fill-opacity: 0.35;
  filter: drop-shadow(0 0 12px currentColor);
}

.map-zone.active-zone {
  fill-opacity: 0.45;
  stroke-width: 2.5;
}

.zone-label {
  font-family: var(--font-title);
  font-weight: 600;
  font-size: 14px;
  fill: rgba(255,255,255,0.7);
  text-anchor: middle;
  pointer-events: none;
  letter-spacing: 0.05em;
  transition: fill 0.3s ease;
}

.map-zone:hover + .zone-label,
.zone-label:hover {
  fill: #ffffff;
}

.faro-label {
  font-size: 11px;
}

/* --- MAP PINS & ANIMATIONS --- */
.map-pin {
  cursor: pointer;
  transition: transform 0.2s ease;
}

.map-pin:hover {
  transform: scale(1.3);
}

.pin-core {
  stroke: #ffffff;
  stroke-width: 1.5;
}

.pin-forest { fill: var(--color-forest); }
.pin-bay { fill: var(--color-bay); }
.pin-cliff { fill: var(--color-cliff); }
.pin-valley { fill: var(--color-valley); }

.pin-ripple {
  fill: none;
  opacity: 0;
  transform-origin: center;
}

.map-pin.active-pin .pin-ripple {
  animation: ripple 2s infinite cubic-bezier(0.215, 0.61, 0.355, 1);
}

@keyframes ripple {
  0% {
    r: 6px;
    opacity: 0.8;
    stroke-width: 1px;
  }
  100% {
    r: 35px;
    opacity: 0;
    stroke-width: 0.5px;
  }
}

.map-pin.active-pin .pin-core {
  animation: pulse 1s infinite alternate ease-in-out;
}

@keyframes pulse {
  0% { r: 6px; }
  100% { r: 9px; }
}

/* --- SIDEBAR --- */
.sidebar {
  width: var(--sidebar-width);
  height: 100%;
  background: rgba(15, 23, 42, 0.65);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-left: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  flex-direction: column;
  padding: 24px;
  box-shadow: -10px 0 30px rgba(0,0,0,0.3);
  z-index: 20;
  overflow-y: auto;
  gap: 28px;
}

h2, h3 {
  font-family: var(--font-title);
  font-weight: 600;
  letter-spacing: -0.02em;
}

.search-section h2 {
  font-size: 1.4rem;
  margin-bottom: 12px;
}

#search-input {
  width: 100%;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 8px;
  padding: 10px 14px;
  color: #fff;
  font-family: var(--font-body);
  font-size: 0.9rem;
  outline: none;
  transition: all 0.3s;
}

#search-input:focus {
  border-color: rgba(255,255,255,0.25);
  background: rgba(255,255,255,0.08);
}

.filter-chips {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  overflow-x: auto;
  padding-bottom: 4px;
}

.chip {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 20px;
  padding: 6px 12px;
  color: var(--text-secondary);
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
}

.chip:hover {
  background: rgba(255,255,255,0.08);
  color: #fff;
}

.chip.active {
  background: var(--text-primary);
  color: var(--bg-color);
  font-weight: 600;
}

/* --- PLAYER CARD --- */
.player-card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.05);
  border-radius: 16px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.player-header {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.active-badge {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 2px 8px;
  border-radius: 4px;
  align-self: flex-start;
  background: rgba(255,255,255,0.08);
  color: var(--text-secondary);
}

.active-badge.forest { background: rgba(16, 185, 129, 0.15); color: var(--color-forest); }
.active-badge.bay { background: rgba(59, 130, 246, 0.15); color: var(--color-bay); }
.active-badge.cliff { background: rgba(249, 115, 22, 0.15); color: var(--color-cliff); }
.active-badge.valley { background: rgba(234, 179, 8, 0.15); color: var(--color-valley); }

#player-title {
  font-size: 1.1rem;
  line-height: 1.2;
}

#player-student {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.waveform-visualizer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  height: 32px;
}

.wave-bar {
  flex: 1;
  background: rgba(255,255,255,0.08);
  height: 20%;
  border-radius: 2px;
  transition: height 0.15s ease;
}

.player-card.playing .wave-bar {
  animation: bounce 1s ease-in-out infinite alternate;
}

.player-card.playing .wave-bar:nth-child(2n) { animation-delay: 0.1s; }
.player-card.playing .wave-bar:nth-child(3n) { animation-delay: 0.25s; }
.player-card.playing .wave-bar:nth-child(4n) { animation-delay: 0.4s; }

@keyframes bounce {
  0% { height: 15%; }
  100% { height: 100%; }
}

.player-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-round {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: #fff;
  border: none;
  color: var(--bg-color);
  font-size: 1.1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.2s;
}

.btn-round:hover:not(:disabled) {
  transform: scale(1.08);
}

.btn-round:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.progress-container {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.75rem;
  color: var(--text-secondary);
}

#progress-bar {
  flex: 1;
  accent-color: #fff;
  cursor: pointer;
  height: 4px;
  background: rgba(255,255,255,0.1);
  border: none;
  border-radius: 2px;
}

.sound-desc {
  font-size: 0.8rem;
  color: var(--text-secondary);
  line-height: 1.4;
  border-top: 1px solid rgba(255,255,255,0.04);
  padding-top: 10px;
}

/* --- SOUNDS LIST --- */
.sounds-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.btn-primary {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.08);
  color: #fff;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary:hover {
  background: #fff;
  color: var(--bg-color);
}

.sounds-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sound-item {
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.04);
  border-radius: 8px;
  padding: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
}

.sound-item:hover {
  background: rgba(255,255,255,0.05);
  border-color: rgba(255,255,255,0.1);
}

.sound-item.active-item {
  background: rgba(255,255,255,0.06);
  border-color: rgba(255,255,255,0.2);
}

.item-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.item-title {
  font-size: 0.85rem;
  font-weight: 600;
}

.item-student {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.item-badge {
  font-size: 0.65rem;
  font-weight: 600;
  padding: 2px 6px;
  border-radius: 4px;
}

.item-badge.forest { background: rgba(16, 185, 129, 0.1); color: var(--color-forest); }
.item-badge.bay { background: rgba(59, 130, 246, 0.1); color: var(--color-bay); }
.item-badge.cliff { background: rgba(249, 115, 22, 0.1); color: var(--color-cliff); }
.item-badge.valley { background: rgba(234, 179, 8, 0.1); color: var(--color-valley); }

/* --- DYNAMIC FORM OVERLAY/SECTION --- */
.form-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
  animation: fadeIn 0.3s ease;
}

.form-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  padding-bottom: 12px;
}

.btn-close {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 1.5rem;
  cursor: pointer;
}

#sound-registration-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group label {
  font-size: 0.8rem;
  color: var(--text-secondary);
  font-weight: 500;
}

.form-group input,
.form-group select,
.form-group textarea {
  background: rgba(0,0,0,0.2);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 6px;
  padding: 8px 12px;
  color: #fff;
  font-family: var(--font-body);
  font-size: 0.85rem;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: rgba(255,255,255,0.2);
}

.audio-input-methods {
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.audio-input-methods label {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.tabs {
  display: flex;
  gap: 6px;
  background: rgba(0,0,0,0.15);
  padding: 3px;
  border-radius: 6px;
}

.tab-btn {
  flex: 1;
  background: none;
  border: none;
  color: var(--text-secondary);
  padding: 6px;
  border-radius: 4px;
  font-size: 0.75rem;
  cursor: pointer;
  font-family: var(--font-body);
  transition: all 0.2s;
}

.tab-btn.active {
  background: rgba(255,255,255,0.08);
  color: #fff;
  font-weight: 500;
}

.tab-content {
  padding-top: 4px;
}

.recorder-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-action {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.08);
  color: #fff;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.8rem;
  cursor: pointer;
}

.record-status {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

#audio-preview-container {
  margin-top: 10px;
}

#audio-preview {
  width: 100%;
  height: 36px;
}

.file-drop-zone {
  border: 1.5px dashed rgba(255,255,255,0.1);
  border-radius: 6px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
}

.file-drop-zone:hover {
  border-color: rgba(255,255,255,0.2);
}

.file-drop-zone p {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.hidden-input {
  display: none;
}

.file-name-display {
  font-size: 0.75rem;
  color: var(--color-bay);
  margin-top: 6px;
}

.position-group {
  font-size: 0.75rem;
  background: rgba(255,255,255,0.03);
  padding: 8px;
  border-radius: 6px;
  border-left: 3px solid var(--color-cliff);
}

.btn-submit {
  background: #fff;
  color: var(--bg-color);
  border: none;
  border-radius: 6px;
  padding: 10px;
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
}

.btn-submit:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

/* --- UTILS --- */
.hidden { display: none !important; }
.placement-instruction {
  position: absolute;
  bottom: 24px;
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 20px;
  padding: 8px 16px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.5);
  pointer-events: none;
  animation: pulseInstruction 1.5s infinite alternate;
}

@keyframes pulseInstruction {
  0% { transform: translateY(0); }
  100% { transform: translateY(-4px); }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 tests/validate_css.py`
Expected: PASS: style.css features verified

- [ ] **Step 5: Commit**

```bash
git add style.css tests/validate_css.py
git commit -m "feat: add style.css core layout themes, glassmorphism and keyframe animations"
```

---

### Task 4: Main JS Application Logic

**Files:**
- Create: `app.js`
- Create: `tests/validate_app.py`

**Interfaces:**
- Consumes: `SOUND_DATA` from `data.js`
- Produces: Dynamic pins in `#pins-container` and list items in `#sounds-list`. Custom audio player state control.

- [ ] **Step 1: Write the failing App JS verification test**

Create `tests/validate_app.py`:
```python
import os

def test_app():
    if not os.path.exists("app.js"):
        print("FAIL: app.js does not exist")
        exit(1)
        
    with open("app.js", "r") as f:
        content = f.read()

    core_logic = [
        "localStorage",
        "SOUND_DATA",
        "getElementById",
        "pins-container",
        "addEventListener",
        "audioUrl"
    ]
    
    for term in core_logic:
        if term not in content:
            print(f"FAIL: Missing core logic term '{term}' in app.js")
            exit(1)

    print("PASS: app.js logic verified")

if __name__ == "__main__":
    test_app()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 tests/validate_app.py`
Expected: FAIL with "app.js does not exist"

- [ ] **Step 3: Write app.js Controller**

Create `app.js` with renderer, filter logic, custom audio play/pause, volume control, and progress bar updates:
```javascript
// --- STATE MANAGEMENT ---
let currentSoundsList = [];
let activeSound = null;

// --- DOM ELEMENTS ---
const pinsContainer = document.getElementById('pins-container');
const soundsListContainer = document.getElementById('sounds-list');
const searchInput = document.getElementById('search-input');
const filterChips = document.querySelectorAll('.chip');

// Player Elements
const mainAudio = document.getElementById('main-audio');
const btnPlayPause = document.getElementById('btn-play-pause');
const progressBar = document.getElementById('progress-bar');
const timeCurrent = document.getElementById('time-current');
const timeTotal = document.getElementById('time-total');
const playerCard = document.querySelector('.player-card');
const playerTitle = document.getElementById('player-title');
const playerStudent = document.getElementById('player-student');
const playerDesc = document.getElementById('player-desc');
const playerZoneBadge = document.getElementById('player-zone-badge');

// --- INITIALIZATION ---
window.addEventListener('DOMContentLoaded', () => {
  loadSounds();
  renderMap();
  renderList();
  setupAudioPlayer();
  setupFilters();
});

// Load static and local storage sounds
function loadSounds() {
  const localSounds = JSON.parse(localStorage.getItem('creativo_sounds')) || [];
  currentSoundsList = [...SOUND_DATA, ...localSounds];
}

// Render dynamic SVG map markers
function renderMap() {
  pinsContainer.innerHTML = '';
  
  currentSoundsList.forEach(sound => {
    // Group element for pin
    const pinGroup = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    pinGroup.setAttribute('id', `pin-${sound.id}`);
    pinGroup.setAttribute('class', `map-pin ${activeSound && activeSound.id === sound.id ? 'active-pin' : ''}`);
    pinGroup.setAttribute('transform', `translate(${sound.x}, ${sound.y})`);
    
    // Wave ripple circle
    const ripple = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    ripple.setAttribute('cx', '0');
    ripple.setAttribute('cy', '0');
    ripple.setAttribute('r', '6');
    ripple.setAttribute('class', `pin-ripple`);
    ripple.setAttribute('stroke', `currentColor`);
    ripple.style.color = `var(--color-${sound.zone})`;
    
    // Inner core circle
    const core = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    core.setAttribute('cx', '0');
    core.setAttribute('cy', '0');
    core.setAttribute('r', '6');
    core.setAttribute('class', `pin-core pin-${sound.zone}`);
    
    pinGroup.appendChild(ripple);
    pinGroup.appendChild(core);
    
    // Interaction
    pinGroup.addEventListener('click', (e) => {
      e.stopPropagation();
      selectSound(sound);
    });
    
    pinsContainer.appendChild(pinGroup);
  });
}

// Render student list sidebar
function renderList() {
  soundsListContainer.innerHTML = '';
  const filter = document.querySelector('.chip.active').dataset.filter;
  const searchVal = searchInput.value.toLowerCase().trim();
  
  const filtered = currentSoundsList.filter(sound => {
    const matchesFilter = filter === 'all' || sound.zone === filter;
    const matchesSearch = sound.student.toLowerCase().includes(searchVal) || 
                          sound.title.toLowerCase().includes(searchVal) || 
                          sound.description.toLowerCase().includes(searchVal);
    return matchesFilter && matchesSearch;
  });
  
  if (filtered.length === 0) {
    soundsListContainer.innerHTML = '<p class="sound-desc">No se encontraron sonidos</p>';
    return;
  }
  
  filtered.forEach(sound => {
    const item = document.createElement('div');
    item.setAttribute('class', `sound-item ${activeSound && activeSound.id === sound.id ? 'active-item' : ''}`);
    item.innerHTML = `
      <div class="item-info">
        <span class="item-title">${sound.title}</span>
        <span class="item-student">${sound.student}</span>
      </div>
      <span class="item-badge ${sound.zone}">${translateZone(sound.zone)}</span>
    `;
    
    item.addEventListener('click', () => selectSound(sound));
    soundsListContainer.appendChild(item);
  });
}

// Translate zone ids
function translateZone(zone) {
  const map = {
    forest: 'Bosque',
    bay: 'Bahía',
    cliff: 'Acantilado',
    valley: 'Valle'
  };
  return map[zone] || zone;
}

// Action when a sound is selected
function selectSound(sound) {
  activeSound = sound;
  
  // Highlight map markers
  document.querySelectorAll('.map-pin').forEach(pin => pin.classList.remove('active-pin'));
  const activePin = document.getElementById(`pin-${sound.id}`);
  if (activePin) activePin.classList.add('active-pin');
  
  // Highlight list item
  document.querySelectorAll('.sound-item').forEach(item => item.classList.remove('active-item'));
  renderList(); // Re-render to easily show selection status
  
  // Load to player
  playerTitle.textContent = sound.title;
  playerStudent.textContent = sound.student;
  playerDesc.textContent = sound.description;
  playerZoneBadge.className = `active-badge ${sound.zone}`;
  playerZoneBadge.textContent = translateZone(sound.zone);
  
  mainAudio.src = sound.audioUrl;
  btnPlayPause.disabled = false;
  
  // Play
  playAudio();
}

// Audio controllers
function setupAudioPlayer() {
  btnPlayPause.addEventListener('click', () => {
    if (mainAudio.paused) {
      playAudio();
    } else {
      pauseAudio();
    }
  });
  
  mainAudio.addEventListener('timeupdate', () => {
    if (!isNaN(mainAudio.duration)) {
      const pct = (mainAudio.currentTime / mainAudio.duration) * 100;
      progressBar.value = pct;
      timeCurrent.textContent = formatTime(mainAudio.currentTime);
    }
  });
  
  mainAudio.addEventListener('loadedmetadata', () => {
    timeTotal.textContent = formatTime(mainAudio.duration);
  });
  
  mainAudio.addEventListener('ended', () => {
    pauseAudio();
    progressBar.value = 0;
    timeCurrent.textContent = '0:00';
  });
  
  progressBar.addEventListener('input', () => {
    if (mainAudio.src) {
      const time = (progressBar.value / 100) * mainAudio.duration;
      mainAudio.currentTime = time;
    }
  });
}

function playAudio() {
  mainAudio.play().then(() => {
    btnPlayPause.textContent = '⏸';
    playerCard.classList.add('playing');
  }).catch(err => console.log('Audio playback error:', err));
}

function pauseAudio() {
  mainAudio.pause();
  btnPlayPause.textContent = '▶';
  playerCard.classList.remove('playing');
}

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s < 10 ? '0' : ''}${s}`;
}

// Search and filter setup
function setupFilters() {
  searchInput.addEventListener('input', renderList);
  
  filterChips.forEach(chip => {
    chip.addEventListener('click', () => {
      filterChips.forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      renderList();
    });
  });
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 tests/validate_app.py`
Expected: PASS: app.js logic verified

- [ ] **Step 5: Commit**

```bash
git add app.js tests/validate_app.py
git commit -m "feat: implement main JS controllers for map pins rendering, searching and player controls"
```

---

### Task 5: Sound Recording and Coordinate Selector Form

**Files:**
- Modify: `app.js`
- Modify: `index.html` (form action elements)
- Modify: `style.css` (form layout updates if any)
- Create: `tests/validate_full.py`

**Interfaces:**
- Consumes: User microphone streams, click coordinates relative to SVGRect bounds.
- Produces: Appended user sound in localStorage.

- [ ] **Step 1: Write the failing full integration check**

Create `tests/validate_full.py`:
```python
import os

def test_full_features():
    files = ["index.html", "style.css", "app.js", "data.js"]
    for f in files:
        if not os.path.exists(f):
            print(f"FAIL: File '{f}' missing")
            exit(1)
            
    with open("app.js", "r") as f:
        js = f.read()
        
    expected_blocks = [
        "navigator.mediaDevices.getUserMedia",
        "MediaRecorder",
        "audioUrl",
        "localStorage.setItem",
        "getBoundingClientRect",
        "offsetX", "offsetY",
        "isPlacingPin"
      ]
      
    for block in expected_blocks:
        if block not in js:
            print(f"FAIL: Missing logic for '{block}' in app.js")
            exit(1)
            
    print("PASS: Sound recorder and coordinate selector logic exists in app.js")

if __name__ == "__main__":
    test_full_features()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 tests/validate_full.py`
Expected: FAIL with missing logic for `getUserMedia` or `isPlacingPin`

- [ ] **Step 3: Implement sound recording and interactive click-to-place map listener**

Modify `app.js` by appending coordinates logic, tabs, recorder and form submission logic to the end of the file. 

Append the following code to `app.js` (you can do this via code replacement tools or clean file overwrite):
```javascript
// --- DYNAMIC FORM, MICROPHONE RECORDER & CLICK POSITION SELECTOR ---
const btnShowForm = document.getElementById('btn-show-form');
const btnCloseForm = document.getElementById('btn-close-form');
const uploadFormSection = document.getElementById('upload-form');
const searchSection = document.querySelector('.search-section');
const listSection = document.querySelector('.list-section');
const playerSection = document.getElementById('audio-player');

const tabRecord = document.getElementById('tab-record');
const tabFile = document.getElementById('tab-file');
const contentRecord = document.getElementById('content-record');
const contentFile = document.getElementById('content-file');

const btnRecordStart = document.getElementById('btn-record-start');
const btnRecordStop = document.getElementById('btn-record-stop');
const recordStatus = document.getElementById('record-status');
const audioPreview = document.getElementById('audio-preview');
const audioPreviewContainer = document.getElementById('audio-preview-container');

const fileDropZone = document.getElementById('file-drop-zone');
const formAudioFile = document.getElementById('form-audio-file');
const fileSelectedName = document.getElementById('file-selected-name');

const interactiveMap = document.getElementById('interactive-map');
const placementInstruction = document.getElementById('placement-instruction');
const coordsDisplay = document.getElementById('coords-display');
const btnSubmitSound = document.getElementById('btn-submit-sound');
const soundForm = document.getElementById('sound-registration-form');

// State variables for form
let activeTab = 'record'; // 'record' | 'file'
let mediaRecorder = null;
let audioChunks = [];
let recordedAudioBase64 = null;
let selectedCoordinates = null; // {x, y}
let isPlacingPin = false;

// Toggle Form Visibility
btnShowForm.addEventListener('click', () => {
  uploadFormSection.classList.remove('hidden');
  searchSection.classList.add('hidden');
  listSection.classList.add('hidden');
  playerSection.classList.add('hidden');
  resetForm();
});

btnCloseForm.addEventListener('click', () => {
  uploadFormSection.classList.add('hidden');
  searchSection.classList.remove('hidden');
  listSection.classList.remove('hidden');
  playerSection.classList.remove('hidden');
  stopMicrophoneIfRunning();
  disablePlacementMode();
});

// Tab Toggling
tabRecord.addEventListener('click', () => {
  activeTab = 'record';
  tabRecord.classList.add('active');
  tabFile.classList.remove('active');
  contentRecord.classList.remove('hidden');
  contentFile.classList.add('hidden');
  checkSubmitValidity();
});

tabFile.addEventListener('click', () => {
  activeTab = 'file';
  tabFile.classList.add('active');
  tabRecord.classList.remove('active');
  contentFile.classList.remove('hidden');
  contentRecord.classList.add('hidden');
  checkSubmitValidity();
});

// Microphone Recording Code
btnRecordStart.addEventListener('click', async () => {
  audioChunks = [];
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    
    mediaRecorder.ondataavailable = event => {
      audioChunks.push(event.data);
    };
    
    mediaRecorder.onstop = () => {
      const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
      const reader = new FileReader();
      reader.readAsDataURL(audioBlob);
      reader.onloadend = () => {
        recordedAudioBase64 = reader.result;
        audioPreview.src = URL.createObjectURL(audioBlob);
        audioPreviewContainer.classList.remove('hidden');
        recordStatus.textContent = 'Grabación completada y lista.';
        checkSubmitValidity();
      };
      
      // Stop media tracks
      stream.getTracks().forEach(track => track.stop());
    };
    
    mediaRecorder.start();
    btnRecordStart.classList.add('hidden');
    btnRecordStop.classList.remove('hidden');
    recordStatus.textContent = 'Grabando... habla ahora!';
  } catch (err) {
    console.error('Error al acceder al micrófono:', err);
    recordStatus.textContent = 'Error: No se pudo acceder al micrófono.';
  }
});

btnRecordStop.addEventListener('click', () => {
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    mediaRecorder.stop();
    btnRecordStart.classList.remove('hidden');
    btnRecordStop.classList.add('hidden');
  }
});

function stopMicrophoneIfRunning() {
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    mediaRecorder.stop();
  }
}

// File Upload Logic
fileDropZone.addEventListener('click', () => formAudioFile.click());

formAudioFile.addEventListener('change', () => {
  const file = formAudioFile.files[0];
  if (file) {
    fileSelectedName.textContent = `Seleccionado: ${file.name}`;
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onloadend = () => {
      recordedAudioBase64 = reader.result;
      checkSubmitValidity();
    };
  }
});

// Drag and drop events
fileDropZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  fileDropZone.style.borderColor = 'rgba(255,255,255,0.4)';
});

fileDropZone.addEventListener('dragleave', () => {
  fileDropZone.style.borderColor = 'rgba(255,255,255,0.1)';
});

fileDropZone.addEventListener('drop', (e) => {
  e.preventDefault();
  fileDropZone.style.borderColor = 'rgba(255,255,255,0.1)';
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith('audio/')) {
    fileSelectedName.textContent = `Seleccionado: ${file.name}`;
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onloadend = () => {
      recordedAudioBase64 = reader.result;
      checkSubmitValidity();
    };
  }
});

// Click-to-place map pins coordinates
interactiveMap.addEventListener('click', (e) => {
  if (!uploadFormSection.classList.contains('hidden')) {
    enablePlacementMode();
    
    // Get click coordinates relative to SVG viewBox (0-800, 0-600)
    const rect = interactiveMap.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * 800;
    const y = ((e.clientY - rect.top) / rect.height) * 600;
    
    selectedCoordinates = {
      x: Math.round(x),
      y: Math.round(y)
    };
    
    coordsDisplay.textContent = `📍 Coordenadas: X=${selectedCoordinates.x}, Y=${selectedCoordinates.y}`;
    coordsDisplay.style.color = 'var(--color-forest)';
    
    checkSubmitValidity();
  }
});

function enablePlacementMode() {
  isPlacingPin = true;
  placementInstruction.classList.remove('hidden');
  interactiveMap.style.cursor = 'crosshair';
}

function disablePlacementMode() {
  isPlacingPin = false;
  placementInstruction.classList.add('hidden');
  interactiveMap.style.cursor = 'default';
}

// Form validation helper
function checkSubmitValidity() {
  const hasStudent = document.getElementById('form-student').value.trim() !== '';
  const hasTitle = document.getElementById('form-title').value.trim() !== '';
  const hasDesc = document.getElementById('form-desc').value.trim() !== '';
  const hasAudio = recordedAudioBase64 !== null;
  const hasCoords = selectedCoordinates !== null;
  
  btnSubmitSound.disabled = !(hasStudent && hasTitle && hasDesc && hasAudio && hasCoords);
}

// Live form input listeners
['form-student', 'form-title', 'form-desc'].forEach(id => {
  document.getElementById(id).addEventListener('input', checkSubmitValidity);
});

// Form Reset
function resetForm() {
  soundForm.reset();
  recordedAudioBase64 = null;
  selectedCoordinates = null;
  audioPreviewContainer.classList.add('hidden');
  audioPreview.src = '';
  fileSelectedName.textContent = '';
  recordStatus.textContent = 'Listo para grabar';
  coordsDisplay.textContent = '📍 Ubicación en el mapa: Pendiente (haz clic en el mapa)';
  coordsDisplay.style.color = 'var(--text-secondary)';
  btnSubmitSound.disabled = true;
  disablePlacementMode();
}

// Form Submission
soundForm.addEventListener('submit', (e) => {
  e.preventDefault();
  
  const student = document.getElementById('form-student').value.trim();
  const title = document.getElementById('form-title').value.trim();
  const zone = document.getElementById('form-zone').value;
  const description = document.getElementById('form-desc').value.trim();
  
  const newSound = {
    id: `sound-local-${Date.now()}`,
    student,
    title,
    description,
    zone,
    x: selectedCoordinates.x,
    y: selectedCoordinates.y,
    audioUrl: recordedAudioBase64,
    date: new Date().toISOString().split('T')[0]
  };
  
  // Save to localStorage
  const localSounds = JSON.parse(localStorage.getItem('creativo_sounds')) || [];
  localSounds.push(newSound);
  localStorage.setItem('creativo_sounds', JSON.stringify(localSounds));
  
  // Re-render
  loadSounds();
  renderMap();
  renderList();
  
  // Close form panel
  btnCloseForm.click();
});
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 tests/validate_full.py`
Expected: PASS: Sound recorder and coordinate selector logic exists in app.js

- [ ] **Step 5: Commit**

```bash
git add app.js tests/validate_full.py
git commit -m "feat: complete form control flow, microphone recording and dynamic maps hotspots registration"
```
