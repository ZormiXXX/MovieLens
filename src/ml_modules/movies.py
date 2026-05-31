from .common import read_csv, sorted_dict_by_value, try_int, validate_columns, year_from_title


class Movies:
    """
    Analyzing data from movies.csv
    """

    def __init__(self, path_to_the_file):
        self.path = path_to_the_file
        self.data = read_csv(path_to_the_file)
        validate_columns(self.data, ["movieId", "title", "genres"], "movies.csv")

    def dist_by_release(self):
        release_years = {}
        for movie in self.data:
            year = year_from_title(movie["title"])
            if year is not None:
                release_years[year] = release_years.get(year, 0) + 1
        return sorted_dict_by_value(release_years)

    def dist_by_genres(self):
        genres = {}
        for movie in self.data:
            for genre in movie["genres"].split("|"):
                if genre:
                    genres[genre] = genres.get(genre, 0) + 1
        return sorted_dict_by_value(genres)

    def most_genres(self, n):
        movies = {}
        for movie in self.data:
            genres = movie["genres"].split("|")
            movies[movie["title"]] = len(genres)
        return sorted_dict_by_value(movies, limit=try_int(n))

    def titles(self, n=10):
        return [movie["title"] for movie in self.data[:try_int(n)]]

    def movies_by_genre(self, genre, n=10):
        genre = str(genre).lower()
        result = []
        for movie in self.data:
            movie_genres = [item.lower() for item in movie["genres"].split("|")]
            if genre in movie_genres:
                result.append(movie["title"])
        return sorted(result)[:try_int(n)]
