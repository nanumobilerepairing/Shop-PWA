from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable, Tuple

TWO_PLACES = Decimal("0.01")


def to_money(value: Decimal | int | str | None) -> Decimal:
    """Convert numeric input safely into quantized Decimal(0.01) without floats."""
    if value is None:
        return Decimal("0.00")
    if isinstance(value, float):
        value = str(value)
    return Decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def compute_repair_financials(
    agreed_amount: Decimal | None,
    estimated_amount: Decimal | None,
    transactions: Iterable[Tuple[str, Decimal]],
) -> dict:
    """
    Compute Net Paid, Balance Due, and Payment Status from valid ledger transactions.

    T = Agreed Repair Amount (or estimated_amount if agreed_amount is not yet finalized)
    P = Total Valid Payment Receipts
    R = Total Valid Refunds
    Net Paid = P - R
    Balance Due = T - (P - R)
    """
    target_amount = to_money(agreed_amount if agreed_amount is not None else (estimated_amount or Decimal("0.00")))
    receipts = Decimal("0.00")
    refunds = Decimal("0.00")

    for tx_type, amount in transactions:
        amt = to_money(amount)
        if tx_type == "receipt":
            receipts += amt
        elif tx_type == "refund":
            refunds += amt

    receipts = to_money(receipts)
    refunds = to_money(refunds)
    net_paid = to_money(receipts - refunds)
    balance_due = to_money(target_amount - net_paid)

    if balance_due < Decimal("0.00"):
        payment_status = "overpaid"
    elif target_amount > Decimal("0.00") and net_paid == target_amount:
        payment_status = "paid"
    elif net_paid > Decimal("0.00"):
        payment_status = "partially_paid"
    else:
        payment_status = "unpaid"

    return {
        "target_amount": target_amount,
        "total_receipts": receipts,
        "total_refunds": refunds,
        "net_paid": net_paid,
        "balance_due": balance_due,
        "payment_status": payment_status,
    }


def format_inr(amount: Decimal | int | str | None) -> str:
    """Format monetary value in INR with two decimal places."""
    val = to_money(amount)
    return f"INR {val:,.2f}"
