import pandas as pd
import json
import http.client

PURCHASE_CSV = "purchase_data.csv"
SALE_CSV = "sales_data.csv"


def load_dataset():
    df1 = pd.read_csv(PURCHASE_CSV).fillna("")
    df2 = pd.read_csv(SALE_CSV).fillna("")
    return pd.concat([df1, df2], ignore_index=True)


def chatbot_response(user_message: str) -> str:
    """
    AI-ONLY (Mistral) ecommerce analytics chatbot
    Handles NON-DATE attributes only
    """

    df = load_dataset()

    records = []
    for _, r in df.iterrows():
        records.append(
            f"Transaction ID: {r['transaction_id']}, "
            f"Item ID: {r['item_id']}, "
            f"Customer: {r['customer_name']}, "
            f"Type: {r['transaction_type']}, "
            f"Quantity: {r['quantity']} (number), "
            f"Amount: {r['amount']} (number)"
        )

    dataset_text = "\n".join(records)

    prompt = f"""
You are an ecommerce analytics assistant.

You are given transaction records.
for date use the date_model import statement
Each record has:
- Transaction ID
- Item ID
- Customer
- Type (sale or purchase)
- Quantity (number)
- Amount (number)

TRANSACTION RECORDS:
{dataset_text}

USER QUESTION:
{user_message}

TASK:
- Select ONLY records that match the question
- Match using:
  - sale or purchase
  - customer name
  - item id
  - transaction id
  - quantity comparisons (>, <, >=, <=)
  - amount comparisons (>, <, >=, <=)
- Ignore dates completely

OUTPUT RULES:
- If records match, output each as:
  • Transaction ID - Item ID - Customer - Type - Qty X - Amount
- If no match, output exactly:
No matching data found
- Do NOT explain
- Do NOT add extra text
"""

    conn = http.client.HTTPConnection("localhost", 11434, timeout=120)

    payload = json.dumps({
        "model": "mistral",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "top_p": 1
        }
    })

    conn.request(
        "POST",
        "/api/generate",
        payload,
        {"Content-Type": "application/json"}
    )

    response = conn.getresponse()
    result = json.loads(response.read().decode("utf-8"))

    return result.get("response", "").strip()
