import datetime

class Quarter:
    """Calendar-year fiscal quarters."""
    def __init__(self, dt: datetime.date):
        m = dt.month
        self.number = 1 if m <= 3 else 2 if m <= 6 else 3 if m <= 9 else 4
        self.name = f"Q{self.number}"
        self.year_quarter = f"{dt.year} Q{self.number}"  # length 7 → fits CHAR(7)
    def __repr__(self): return f"<Quarter {self.year_quarter}>"
