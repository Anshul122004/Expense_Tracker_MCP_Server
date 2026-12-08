# Expense Tracker MCP Server

A Python MCP server for recording and reviewing personal expenses stored in a MySQL-compatible database. It uses FastMCP over HTTP and creates the `expenses` table automatically when it starts.

## Features

- Add an expense with a date, amount, category, optional subcategory, and note.
- List expenses between two dates (both ends included).
- Summarize spending by category over a date range, optionally filtered to one category.
- Read the available category and subcategory names through the `expense://categories` resource.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- A reachable MySQL-compatible database and a user that can create and edit tables

## Setup

1. Install dependencies from the lockfile:

   ```powershell
   uv sync
   ```

2. Create a `.env` file in the project root with your database settings:

   ```dotenv
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your-database-password
   DB_NAME=expense_tracker
   PORT=8000
   ```

   `DB_PASSWORD` is required. The database named by `DB_NAME` must already exist; the server creates the `expenses` table when it starts. For a cloud database, set `DB_SSL_CA` to the CA certificate path. Relative paths are resolved from the project root. The repository includes `certs/isrgrootx1.pem` as a certificate file that may be used when appropriate for your provider.

## Run

From the project root:

```powershell
uv run python src/main.py
```

The HTTP server listens on `0.0.0.0` at the port in `PORT` (default `8000`). For local development, the server is reachable at `http://localhost:8000/mcp`.

## MCP tools

| Tool | Inputs | What it does |
| --- | --- | --- |
| `add_expense` | `date`, `amount`, `category`, optional `subcategory`, optional `note` | Saves an expense and returns its new database ID. Use an ISO date such as `2026-12-08`. |
| `list_expenses` | `start_date`, `end_date` | Returns matching expenses, inclusive of both dates, ordered by ID. |
| `summarize` | `start_date`, `end_date`, optional `category` | Returns total spending grouped by category for the inclusive date range. |

The `expense://categories` resource returns the category definitions from `src/categories.json` as JSON.

## Data

The server creates an `expenses` table with these fields:

- `id`: auto-incrementing integer ID
- `date`: expense date
- `amount`: decimal amount
- `category`: category name
- `subcategory`: optional subcategory (empty by default)
- `note`: optional free-text note

Categories are provided in `src/categories.json`. The server stores the category strings supplied to `add_expense`; it does not enforce that they match this file.

## Configuration reference

| Variable | Default | Description |
| --- | --- | --- |
| `DB_HOST` | `localhost` | Database host. |
| `DB_PORT` | `3306` | Database port. |
| `DB_USER` | `root` | Database user. |
| `DB_PASSWORD` | *(required)* | Database password. |
| `DB_NAME` | `expense_tracker` | Existing database/schema to use. |
| `DB_SSL_CA` | *(unset)* | CA certificate path; required when `DB_HOST` is not `localhost`. Enables certificate and identity verification. |
| `PORT` | `8000` | HTTP server port. |

`DB_SSL_CA` can be an absolute path or a path relative to the project root. Keep real credentials in `.env`; that file is ignored by Git.
