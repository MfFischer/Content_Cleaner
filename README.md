# Content-Cleaner API

Ein REST-API Service zum Entfernen von AI-Watermarks und unerwünschten Zeichen aus Textinhalten.

##  Technologie-Entscheidungen

### Backend: Python + FastAPI
**Begründung für "Learn-Zone" Wahl:**
- **FastAPI**: Moderne, async-fähige Python Web-Framework mit automatischer OpenAPI/Swagger-Dokumentation
- **Pydantic**: Type-Safety und automatische Request/Response-Validierung
- **Strukturiertes Logging**: JSON-Output für professionelle Monitoring-Integration
- **Performance**: Uvicorn ASGI-Server für hohe Concurrent-Request-Performance

### Frontend: Vanilla TypeScript (Learn-Zone)
**Moderne TypeScript-Entwicklung** ohne Framework-Overhead:
- **TypeScript Source**: `static/app.ts` mit vollständiger Type-Safety
- **Compiled JavaScript**: Automatisch zu `static/js/app.js` kompiliert
- **Interface Definitions**: `CleanRequest`, `CleanResponse`, `ApiError`
- **Generic Functions**: Type-safe DOM-Element-Getter `getElement<T>()`
- **JSDoc Integration**: Vollständige Typisierung auch im kompilierten Code
- **Modern Patterns**: Async/Await, Error Handling, Event Delegation

### Vorteile dieser Architektur:
1. **Automatische API-Dokumentation** via Swagger UI (`/docs`)
2. **Type Safety** durch Pydantic Models (Backend) + TypeScript-Patterns (Frontend)
3. **Dependency Injection** für saubere Auth/Rate-Limiting-Integration
4. **Async Support** für bessere Skalierbarkeit
5. **Moderne Patterns** (Type Hints, Structured Logging, Type-safe DOM)

##  Features

### ✅ MUSS-Anforderungen (API)
- ✅ `POST /clean` Endpoint
- ✅ Bearer Token Authentication
- ✅ JSON Request/Response Format
- ✅ Rate Limiting (60 req/min)
- ✅ Proper HTTP Status Codes (401, 403, 400, 429)
- ✅ Strukturierte Dokumentation

### ✅ KANN-Anforderungen (Web GUI)
- ✅ Responsive Web-Interface
- ✅ Input/Output Textareas
- ✅ "Bereinigen"-Button mit API-Integration
- ✅ Deutsche Benutzeroberfläche
- ✅ Echtzeit-Statistiken

##  Setup & Installation

### Voraussetzungen
- Python 3.8+
- pip

### Installation
```bash
# 1. Repository klonen/herunterladen
cd content-cleaner

# 2. Virtual Environment erstellen (empfohlen)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate     # Windows

# 3. Dependencies installieren
pip install -r requirements.txt

# 4. Environment-Datei erstellen
cp .env.example .env
# Bearbeite .env und setze dein API_TOKEN
```

### Konfiguration (.env)
```env
API_TOKEN-api-token-here
HOST=0.0.0.0
PORT=8000
DEBUG=false
RATE_LIMIT_REQUESTS=60
RATE_LIMIT_WINDOW=60
```

**Sicherheitshinweis**: Demo-Token siehe `.env` oder email. In Produktion sollten Tokens niemals in öffentlichen Repositories stehen.

##  Ausführung

### TypeScript Development 
```bash
# Install TypeScript 
npm install -g typescript

# Compile TypeScript to JavaScript
tsc

# Watch mode for development
tsc --watch
```

### Server starten
```bash
# Entwicklung
python main.py

# Oder direkt mit uvicorn
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

### Zugriff
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **Web GUI**: http://localhost:8000/gui
- **Health Check**: http://localhost:8000/

##  API Spezifikation

### POST /clean
Bereinigt Textinhalte von AI-Watermarks und unerwünschten Zeichen.

**Authentication:** Bearer Token im Authorization Header

**Request:**
```json
{
  "text": "<raw-content>"
}
```

**Response:**
```json
{
  "clean": "<bereinigter-content>"
}
```

**HTTP Status Codes:**
- `200`: Erfolgreich bereinigt
- `400`: Ungültiges JSON/Parsing-Fehler
- `401`: Fehlendes oder ungültiges Token
- `403`: Gesperrtes Token
- `429`: Rate Limit überschritten (60 req/min)

### Beispiel cURL
```bash
curl -X POST "http://localhost:8000/clean" \
  -H "Authorization: Bearer <your-demo-token>" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello—world  test"}'
```

## 🧹 Bereinigungs-Features

### Unicode-Zeichen (33+ Zeichen entfernt)
- Invisible Characters: ZWSP, ZWNJ, ZWJ, WJ, etc.
- Typographic Characters: EM DASH, EN DASH, Smart Quotes
- Space Variants: EM SPACE, EN SPACE, NBSP, etc.
- Control Characters: Alle Zeichen < U+001F

### HTML-Bereinigung
- Entfernung von `<span style="">` Tags
- Normalisierung doppelter `<br>` Sequenzen
- Entfernung leerer `<p>` Tags
- Entfernung von `<div>` Tags
- Word-"Müll-Tags" Bereinigung

### Text-Normalisierung
- Gedankenstriche → einfacher Bindestrich (-)
- Mehrfache Leerzeichen → einzelnes Leerzeichen
- Trimming von führenden/nachgestellten Leerzeichen

##  Tests

```bash
# Alle Tests ausführen
pytest

# Mit Coverage
pytest --cov=src

# Verbose Output
pytest -v
```

##  Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "main.py"]
```

##  Bekannte Limitationen

1. **Performance**: Große Texte (>1MB) können längere Verarbeitungszeit benötigen
2. **HTML-Parsing**: Sehr malformiertes HTML könnte unvollständig bereinigt werden
3. **Rate Limiting**: In-Memory-Implementation (nicht persistent über Server-Restarts)
4. **Authentication**: Statisches Token (für Produktion OAuth2 empfohlen)

## Architektur-Übersicht

```
src/
├── api.py          # FastAPI App + Endpoints
├── models.py       # Pydantic Request/Response Models
├── cleaner.py      # Core Text Cleaning Logic
├── auth.py         # Authentication & Authorization
├── middleware.py   # Rate Limiting
└── config.py       # Environment Configuration

tests/
├── test_cleaner.py # Unit Tests für Cleaning Logic
└── test_api.py     # Integration Tests für API

static/
├── index.html          # Clean HTML 
├── app.ts             # TypeScript source 
└── js/
    └── app.js         # Compiled JavaScript 
```


##  Demo

### Quick Start für Demo:
```bash
# 1. Clone repository
git clone https://github.com/MfFischer/Content_Cleaner.git
cd content-cleaner-challenge

# 2. Setup environment
cp .env.example .env
pip install fastapi uvicorn beautifulsoup4 bleach pytest httpx

# 3. Run tests
pytest tests/ -v

# 4. Start server
uvicorn src.api:app --host 127.0.0.1 --port 8000

# 5. Access:
# - Swagger: http://127.0.0.1:8000/docs
# - Web GUI: http://127.0.0.1:8000/gui

```

### Demo Token:
**Bearer Token**: See `.env` or  email for demo credentials

Use the provided token in:
- Web GUI API Token field
- Swagger "Authorize" button
- cURL commands: `-H "Authorization: Bearer <your-token>"`

### Automated Demo Script:
```bash
# Run comprehensive API demo (tests all endpoints and error conditions)
python demo_api.py
```
**Features**: Tests all endpoints, authentication, rate limiting, and text cleaning scenarios with detailed output.
