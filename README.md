
# ShelfSpace – Library Lending Service

A Python-based library lending service built as part of the SkillMe Remote SDE Internship.

## Features

- Book, Copy and Loan data models using dataclasses.
- In-memory repositories using Python dictionaries.
- Book checkout with a 14-day due date.
- Book return and availability management.
- Custom exceptions for unavailable copies and missing loans.
- Unit testing using pytest.

## Project Structure

```text
ShelfSpace/
├── models.py
├── store.py
├── library_service.py
├── tests/
│   └── test_library.py
└── README.md
```

## Requirements

- Python 3.14
- pytest

## Installation

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install pytest:

```bash
python -m pip install pytest
```

## Run Tests

```bash
python -m pytest -v
```

## Author

D. Vijay Guru Reddy
