
# Currency Conversion Agent 💱

A Python Flask-based currency conversion application that accepts natural-language requests and converts amounts using the latest available exchange rates from the Frankfurter API.

## Features

- Natural-language currency conversion requests
- Supports currency names, aliases, and ISO codes
- Latest available exchange rates from Frankfurter
- Automatic conversion calculation
- Displays converted amount, exchange rate, and rate date
- Input validation and meaningful error messages
- API retry mechanism and response caching
- Automated tests using pytest
- Responsive web interface

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Exchange Rate API | Frankfurter API |
| HTTP Requests | Requests |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
Calculator-AI-Agent/
├── agent.py
├── app.py
├── currency_api.py
├── currency_parser.py
├── requirements.txt
├── static/
│   ├── script.js
│   └── style.css
├── templates/
│   └── index.html
├── tests/
│   ├── test_app.py
│   ├── test_currency_api.py
│   └── test_currency_parser.py
└── .gitignore
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/swap-spec/currency-conversion-agent.git
cd currency-conversion-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

## Run Tests

```bash
python -m pytest -v
```

## Example Requests

- `100 USD to INR`
- `50 euros to yen`
- `Convert 200 dollars into rupees`
- `How much INR will I get for 100 USD?`
- `500 Chinese yuan to Japanese yen`

## Exchange Rate Provider

This application uses the [Frankfurter API](https://www.frankfurter.app/) to retrieve exchange-rate data.

The conversion is calculated by the Python backend using the rate returned by the API.

## Current Scope and Limitations

- Supports currencies available through the Frankfurter API.
- Uses the latest available provider rates, not live trading-market quotes.
- Historical currency conversion and cryptocurrency conversion are outside the current scope.
- Natural-language understanding uses rule-based parsing rather than an LLM.

## Future Improvements

- More flexible natural-language understanding
- Historical exchange-rate conversion
- Additional automated integration tests
- Production deployment and monitoring

## License

This project is available for educational and personal portfolio purposes.
