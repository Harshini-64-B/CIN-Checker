# CIN Checker

A web-based tool to validate and decode Indian Corporate Identity Numbers (CINs) and Limited Liability Partnership Identification Numbers (LLPINs).

**Live Application:** https://cin-checker-v4h7.onrender.com/

**GitHub Repository:** https://github.com/Harshini-64-B/CIN-Checker

---

## 1. Project Overview

CIN Checker is a web application that allows users to validate multiple Indian company CINs and LLPINs by entering one identifier per line.

For CINs, the application checks the individual components of the identifier and provides decoded company information. For LLPINs, it checks whether the identifier follows the expected format.

The application identifies invalid inputs and provides specific validation error messages to help users understand what went wrong.

## 2. Features

- **Bulk Validation:** Validate multiple CINs and LLPINs in a single submission.
- **CIN Validation:** Check the structure and individual components of a 21-character CIN.
- **LLPIN Validation:** Check LLPINs against the expected `AAA-1234` format.
- **Detailed Error Messages:** Identify specific validation failures instead of returning only a generic invalid status.
- **CIN Decoding:** Display the decoded information of valid CINs.
- **Company Information:** Display listing status, industry code, state, incorporation year, company type and registration number.
- **Search:** Search through validation results.
- **Filters:** Filter CIN results using entity type, listing status, state, incorporation year and company type.
- **Pagination:** Navigate through results in manageable pages.
- **Responsive Interface:** Designed to work across desktop, tablet and mobile screen sizes.
- **Independent Controls:** Clear search, clear filters and clear input controls operate independently.

## 3. Understanding CIN and LLPIN

### Corporate Identity Number (CIN)

A CIN is a 21-character alphanumeric identifier assigned to an Indian company.

Its structure is:

| Position | Length | Description |
|---|---:|---|
| 1 | 1 | Listing status |
| 2–6 | 5 | Industry code |
| 7–8 | 2 | State code |
| 9–12 | 4 | Year of incorporation |
| 13–15 | 3 | Company type |
| 16–21 | 6 | Registration number |

Example:

`L17110MH1973PLC019786`

The application decodes the individual components using its corresponding code datasets.

### Limited Liability Partnership Identification Number (LLPIN)

An LLPIN follows the expected format:

`AAA-1234`

It consists of three uppercase letters, a hyphen and four digits.

The application checks this structure using pattern validation.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| API | Flask JSON API |
| Application Server | Gunicorn |
| Version Control | Git and GitHub |
| Deployment | Render |

The application uses a lightweight client-server architecture without requiring a database for its current functionality.

## 5. Application Architecture

The application follows a simple client-server architecture.

1. The user enters one or more CINs or LLPINs in the web interface.
2. JavaScript collects the identifiers and sends them to the Flask backend through the validation API.
3. Flask processes each identifier using the validation functions.
4. Valid CINs are passed to the decoding module to extract company information.
5. The backend returns the validation results as JSON.
6. JavaScript displays the results in the interface, where users can search, filter and navigate through them.

### Main API Endpoint

`POST /api/validate`

**Request format:**

```json
{
  "identifiers": [
    "L17110MH1973PLC019786",
    "AAA-1234"
  ]
}
```

The API returns a JSON response containing the input identifiers and their respective validation results. Decoded information is included for valid CINs.

## 6. Validation and Data Handling

The project uses separate modules for validation, decoding and reference datasets.

- `validator.py` handles CIN and LLPIN validation.
- `decoder.py` extracts information from valid CINs.
- `datasets/nic_codes.py` contains industry code reference data.
- `datasets/state_codes.py` contains state code mappings.

CIN validation checks the individual components, including listing status, industry code, state code, incorporation year, company type and registration number.

The incorporation year is checked against the application's configured range.

Invalid identifiers are reported with the corresponding validation errors.

