# DataSphere

DataSphere is a Flask + Pandas web application for quick CSV analysis.
You can upload a dataset, preview records, clean data, run basic analytics, apply filters, and download the processed file.

## Features

- CSV upload with validation (`.csv` only, max 16 MB).
- Instant preview of column names and first 10 rows.
- Data cleaning: remove rows with missing values and exact duplicates.
- Aggregates for numeric columns: `sum`, `average`, `min`, `max`.
- Statistics for numeric columns: `mean`, `median`, `variance`, `std_dev`.
- Row filtering with constraints: `>`, `<`, `==`, `>=`, `<=`, `!=`.
- Download processed dataset from the server.

## Tech Stack

- Backend: Flask
- Data processing: Pandas
- Frontend: Vanilla HTML/CSS/JavaScript

## Project Structure

```text
datasphrere/
+-- DataSphere/
|   +-- app.py                    # Flask app and API routes
|   +-- data_processor.py         # CSV processing + analytics helpers
|   +-- requirements.txt          # Python dependencies
|   +-- templates/
|   |   +-- index.html            # Single-page UI
|   +-- uploads/
|       +-- .keep                 # Upload directory placeholder
+-- uploads/                      # Sample CSV datasets
|   +-- Titanic-Dataset.csv
|   +-- employees.csv
|   +-- scheduling_results_export.csv
+-- README.md
```

## Prerequisites

- Python 3.10+ (recommended)
- `pip`

## Setup and Run

From the repository root (`datasphrere`):

```bash
python -m venv .venv
```

Activate the virtual environment:

- Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

- macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r DataSphere/requirements.txt
```

Start the app:

```bash
python DataSphere/app.py
```

Open in browser:

`http://127.0.0.1:5000`

## How It Works

1. Upload a CSV file from the homepage.
2. The app stores it in `DataSphere/uploads/` and shows a 10-row preview.
3. Use operations panel to:
   - Clean dataset (`/api/clean`)
   - Run aggregates/statistics (`/api/aggregate`, `/api/statistics`)
   - Apply filter constraints (`/api/filter`)
4. Download the current stored file via `/download/<filename>`.

## API Reference

### `POST /upload`

Upload and parse a CSV file.

- Form-data:
  - `file`: CSV file
- Success response:
  - `message`
  - `columns` (list)
  - `data` (first 10 rows)

### `POST /api/clean`

Clean uploaded file (drop missing values + duplicates) and overwrite saved CSV.

- JSON body:
  - `filename` (string)
- Success response:
  - `message`
  - `original_rows`
  - `cleaned_rows`
  - `columns`
  - `data` (first 10 rows of cleaned dataset)

### `POST /api/aggregate`

Calculate aggregate metrics for a selected numeric column.

- JSON body:
  - `filename` (string)
  - `column_name` (string)
- Success response:
  - `message`
  - `data` with `sum`, `average`, `min`, `max`

### `POST /api/statistics`

Calculate statistical metrics for a selected numeric column.

- JSON body:
  - `filename` (string)
  - `column_name` (string)
- Success response:
  - `message`
  - `data` with `mean`, `median`, `variance`, `std_dev`

### `POST /api/filter`

Filter rows based on a condition.

- JSON body:
  - `filename` (string)
  - `column_name` (string)
  - `condition` (`>`, `<`, `==`, `>=`, `<=`, `!=`)
  - `value` (string/number)
- Success response:
  - `message`
  - `filtered_rows`
  - `columns`
  - `data` (first 10 rows of filtered results)

### `GET /download/<filename>`

Download a saved CSV from `DataSphere/uploads/`.

## Notes and Limitations

- Only CSV uploads are supported.
- Maximum upload size is 16 MB.
- Table preview returns up to 10 rows per operation.
- Clean operation overwrites the existing uploaded file.
- Numeric analytics coerce non-numeric values to `NaN` before calculations.

## Sample Data

Sample datasets are available under the root `uploads/` folder:

- `Titanic-Dataset.csv`
- `employees.csv`
- `scheduling_results_export.csv`