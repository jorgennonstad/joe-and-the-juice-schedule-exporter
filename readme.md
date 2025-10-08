# Joe & The Juice Workplaner Scraper

This Python script fetches your scheduled shifts from Joe & The Juice's internal system, calculates hours and earnings per pay period, generates a structured CSV, and creates a calendar file (.ics) that can be imported into Google Calendar.

The script is intended for personal use and requires access to the API via your browser (Bearer Token).

---

## 🔧 Dependencies

The script uses the following Python packages:

- `requests` – for fetching data from the API  
- `python-dateutil` – for parsing ISO dates  
- `icalendar` – for creating the calendar file (.ics)  
- `collections` – for `defaultdict` (standard library)  
- `datetime` – standard library  
- `csv` – standard library  

Install the external packages:

```bash
pip install requests python-dateutil icalendar
```

---

## ⚙️ Configuration (`.env` file)

Instead of a config file, create a `.env` file in the project root with the following format:

```env
BEARER_TOKEN=Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVC...
API_URL=https://api2.joejuice.com/latest/shiftplanning/shifts?filter=...
TIMELONN=205
```

### How to get `API_URL` and `BEARER_TOKEN`

1. Open the [Workplan / Shiftplan] in your browser.
2. Right-click and choose **Inspect Element**.
3. Go to the **Network tab** and find the request fetching your shifts (usually a `GET` on `shiftplanning/shifts`).
4. Copy the **URL** and paste it as `API_URL` in the `.env` file.
5. Find the **Authorization header** (Bearer Token) from the request and paste it as `BEARER_TOKEN`.

> ⚠️ Note: The token expires after a while, so you'll need to update it if the script stops working.

---

### ⚙️ Optional URL modifications

You can tweak the API URL to fetch exactly the shifts you want:

1. **Date range**

   * Parameters:

     * `:planned_period.from=ge='YYYY-MM-DD'` → fetch shifts **from and including** this date.
     * `:planned_period.from=le='YYYY-MM-DD'` → fetch shifts **up to and including** this date.
   * Example:

     ```text
     :planned_period.from=ge='2025-10-01';:planned_period.from=le='2025-10-31'
     ```

     This fetches all shifts in **October 2025**.

2. **Limit**

   * Parameter: `&limit=XXX`
   * Sets the **maximum number of shifts returned per request**.
   * Example: `&limit=100` → fetch up to 100 shifts.

3. **Offset**

   * Parameter: `&offset=XXX`
   * Skips a number of shifts, useful for pagination if you have many shifts.
   * Example: `&limit=100&offset=100` → fetch shifts 101–200.

> ⚡ Tip: Combine date range, limit, and offset to fetch exactly the shifts you need.

---

## 🚀 Usage

Run the script with Python:

```bash
python joe.py
```

The script will:

1. Fetch your shifts from the API.
2. Calculate duration and earnings per shift.
3. Group shifts by pay period.
4. Print a structured table in the console.
5. Create a CSV file: `mine_skift.csv`.
6. Create a calendar file: `mine_vakter.ics` (importable into Google Calendar).

---

## 🗂 Output

* **CSV** (`mine_skift.csv`) with columns:

  * Date
  * Start
  * End
  * Workplace
  * Hours
  * Earnings (NOK)
  * Pay period

* **Calendar file** (`mine_vakter.ics`) for Google Calendar, including:

  * Shift location and earnings in the summary
  * Start/end times
  * Description with duration and pay period

---

## ⚡ Tips

* Update `TIMELONN` in `.env` if your hourly wage changes.
* Make sure `BEARER_TOKEN` is valid – it will expire after a while.
* You can filter periods directly in `API_URL` using the examples above.

---
