from datetime import date

SINGLE_THRESHOLD = 38500
SINGLE_THRESHOLD_2027 = 42000
SINGLE_THRESHOLD_CHANGE_DATE = date(2027, 1, 1)
COUPLE_THRESHOLD = 62000
DEPENDENT_ALLOWANCE = 6500


def get_income_threshold(household_type: str, dependents: int, application_date: date) -> int:
    if dependents < 0:
        raise ValueError("dependents cannot be negative")
    if household_type == "single":
        if application_date >= SINGLE_THRESHOLD_CHANGE_DATE:
            base = SINGLE_THRESHOLD_2027
        else:
            base = SINGLE_THRESHOLD
    elif household_type == "couple":
        base = COUPLE_THRESHOLD
    else:
        raise ValueError(f"Unknown household_type: {household_type}")
    return base + (dependents * DEPENDENT_ALLOWANCE)


def evaluate_eligibility(
    annual_income: float,
    household_type: str,
    dependents: int = 0,
    application_date: date | None = None,
) -> dict:
    app_date = application_date or date.today()
    threshold = get_income_threshold(household_type, dependents, app_date)
    eligible = annual_income <= threshold
    return {
        "eligible": eligible,
        "threshold": threshold,
        "annual_income": annual_income,
        "margin": threshold - annual_income,
        "reason": "Income within threshold" if eligible else "Income exceeds threshold",
    }
