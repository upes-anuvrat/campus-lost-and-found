# Campus Lost & Found Management System

A menu-driven Python application for recording lost and found items on campus and identifying possible matches.

## Features

- Submit lost-item and found-item reports
- Store records locally in CSV files
- Search reports by item name, category, description, or location
- Compare open lost and found reports using a transparent matching score
- Update report status: OPEN, MATCHED, CLAIMED, or RESOLVED
- View summaries by report type, status, and category

## Matching logic

The matching function awards 40 points for matching categories, 30 for matching locations, and 30 when descriptions share at least one meaningful keyword. Scores of 60 or more are displayed as possible matches. This is only a suggestion; ownership should be verified before returning an item.

## Tech stack

- Python 3 and its standard library
- CSV file storage
- unittest for matching-logic tests

No third-party packages are required.

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository: `git clone https://github.com/upes-anuvrat/campus-lost-and-found.git`
3. Enter the folder: `cd campus-lost-and-found`
4. Run: `python main.py`

The application creates the data directory and CSV headers when needed.

## Run tests

`python -m unittest discover -s tests -v`

## Data and privacy

CSV files are local application data. Do not commit real names, phone numbers, student IDs, or other personal contact details. Use fictional sample data for demonstrations. The repository includes header-only CSV templates.

## Scope

This is a command-line academic project. It does not include a web interface, online database, authentication, or automated identity verification.
