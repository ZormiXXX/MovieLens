import datetime
import os
import re


DATA_LIMIT = 1000


def split_csv_line(line):
    result = []
    value = ""
    in_quotes = False
    i = 0
    while i < len(line):
        char = line[i]
        if char == '"':
            if in_quotes and i + 1 < len(line) and line[i + 1] == '"':
                value += '"'
                i += 1
            else:
                in_quotes = not in_quotes
        elif char == "," and not in_quotes:
            result.append(value)
            value = ""
        else:
            value += char
        i += 1
    result.append(value)
    return result


def read_csv(path_to_the_file, limit=DATA_LIMIT):
    rows = []
    with open(path_to_the_file, "r", encoding="utf-8") as file:
        header = split_csv_line(file.readline().strip())
        for line_number, line in enumerate(file):
            if line_number >= limit:
                break
            values = split_csv_line(line.rstrip("\n"))
            row = {}
            for index, name in enumerate(header):
                row[name] = values[index] if index < len(values) else ""
            rows.append(row)
    return rows


def validate_columns(rows, required_columns, filename):
    if not rows:
        return
    missing = [column for column in required_columns if column not in rows[0]]
    if missing:
        raise ValueError(filename + " has wrong structure. Missing columns: " + ", ".join(missing))


def try_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def try_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def unix_year(timestamp):
    return datetime.datetime.utcfromtimestamp(try_int(timestamp)).year


def sorted_dict_by_value(data, reverse=True, limit=None):
    items = sorted(data.items(), key=lambda item: (-item[1], item[0]) if reverse else (item[1], item[0]))
    if limit is not None:
        items = items[:limit]
    return dict(items)


def sorted_dict_by_key(data):
    return dict(sorted(data.items(), key=lambda item: item[0]))


def mean(values):
    if not values:
        return 0
    return sum(values) / len(values)


def median(values):
    if not values:
        return 0
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def variance(values):
    if not values:
        return 0
    avg = mean(values)
    return sum((value - avg) ** 2 for value in values) / len(values)


def year_from_title(title):
    matches = re.findall(r"\((\d{4})\)", title)
    if matches:
        return int(matches[-1])
    return None


def guess_file(path_to_the_file, filename):
    folder = os.path.dirname(os.path.abspath(path_to_the_file))
    candidate = os.path.join(folder, filename)
    if os.path.exists(candidate):
        return candidate
    parent_candidate = os.path.join(os.path.dirname(folder), "ml-latest-small", filename)
    if os.path.exists(parent_candidate):
        return parent_candidate
    return candidate


def movie_title_map(movies_path):
    titles = {}
    if not os.path.exists(movies_path):
        return titles
    for row in read_csv(movies_path):
        titles[try_int(row.get("movieId"))] = row.get("title", "")
    return titles


def movie_genre_map(movies_path):
    genres = {}
    if not os.path.exists(movies_path):
        return genres
    for row in read_csv(movies_path):
        genres[try_int(row.get("movieId"))] = row.get("genres", "")
    return genres


def movie_info_map(movies_path):
    movies = {}
    if not os.path.exists(movies_path):
        return movies
    rows = read_csv(movies_path)
    validate_columns(rows, ["movieId", "title", "genres"], "movies.csv")
    for row in rows:
        movies[try_int(row.get("movieId"))] = {
            "title": row.get("title", ""),
            "genres": row.get("genres", ""),
        }
    return movies
