"""Bill-splitting arithmetic. All money is in integer cents, so no float errors."""
from decimal import Decimal, InvalidOperation

MAX_PEOPLE = 100
MAX_TOTAL = Decimal("1000000000")


def parse(total, people):
    """Turn the two form strings into (cents, people). Raises ValueError."""
    try:
        amount = Decimal(total)
        count = int(people)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Enter a total and a whole number of people.")
    if not amount.is_finite() or not 0 < amount <= MAX_TOTAL:
        raise ValueError("Total must be more than 0 and at most 1,000,000,000.")
    if amount.as_tuple().exponent < -2:
        raise ValueError("Total can have at most 2 decimal places.")
    if not 1 <= count <= MAX_PEOPLE:
        raise ValueError(f"People must be from 1 to {MAX_PEOPLE}.")
    return int(amount * 100), count


def exact_shares(cents, people):
    """Original behaviour: shares add up to the total, differing by at most 1 cent."""
    base, extra = divmod(cents, people)
    return [base + 1] * extra + [base] * (people - extra)


def rounded_shares(cents, people):
    """New behaviour: everyone pays the same, rounded up to a whole unit."""
    per_person = -(-cents // (people * 100)) * 100  # integer ceiling
    return [per_person] * people
