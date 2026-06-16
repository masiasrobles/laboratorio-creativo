# Especificación de Diseño: Cartografía Sonora Interactiva - Laboratorio Creativo

**Fecha:** 2026-06-16  
**Estado:** Propuesto para revisión  
**Autor:** Antigravity  

---

## 1. Resumen Ejecutivo
El proyecto **Laboratorio Creativo** es una plataforma web interactiva de tipo Single Page Application (SPA) que sirve como repositorio digital para grabaciones sonoras creadas por estudiantes. El objetivo principal es visualizar y reproducir estas grabaciones a través de una **cartografía sonora interactiva** representada por un mapa ilustrado en formato SVG. Cada registro de audio estará geolocalizado en una de las zonas temáticas de una "Isla Creativa" de fantasía.

---

## 2. Requisitos del Sistema

### Funcionalidades Clave
* **Mapa SVG Interactivo:** Un mapa ilustrado de una isla dividido en 5 zonas creativas que responden a interacciones táctiles y del cursor (hover y clic).
* **Marcadores Dinámicos (Pins):** Representación de los audios de los estudiantes como marcadores sobre el mapa que pulsan cuando están activos.
* **Filtros y Búsqueda:** Una barra lateral que permite filtrar los audios por zona, nombre del estudiante o título del sonido.
* **Reproductor de Audio Personalizado:** Un reproductor estilizado que muestra el progreso del audio, metadatos del estudiante y una animación de onda sonora.
* **Registro de Audios con "Click to Place":** Un formulario que permite a nuevos estudiantes registrar sus audios seleccionando un punto físico en el mapa con un clic.
* **Grabación de Sonido Integrada:** Capacidad para grabar audio directamente desde el micrófono usando la API `MediaRecorder` del navegador o arrastrando un archivo de sonido local.
* **Persistencia en LocalStorage:** Combinación de datos predefinidos estáticamente y datos añadidos por el usuario almacenados de forma persistente en el navegador.

---

## 3. Estructura de Archivos del Proyecto
El proyecto se organizará en la raíz de `/Users/masiasrobles/laboratorio-creativo` con los siguientes archivos:

```text
laboratorio-creativo/
├── index.html            # Estructura del sitio, barra lateral y SVG del mapa
├── style.css             # Estilos CSS, diseño responsive, paleta de colores HSL y animaciones
├── app.js                # Controlador de eventos, reproductor, grabador y renderizado dinámico
├── data.js               # Repositorio inicial de audios precargados
└── audio/                # Archivos de audio predeterminados (.mp3)
```

---

## 4. Diseño del Mapa SVG y Zonas
El SVG estará incrustado directamente en el HTML y tendrá un `viewBox="0 0 800 600"` para garantizar la adaptabilidad. Contará con 5 áreas representadas mediante trazados (`<path>` o `<polygon>`) interactivos:

| Id de Zona | Nombre de la Zona | Temática Sonora | Color de Acento (HSL) |
|---|---|---|---|
| `forest` | Bosque de los Susurros | Palabra hablada, relatos, poesía | Verde Esmeralda (`hsl(150, 80%, 50%)`) |
| `bay` | Bahía del Ritmo | Música, ritmos, percusión corporal | Azul Eléctrico (`hsl(210, 90%, 55%)`) |
| `cliff` | Acantilado de Foley | Efectos de sonido, objetos, foley | Naranja Fuego (`hsl(25, 95%, 50%)`) |
| `valley` | Valle de la Memoria | Paisajes sonoros, ambiente de barrio | Oro Cálido (`hsl(45, 90%, 50%)`) |
| `faro` | Faro de la Creatividad | Centro, selección aleatoria de sonidos | Blanco/Brillante (`hsl(0, 0%, 100%)`) |

Cada zona tendrá una clase `.map-zone` que cambiará su opacidad y resplandor con transiciones CSS suaves al pasar el cursor.

---

## 5. Modelo de Datos y Almacenamiento
Los audios se estructuran con el siguiente modelo de datos en JavaScript:

```typescript
interface SoundRecord {
  id: string;          // Generado dinámicamente con Date.now()
  student: string;     // Nombre del estudiante
  title: string;       // Título de la obra sonora
  description: string; // Contexto de la grabación
  zone: 'forest' | 'bay' | 'cliff' | 'valley';
  x: number;           // Coordenada X relativa al viewBox (0-800)
  y: number;           // Coordenada Y relativa al viewBox (0-600)
  audioUrl: string;    // Ruta local (data.js) o DataURL en base64 (localStorage)
  date: string;        // Fecha en formato YYYY-MM-DD
}
```

### Gestión de Datos:
1. Al cargar la página, se leen los datos predefinidos de `data.js` (un array inicial con ~4 registros).
2. Se leen las grabaciones del usuario almacenadas en `localStorage.getItem('creativo_sounds')`.
3. Se fusionan ambos arrays para renderizar los pins en el mapa y la lista en la barra lateral.
4. Cuando el usuario registra un sonido nuevo, este se guarda en el array de `localStorage` y el mapa se updates sin recargar.

---

## 6. Grabación de Sonido Novedosa
La plataforma integrará una interfaz de grabación de voz interactiva:
1. **Acceso a micrófonos:** Solicitud de permisos con `navigator.mediaDevices.getUserMedia`.
2. **Grabación interactiva:** Muestra un temporizador y un ecualizador simulado por CSS mientras graba.
3. **Conversión a Blob:** El flujo de audio grabado se guarda como un blob de formato de audio nativo (ej. `audio/webm` o `audio/ogg`).
4. **Conversión a Base64:** Para persistir el audio en `localStorage`, el blob se lee como un DataURL utilizando un `FileReader` y se guarda en la propiedad `audioUrl`.

---

## 7. Sistema de Diseño (CSS) e Interfaz Visual

### Estética Premium
* **Fondo del Sitio:** Oscuro profundo (`#0b0f19`) para crear contraste y misterio.
* **Paneles de la Barra Lateral:** Efecto de vidrio esmerilado (Glassmorphism) con:
  ```css
  background: rgba(15, 23, 42, 0.65);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
  ```
* **Tipografía:** Usaremos fuentes modernas de Google Fonts: *Outfit* para títulos principales y *Plus Jakarta Sans* para textos e interfaces.
* **Micro-animaciones:**
  * Pines en estado de reproducción activa emitirán círculos concéntricos expansivos que simulan ondas sonoras (`@keyframes ripple`).
  * Los botones tendrán transiciones suaves en su escalado y color al pasar el cursor.

---

## 8. Estrategia de Verificación y Pruebas
Dado que es una SPA de vanilla Javascript, la verificación se basará en pruebas funcionales en navegador y validaciones lógicas en el código:
1. **Lógica de Datos:** Pruebas unitarias implícitas para la carga, fusión y guardado de localStorage en `app.js`.
2. **Compatibilidad del Grabador:** Gestión de errores en caso de que el usuario no otorgue permisos de micrófono o el navegador no soporte `MediaRecorder`.
3. **Interactividad del SVG:** Verificación del posicionamiento exacto del pin al hacer clic y del cálculo del offset de coordenadas respecto al viewBox del SVG.
