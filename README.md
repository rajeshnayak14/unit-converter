
# Unit Converter

Stateless unit-conversion web app with a Flask backend and a vanilla-JS
frontend. No login, no server-side storage.

## Run

```bash
pip install -r requirements.txt
FLASK_APP=backend/app.py flask run --host=0.0.0.0 -p 8080
```

Then open http://localhost:8080/.

## API

`GET /api/convert?category=<cat>&from=<unit>&to=<unit>&value=<number>`

- `category`, `from`, and `to` are case-sensitive lowercase only.
- `value` must be non-empty and numeric.
- Success (200): `{"value": <number>, "from": "<unit>", "to": "<unit>", "result": <number>}`
- Errors (400): `{"error": "<message>"}` for missing parameters, empty or
  non-numeric values, unknown units or categories, case-invalid parameters,
  and temperature inputs below absolute zero.

## Units

- Length: meter, kilometer, centimeter, mile, foot, inch
- Weight: kilogram, gram, pound, ounce
- Temperature: Celsius, Fahrenheit, Kelvin

## Notes

- Results round to 4 decimal places using half-up rounding.
- Result strings use singular unit names: `<value> <from> = <result> <to>`.
- The UI keeps the last 5 conversions in a Recent list (newest first) in
  browser memory only; it is cleared on page reload or close.
- The API never stores conversions.