**Scope and limitation:** This application performs structural and code-dataset-based validation. It does not connect to the Ministry of Corporate Affairs (MCA) database to verify whether a company or LLP officially exists or whether its records are currently active. A structurally valid identifier should therefore not be interpreted as an official MCA verification.

## 7. Project Structure

```text
cin-checker/
│
├── ai-chats/
│   └── AI conversation exports in Markdown format
│
├── datasets/
│   ├── __init__.py
│   ├── nic_codes.py
│   └── state_codes.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── templates/
│   └── index.html
│
├── tests/
│   ├── test_app.py
│   ├── test_decoder.py
│   └── test_validator.py
│
├── test_data/
│   ├── identifiers_500.csv
│   ├── identifiers_1000.csv
│   ├── identifiers_2000.csv
│   └── identifiers_5000.csv
│
├── app.py
├── validator.py
├── decoder.py
├── generate_test_datasets.py
├── run_batch_tests.py
├── run_concurrent_tests.py
├── requirements.txt
├── README.md
└── .gitignore
```

The repository also contains CSV reports generated during batch and concurrent performance testing.

## 8. Running the Application Locally

### Prerequisites

- Python 3.9 or later
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/Harshini-64-B/CIN-Checker.git
cd CIN-Checker
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start the application

```bash
python app.py
```

Open the following URL in your browser:

`http://127.0.0.1:5000/`

## 9. Testing

The project includes unit tests, API tests, batch testing and concurrent request testing.

### Unit and API Tests

Run the automated test suite using:

```bash
python -m unittest discover -s tests -v
```

The completed test suite contained 26 passing tests covering validation, decoding and API behaviour.

### Batch Testing

Batch testing was performed using datasets containing 500, 1000, 2000 and 5000 identifiers.

| Dataset size | Average response time | Errors |
|---:|---:|---:|
| 500 | 25.798 ms | 0 |
| 1000 | 33.110 ms | 0 |
| 2000 | 65.035 ms | 0 |
| 5000 | 157.398 ms | 0 |

### Concurrent Testing

Concurrent request testing was performed at concurrency levels of 1, 5, 10, 20, 25, 50, 75 and 100 requests.

Testing was repeated three times for each of the 500, 1000, 2000 and 5000 identifier datasets.

All completed test runs reported zero errors.

For the 5,000-identifier dataset, the average response times across three runs were:

| Concurrent requests | Average response time |
|---:|---:|
| 1 | 66.1 ms |
| 5 | 121.5 ms |
| 10 | 179.7 ms |
| 20 | 331.9 ms |
| 25 | 448.3 ms |
| 50 | 757.6 ms |
| 75 | 1,107.3 ms |
| 100 | 1,510.4 ms |

These are local testing measurements and may vary depending on the machine and deployment environment.

### Frontend Responsive Testing

The interface was tested at the following viewport sizes:

- 1920 × 1080
- 1366 × 900
- 1024 × 900
- 768 × 1024
- 425 × 850
- 375 × 812
- 320 × 700

The layout, input controls, filters, result cards and pagination were checked across these screen sizes.

## 10. Deployment

The application is deployed as a Python Web Service on Render.

**Live URL:** https://cin-checker-v4h7.onrender.com/

Deployment configuration:

| Setting | Value |
|---|---|
| Platform | Render |
| Runtime | Python 3 |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app` |
| Branch | `main` |

The application is hosted on Render's free instance. It may spin down after a period of inactivity, resulting in a delay when the first request is made after inactivity.

## 11. AI-Assisted Development

AI tools -- ChatGPT and Gemini -- were used throughout the development process, including project planning, implementation guidance, debugging, testing and documentation.

The development process involved reviewing AI-generated suggestions, checking implementation details, testing functionality and making corrections where necessary.

The complete AI conversation exports are maintained in the `ai-chats/` directory in Markdown format as part of the project repository.

---

**Repository:** https://github.com/Harshini-64-B/CIN-Checker

**Live Application:** https://cin-checker-v4h7.onrender.com/