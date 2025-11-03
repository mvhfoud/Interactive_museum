# Interactive Museum

A virtual 3D museum that adapts to each visitor. rooms and artworks change dynamically based on what you explore.

## Features
- 3D rooms generated with Babylon.js  
- Smart graph-based recommendations reacting in real time  
- Live analytics dashboard showing favorite themes and time spent  

## Setup
**Requires:** Python 3.8+

**Install & Run:**
```bash
pip install -r requirements.txt
python serveur/serveur.py
```
Flask runs at [http://127.0.0.1:5000](http://127.0.0.1:5000)

**Client:**  
Open `client/index.html` (Firefox recommended).  

Auto-refresh every 5 seconds with active session stats.

## Docker
```bash
docker compose up --build
```
- Backend → [http://localhost:5000](http://localhost:5000)  
- Frontend → [http://localhost:8080](http://localhost:8080)

Stop with:
```bash
docker compose down
```
