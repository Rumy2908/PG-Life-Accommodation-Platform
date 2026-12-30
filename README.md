# PG Life Management System

## Requirements

- Python 3.10 or newer

## Setup

1. Install the Python dependencies from this folder:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Start the web app:

   ```powershell
   python -m uvicorn main:app --host 127.0.0.1 --port 8001
   ```

3. Open `http://127.0.0.1:8001`. The local SQLite database is created and filled with sample properties on first run. It needs no password or separate database server.

The project also supports MySQL. Copy `.env.example` to `.env`, set `DB_BACKEND=mysql`, enter your MySQL credentials, start MySQL, and import `Database\pg_life.sql`.

Opening an HTML file directly or using a static-only Live Server does not start the Python API, so login and property data will not work. The pages use HTML, CSS and JavaScript, and the API uses Python/FastAPI. PHP is not required.
