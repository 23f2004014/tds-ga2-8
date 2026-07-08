from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()


class ExtractRequest(BaseModel):
    text: str


class ExtractResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


@app.post("/extract", response_model=ExtractResponse)
def extract(req: ExtractRequest):
    text = req.text.strip()

    if not text:
        return ExtractResponse(
            vendor="",
            amount=0.0,
            currency="",
            date=""
        )

    # Date: 2026-07-18 etc.
    date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    date = date_match.group(1) if date_match else ""

    # Currency: USD EUR GBP
    currency_match = re.search(r"\b(USD|EUR|GBP)\b", text, re.IGNORECASE)
    currency = currency_match.group(1).upper() if currency_match else ""

    # Amount: after Total / Amount / Due
    amount_match = re.search(
        r"(?:Total|Amount|Due|Total Due)[^\d]*([0-9]+(?:\.[0-9]+)?)",
        text,
        re.IGNORECASE,
    )

    if not amount_match:
        amount_match = re.search(r"\b([0-9]+(?:\.[0-9]+)?)\b", text)

    amount = float(amount_match.group(1)) if amount_match else 0.0

    # Vendor: first non-empty line
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    vendor = lines[0] if lines else ""

    return ExtractResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date,
    )