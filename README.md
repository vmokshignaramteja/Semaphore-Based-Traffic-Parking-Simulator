# Semaphore-Based Traffic / Parking Simulator

An Operating Systems project demonstrating counting semaphores and thread synchronization through a browser-based parking-capacity simulator.

## Features
- Counting semaphore controls available parking permits.
- Vehicle arrivals are handled by worker threads.
- Additional vehicles wait when all parking bays are occupied.
- A separate lock protects shared application state.
- Live parking-bay dashboard, waiting queue, semaphore register and event log.
- Configurable parking capacity and simulated stay duration.
- Automatic vehicle-arrival demonstration mode.
- Responsive interface with reduced-motion support.
- Privacy Policy and Terms pages.

## Technology
- Python 3 and Flask
- `threading.Semaphore`, `threading.Lock`, `threading.Thread`
- HTML, CSS and JavaScript

## Run on Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Demonstration
1. Click **Admit vehicle** several times or start auto arrivals.
2. Observe the occupied bays and available semaphore permits.
3. Fill all bays, then admit another vehicle.
4. The additional worker waits at `Semaphore.acquire()`.
5. When a parked vehicle exits, its worker calls `release()` and capacity becomes available.
6. Explain the distinction between the counting semaphore (capacity control) and the lock (shared-state protection).

## Project documents
The `docs/` directory contains the final PowerPoint presentation and Word report.

## Team
See [team.csv](team.csv) for class roll numbers, university roll numbers and names.

## Limitations
This is an academic local demonstration. State is held in memory and cleared when the server restarts. The Flask development server is not intended for production deployment. The model does not control physical gates, sensors or vehicles.

## License
For academic demonstration and learning. Add a formal open-source license only if the project team agrees to its terms.
