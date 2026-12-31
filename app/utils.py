import datetime
import sys
import traceback


def format_time(raw_time):
    return f"00:{raw_time}"

def parse_game_time(time_str, am_pm):
    if time_str[1] == ":":
        time_str = f"0{time_str}"

    time_datetime = datetime.datetime.strptime(time_str, "%I:%M")

    if am_pm == "pm":
        time_datetime += datetime.timedelta(hours = 12)

    time_str_proper = datetime.datetime.strftime(time_datetime, "%H:%M")

    return time_str_proper

def parse_date(date_str, year):
    date = datetime.datetime.strptime(date_str, "%a, %b %d")
    date = date.strftime(f"{year}-%m-%d")
    print(f"Parsed date: {date_str} with year {year} to {date}")
    return date

def parse_duration(duration_str):
    hours_str, minutes_str = duration_str.split(":")
    hours = int(hours_str)
    minutes = int(minutes_str)

    # normalize in case minutes ever overflow 60 (e.g. summed durations)
    if minutes >= 60:
        hours += minutes // 60
        minutes = minutes % 60

    return f"{hours:02d}:{minutes:02d}:00"

# fromhttps://stackoverflow.com/questions/6086976/how-to-get-a-complete-exception-stack-trace-in-python
def format_exception(e):
    exception_list = traceback.format_stack()
    exception_list = exception_list[:-2]
    exception_list.extend(traceback.format_tb(sys.exc_info()[2]))
    exception_list.extend(traceback.format_exception_only(sys.exc_info()[0], sys.exc_info()[1]))

    exception_str = "Traceback (most recent call last):\n"
    exception_str += "".join(exception_list)
    # Removing the last \n
    exception_str = exception_str[:-1]

    return exception_str

def disable_foreign_key_checks(cursor):
    cursor.execute("SET FOREIGN_KEY_CHECKS=0;")

def enable_foreign_key_checks(cursor):
    cursor.execute("SET FOREIGN_KEY_CHECKS=1;")

def normalize_string(s):
    # strip leading/trailing whitespace and convert to lowercase
    s = s.strip().lower()

    # replace "-" with " "
    s = s.replace("-", " ")

    # replace all accented characters with their unaccented counterparts
    s = s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    s = s.replace("à", "a").replace("è", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    s = s.replace("ä", "a").replace("ë", "e").replace("ï", "i").replace("ö", "o").replace("ü", "u")
    s = s.replace("â", "a").replace("ê", "e").replace("î", "i").replace("ô", "o").replace("û", "u")
    s = s.replace("ã", "a").replace("õ", "o").replace("ñ", "n")

    return s

def convert_time_to_seconds(time_str):
    # convert a time string in the format "MM:SS" or "HH:MM:SS" to seconds
    time_parts = time_str.split(":")
    if len(time_parts) == 2:
        minutes, seconds = map(int, time_parts)
        return minutes * 60 + seconds
    elif len(time_parts) == 3:
        hours, minutes, seconds = map(int, time_parts)
        return hours * 3600 + minutes * 60 + seconds

def convert_seconds_to_hhmmss(seconds):
    # convert seconds to a time string in the format "HH:MM:SS"
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"