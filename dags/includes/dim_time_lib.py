def generate_dim_time():
    """
    Generates a time dimension table covering every second of the day.
    Columns:
      time_key   - surrogate key (integer)
      time_value - string in hh:mm:ss format
      hours24    - hour in 24-hour format
      hours12    - hour in 12-hour format
      minutes    - minute (0–59)
      seconds    - second (0–59)
      am_pm      - 'am' or 'pm'
    """
    columns = ['time_key', 'time_value', 'hours24', 'hours12', 'minutes', 'seconds', 'am_pm']
    values = []
    time_key = 1

    for h in range(0, 24):       # hours 0–23
        for m in range(0, 60):   # minutes 0–59
            for s in range(0, 60):  # seconds 0–59
                record = [
                    time_key,
                    f"{h:02}:{m:02}:{s:02}",   # time_value
                    h,                          # hours24
                    12 if h % 12 == 0 else h % 12,  # hours12
                    m,
                    s,
                    'am' if h < 12 else 'pm'    # am_pm
                ]
                values.append(record)
                time_key += 1

    return {'columns': columns, 'values': values}


# Example usage
if __name__ == "__main__":
    all_times = generate_dim_time()
    print(all_times['columns'])
    print(all_times['values'][-5])   # show last few rows
    print(f"Total rows generated: {len(all_times['values'])}")
