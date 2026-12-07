
from fastmcp import FastMCP
import os
import mysql.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# File paths
CATEGORIES_PATH = os.path.join(
    os.path.dirname(__file__), "categories.json"
)

# MySQL configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "expense_tracker")
}

# Initialize FastMCP
mcp = FastMCP("ExpenseTracker")


# Create a MySQL database connection
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


# Initialize database table
def init_db():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                date DATE NOT NULL,
                amount DECIMAL(10, 2) NOT NULL,
                category VARCHAR(100) NOT NULL,
                subcategory VARCHAR(100) DEFAULT '',
                note TEXT DEFAULT NULL
            )
        """)

        conn.commit()
        cursor.close()

    finally:
        conn.close()


# Initialize table when server starts
init_db()


# Tool 1: Add expense
@mcp.tool()
def add_expense(
    date: str,
    amount: float,
    category: str,
    subcategory: str = "",
    note: str = ""
):
    """Add a new expense entry to the database."""

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO expenses
            (date, amount, category, subcategory, note)
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (date, amount, category, subcategory, note)
        )

        expense_id = cursor.lastrowid
        conn.commit()

        return {
            "status": "ok",
            "id": expense_id
        }

    finally:
        cursor.close()
        conn.close()


# Tool 2: List expenses
@mcp.tool()
def list_expenses(start_date: str, end_date: str):
    """List expense entries within an inclusive date range."""

    conn = get_db_connection()

    try:
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                id,
                date,
                amount,
                category,
                subcategory,
                note
            FROM expenses
            WHERE date BETWEEN %s AND %s
            ORDER BY id ASC
        """

        cursor.execute(query, (start_date, end_date))

        results = cursor.fetchall()

        # Convert MySQL date and decimal values
        for row in results:
            row["date"] = row["date"].isoformat()
            row["amount"] = float(row["amount"])

        return results

    finally:
        cursor.close()
        conn.close()


# Tool 3: Summarize expenses
@mcp.tool()
def summarize(
    start_date: str,
    end_date: str,
    category: str = None
):
    """Summarize expenses by category within an inclusive date range."""

    conn = get_db_connection()

    try:
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                category,
                SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN %s AND %s
        """

        params = [start_date, end_date]

        if category:
            query += " AND category = %s"
            params.append(category)

        query += """
            GROUP BY category
            ORDER BY category ASC
        """

        cursor.execute(query, params)

        results = cursor.fetchall()

        for row in results:
            row["total_amount"] = float(row["total_amount"])

        return results

    finally:
        cursor.close()
        conn.close()


# Resource: Expense categories
@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    """Return available expense categories.

    Reads the file fresh each time so changes are reflected
    without restarting the MCP server.
    """

    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return f.read()


# Run MCP server
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
