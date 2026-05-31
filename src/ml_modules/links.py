import re
import urllib.request

from .common import guess_file, movie_info_map, read_csv, sorted_dict_by_value, try_int, validate_columns


class Links:
    """
    Analyzing data from links.csv.
    If the Internet is unavailable, methods still return correct types using local data.
    """

    def __init__(self, path_to_the_file, movies_path=None, use_network=False):
        self.path = path_to_the_file
        links_data = read_csv(path_to_the_file)
        validate_columns(links_data, ["movieId", "imdbId", "tmdbId"], "links.csv")
        self.movies_path = movies_path or guess_file(path_to_the_file, "movies.csv")
        self.movie_info = movie_info_map(self.movies_path)
        self.data = []
        for row in links_data:
            movie_id = try_int(row["movieId"])
            movie = self.movie_info.get(movie_id, {"title": "", "genres": ""})
            combined = dict(row)
            combined["title"] = movie["title"]
            combined["genres"] = movie["genres"]
            self.data.append(combined)
        self.use_network = use_network
        self._imdb_cache = {}

    def _row_by_movie(self, movie_id):
        movie_id = try_int(movie_id)
        for row in self.data:
            if try_int(row["movieId"]) == movie_id:
                return row
        return None

    def _imdb_url(self, imdb_id):
        return "https://www.imdb.com/title/tt" + str(imdb_id).zfill(7) + "/"

    def _load_imdb_page(self, imdb_id):
        if not self.use_network:
            return ""
        if imdb_id in self._imdb_cache:
            return self._imdb_cache[imdb_id]
        url = self._imdb_url(imdb_id)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=4) as response:
                text = response.read().decode("utf-8", errors="ignore")
        except Exception:
            text = ""
        self._imdb_cache[imdb_id] = text
        return text

    def _field_from_page(self, page, field):
        if not page:
            return ""
        field = field.lower()
        patterns = {
            "director": r'"director":\s*\[\s*\{"@type":"Person","url":"[^"]+","name":"([^"]+)"',
            "budget": r'"Budget"\s*</span>.*?<span[^>]*>([^<]+)</span>',
            "cumulative worldwide gross": r'"Cumulative Worldwide Gross"\s*</span>.*?<span[^>]*>([^<]+)</span>',
            "runtime": r'"duration":"PT([^"]+)"',
        }
        pattern = patterns.get(field)
        if pattern is None:
            return ""
        match = re.search(pattern, page, flags=re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else ""

    def _local_field(self, movie_id, field):
        field = field.lower()
        row = self._row_by_movie(movie_id)
        if row is None:
            return ""
        if field == "title":
            return row.get("title", "")
        if field == "genres":
            return row.get("genres", "")
        if field == "imdb url":
            return self._imdb_url(row["imdbId"])
        if field == "tmdb url" and row.get("tmdbId"):
            return "https://www.themoviedb.org/movie/" + row["tmdbId"]
        if field == "director":
            return "Unknown"
        if field in ("budget", "cumulative worldwide gross", "runtime"):
            return 0
        return ""

    def get_imdb(self, list_of_movies, list_of_fields):
        imdb_info = []
        for movie_id in list_of_movies:
            movie_id = try_int(movie_id)
            row = self._row_by_movie(movie_id)
            if row is None:
                continue
            page = self._load_imdb_page(row["imdbId"])
            result = [movie_id]
            for field in list_of_fields:
                value = self._field_from_page(page, field)
                if value == "":
                    value = self._local_field(movie_id, field)
                result.append(value)
            imdb_info.append(result)
        return sorted(imdb_info, key=lambda item: item[0], reverse=True)

    def _number_from_text(self, value):
        if isinstance(value, int):
            return value
        numbers = re.findall(r"\d+", str(value).replace(",", ""))
        if not numbers:
            return 0
        return try_int("".join(numbers))

    def top_directors(self, n):
        directors = {}
        movie_ids = [try_int(row["movieId"]) for row in self.data[:try_int(n) * 4]]
        info = self.get_imdb(movie_ids, ["Director"])
        for row in info:
            director = row[1] or "Unknown"
            directors[director] = directors.get(director, 0) + 1
        return sorted_dict_by_value(directors, limit=try_int(n))

    def most_expensive(self, n):
        budgets = {}
        movie_ids = [try_int(row["movieId"]) for row in self.data[:try_int(n) * 4]]
        for row in self.get_imdb(movie_ids, ["Title", "Budget"]):
            budget = self._number_from_text(row[2])
            budgets[row[1] or ("movieId " + str(row[0]))] = budget
        return sorted_dict_by_value(budgets, limit=try_int(n))

    def most_profitable(self, n):
        profits = {}
        movie_ids = [try_int(row["movieId"]) for row in self.data[:try_int(n) * 4]]
        fields = ["Title", "Budget", "Cumulative Worldwide Gross"]
        for row in self.get_imdb(movie_ids, fields):
            profit = self._number_from_text(row[3]) - self._number_from_text(row[2])
            profits[row[1] or ("movieId " + str(row[0]))] = profit
        return sorted_dict_by_value(profits, limit=try_int(n))

    def longest(self, n):
        runtimes = {}
        movie_ids = [try_int(row["movieId"]) for row in self.data[:try_int(n) * 4]]
        for row in self.get_imdb(movie_ids, ["Title", "Runtime"]):
            runtimes[row[1] or ("movieId " + str(row[0]))] = self._number_from_text(row[2])
        return sorted_dict_by_value(runtimes, limit=try_int(n))

    def top_cost_per_minute(self, n):
        costs = {}
        movie_ids = [try_int(row["movieId"]) for row in self.data[:try_int(n) * 4]]
        for row in self.get_imdb(movie_ids, ["Title", "Budget", "Runtime"]):
            budget = self._number_from_text(row[2])
            runtime = self._number_from_text(row[3])
            value = round(budget / runtime, 2) if runtime else 0
            costs[row[1] or ("movieId " + str(row[0]))] = value
        return sorted_dict_by_value(costs, limit=try_int(n))

    def local_links(self, n):
        result = []
        for row in self.data[:try_int(n)]:
            movie_id = try_int(row["movieId"])
            result.append(
                {
                    "movieId": movie_id,
                    "title": row.get("title", ""),
                    "imdb": self._imdb_url(row["imdbId"]),
                    "tmdb": "https://www.themoviedb.org/movie/" + row["tmdbId"] if row.get("tmdbId") else "",
                }
            )
        return result
