from flask import Flask, render_template, request
import sqlite3, subprocess, re
from datetime import date, timedelta
from dateutil import parser

app = Flask(__name__)
DB = "ecommerce.db"

SQL_CACHE = {}
history = []

def normalize_dates_in_question(question):
    text = question
    today = date.today()

    # yesterday
    text = re.sub(
        r"\byesterday\b",
        (today - timedelta(days=1)).strftime("%Y-%m-%d"),
        text, flags=re.I
    )

    # last week
    text = re.sub(
        r"\blast week\b",
        f"{today - timedelta(days=7)} to {today}",
        text, flags=re.I
    )

    # last N weeks
    def repl_last_n(m):
        n = int(m.group(1))
        return f"{today - timedelta(days=7*n)} to {today}"
    text = re.sub(r"last\s+(\d+)\s+weeks?", repl_last_n, text, flags=re.I)

    # numeric dates
    for m in re.finditer(r"\b\d{1,4}[./-]\d{1,2}[./-]\d{1,4}\b", text):
        raw = m.group()
        try:
            d = parser.parse(raw, dayfirst=True)
            if d.year < 100:
                d = d.replace(year=2000 + d.year)
            text = text.replace(raw, d.strftime("%Y-%m-%d"))
        except:
            pass

    # month + ordinal + year (jan 2nd 25)
    for m in re.finditer(
        r"\b("
        r"jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|"
        r"january|february|march|april|may|june|july|august|"
        r"september|october|november|december"
        r")\s+\d{1,2}(st|nd|rd|th)\s+\d{2,4}\b",
        text, flags=re.I
    ):
        raw = m.group()
        try:
            year = raw.split()[-1]
            if len(year) == 2:
                raw = raw.replace(year, "20" + year)
            d = parser.parse(raw, fuzzy=True)
            text = text.replace(m.group(), d.strftime("%Y-%m-%d"))
        except:
            pass

    # month + day (+ year)
    for m in re.finditer(
        r"\b("
        r"jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|"
        r"january|february|march|april|may|june|july|august|"
        r"september|october|november|december"
        r")\s+\d{1,2}(\s+\d{2,4})?\b",
        text, flags=re.I
    ):
        raw = m.group()
        try:
            if not re.search(r"\d{4}", raw):
                raw += " 2025"
            d = parser.parse(raw, fuzzy=True)
            text = text.replace(m.group(), d.strftime("%Y-%m-%d"))
        except:
            pass

    return text

def detect_txn_type(q):
    q = q.lower()
    if "purchase" in q or "purchased" in q or "bought" in q:
        return "purchase"
    if "sale" in q or "sold" in q:
        return "sale"
    return None


def ask_ai_sql(question):
    prompt = f"""
Generate ONE SQLite SELECT query.

Table: transactions
Columns:
transaction_id, item_id, customer_name, transaction_type, date, quantity, amount

Rules:
- ONE SELECT only
- No explanation
- No markdown
- Use TEXT date comparison (no date())
- Case-insensitive using LOWER()

Question:
{question}
"""
    result = subprocess.run(
        ["ollama", "run", "mistral"],
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore"
    )

    txt = re.sub(r"```sql|```", "", result.stdout, flags=re.I)
    m = re.search(r"(select[\s\S]*?;)", txt, re.I)
    return m.group(1) if m else txt.strip()

def inject_missing_conditions(sql, question):
    q = question.lower()
    conditions = []

    m = re.search(r"\bitm\d+\b", q)
    if m:
        conditions.append(f"LOWER(item_id)='{m.group()}'")

    m = re.search(r"quantity\s+(greater|more|above)\s+than\s+(\d+)", q)
    if m:
        conditions.append(f"quantity > {m.group(2)}")

    m = re.search(r"amount\s+(greater|more|above)\s+than\s+(\d+)", q)
    if m:
        conditions.append(f"amount > {m.group(2)}")

    if not conditions:
        return sql

    if "where" in sql.lower():
        return re.sub(
            r"where",
            "WHERE " + " AND ".join(conditions) + " AND ",
            sql, count=1, flags=re.I
        )
    else:
        return sql + " WHERE " + " AND ".join(conditions)

def run_sql(sql):
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows] if rows else [{"result": "No data"}]
    except Exception as e:
        return [{"result": f"SQL error: {e}"}]
@app.route("/", methods=["GET","POST"])
def index():
    results = []

    if request.method == "POST":
        q = request.form.get("question","").strip()
        q = normalize_dates_in_question(q)

        history.insert(0, q)
        history[:] = history[:20]

        if q in SQL_CACHE:
            sql = SQL_CACHE[q]
        else:
            sql = ask_ai_sql(q)

            txn = detect_txn_type(q)
            if txn and "transaction_type" not in sql.lower():
                if "where" in sql.lower():
                    sql = re.sub(
                        r"where",
                        f"WHERE LOWER(transaction_type)='{txn}' AND ",
                        sql, count=1, flags=re.I
                    )
                else:
                    sql += f" WHERE LOWER(transaction_type)='{txn}'"

            sql = inject_missing_conditions(sql, q)
            SQL_CACHE[q] = sql

        results = run_sql(sql)

        if len(results)==1 and "result" in results[0]:
            results = [{"result": results[0]["result"]}]

    return render_template("index.html", results=results, history=history)

if __name__ == "__main__":
    app.run(debug=True)
