import datetime
import calendar
from includes.quarter import Quarter
from includes.weeks import Weeks

def generate_dim_date():
    start_date = datetime.datetime(1980, 1, 1)
    end_date   = datetime.datetime(2008, 1, 1)
    d = datetime.timedelta(days=1)
    weeks_obj = Weeks()

    def _build_row(cdate: datetime.datetime, date_key: int) -> dict:
        year_int = cdate.year
        month_num = cdate.month
        day_num = cdate.day
        quarter = Quarter(datetime.datetime(year_int, month_num, day_num))
        last_day_of_month = calendar.monthrange(year_int, month_num)[1]
        dow_index = cdate.weekday()  # Mon=0..Sun=6

        return {
            'date_key': date_key,
            'date_value': cdate,  # keep as datetime (midnight)
            'date_short': f"{month_num:02d}/{day_num:02d}/{year_int}",
            'date_medium': f"{calendar.month_abbr[month_num]} {day_num}, {year_int}",
            'date_long': f"{calendar.month_name[month_num]} {day_num}, {year_int}",
            'date_full': f"{calendar.day_name[dow_index]}, {calendar.month_name[month_num]} {day_num}, {year_int}",
            'day_in_year': int(cdate.strftime('%j')),
            'day_in_month': day_num,
            'is_first_day_in_month': 'yes' if day_num == 1 else 'no',
            'is_last_day_in_month': 'yes' if day_num == last_day_of_month else 'no',
            'day_abbreviation': calendar.day_abbr[dow_index],
            'day_name': calendar.day_name[dow_index],
            'week_in_year': weeks_obj.get_week_of_year(cdate),
            'week_in_month': weeks_obj.get_week_of_month(cdate),
            # NOTE: match your DB's column names (capital D)
            'is_first_Day_in_week': 'yes' if calendar.day_abbr[dow_index] == 'Sun' else 'no',
            'is_last_Day_in_week':  'yes' if calendar.day_abbr[dow_index] == 'Sat' else 'no',
            'month_number': month_num,
            'month_abbreviation': calendar.month_abbr[month_num],
            'month_name': calendar.month_name[month_num],
            'year2': f"{year_int}"[2:],
            'year4': year_int,
            'quarter_name': quarter.name,             # e.g. 'Q1'
            'quarter_number': quarter.number,         # 1..4
            'year_quarter': quarter.year_quarter,     # e.g. '1980 Q1' per tutorial
            'year_month_number': f"{year_int}-{month_num:02d}",      # 'YYYY-MM'
            'year_month_abbreviation': f"{calendar.month_abbr[month_num]} {year_int}",  # 'Mon YYYY'
        }

    rows = []

    # -1 "unknown" row: date_value should be NULL, not a string
    unknown_row = _build_row(start_date, -1)
    unknown_row['date_value'] = datetime.datetime(1900, 1, 1)
    unknown_row['date_short'] = 'Unknown'
    unknown_row['date_medium'] = 'Unknown'
    unknown_row['date_long'] = 'Unknown'
    unknown_row['date_full'] = 'Unknown'
    rows.append(unknown_row)

    # Normal rows
    cdate = start_date
    date_key = 1
    while cdate < end_date:
        rows.append(_build_row(cdate, date_key))
        cdate += d
        date_key += 1

    # preserve insertion order for bulk_copy
    columns = list(rows[0].keys())
    values = [list(r.values()) for r in rows]
    return {'columns': columns, 'values': values}
