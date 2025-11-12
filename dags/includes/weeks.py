import calendar
import datetime

class Weeks:
    def get_week_of_year(self, dt: datetime.date) -> int:
        """
        U.S. convention (Sunday = first day). Python %U returns week 00
        for days before the first Sunday; map that to 1 so weeks are 1..53.
        """
        week_u = int(dt.strftime('%U'))  # Sunday-first, week 00 before first Sunday
        return 1 if week_u == 0 else week_u

    def get_week_of_month(self, dt: datetime.date) -> int:
        """
        Week 1 is the first (even partial) week of the month.
        Sunday is the first day of the week.
        """
        calendar.setfirstweekday(6)  # Sunday
        cal = calendar.monthcalendar(dt.year, dt.month)
        return next(i for i, wk in enumerate(cal, 1) if dt.day in wk)
