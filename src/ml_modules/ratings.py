from .common import (
    guess_file,
    mean,
    median,
    movie_info_map,
    read_csv,
    sorted_dict_by_key,
    sorted_dict_by_value,
    try_float,
    try_int,
    unix_year,
    validate_columns,
    variance,
)


class Ratings:
    """
    Analyzing data from ratings.csv
    """

    def __init__(self, path_to_the_file, movies_path=None):
        self.path = path_to_the_file
        ratings_data = read_csv(path_to_the_file)
        validate_columns(ratings_data, ["userId", "movieId", "rating", "timestamp"], "ratings.csv")
        self.movies_path = movies_path or guess_file(path_to_the_file, "movies.csv")
        self.movie_info = movie_info_map(self.movies_path)
        self.data = []
        for row in ratings_data:
            movie_id = try_int(row["movieId"])
            movie = self.movie_info.get(movie_id, {"title": "movieId " + str(movie_id), "genres": ""})
            combined = dict(row)
            combined["title"] = movie["title"]
            combined["genres"] = movie["genres"]
            self.data.append(combined)
        self.movies = self.Movies(self)
        self.users = self.Users(self)

    def _title(self, movie_id):
        movie = self.movie_info.get(movie_id)
        if movie:
            return movie["title"]
        return "movieId " + str(movie_id)

    def _ratings_by_movie(self):
        grouped = {}
        for row in self.data:
            movie_id = try_int(row["movieId"])
            grouped.setdefault(movie_id, []).append(try_float(row["rating"]))
        return grouped

    def _ratings_by_user(self):
        grouped = {}
        for row in self.data:
            user_id = try_int(row["userId"])
            grouped.setdefault(user_id, []).append(try_float(row["rating"]))
        return grouped

    class Movies:
        def __init__(self, parent):
            self.parent = parent

        def dist_by_year(self):
            ratings_by_year = {}
            for row in self.parent.data:
                year = unix_year(row["timestamp"])
                ratings_by_year[year] = ratings_by_year.get(year, 0) + 1
            return sorted_dict_by_key(ratings_by_year)

        def dist_by_rating(self):
            ratings_distribution = {}
            for row in self.parent.data:
                rating = try_float(row["rating"])
                ratings_distribution[rating] = ratings_distribution.get(rating, 0) + 1
            return sorted_dict_by_key(ratings_distribution)

        def top_by_num_of_ratings(self, n):
            top_movies = {}
            for movie_id, ratings in self.parent._ratings_by_movie().items():
                top_movies[self.parent._title(movie_id)] = len(ratings)
            return sorted_dict_by_value(top_movies, limit=try_int(n))

        def top_by_ratings(self, n, metric="average"):
            top_movies = {}
            for movie_id, ratings in self.parent._ratings_by_movie().items():
                value = median(ratings) if metric == "median" else mean(ratings)
                top_movies[self.parent._title(movie_id)] = round(value, 2)
            return sorted_dict_by_value(top_movies, limit=try_int(n))

        def top_controversial(self, n):
            top_movies = {}
            for movie_id, ratings in self.parent._ratings_by_movie().items():
                if len(ratings) > 1:
                    top_movies[self.parent._title(movie_id)] = round(variance(ratings), 2)
            return sorted_dict_by_value(top_movies, limit=try_int(n))

        def top_genres_by_rating(self, n):
            genres = {}
            for movie_id, movie_ratings in self.parent._ratings_by_movie().items():
                genre_line = self.parent.movie_info.get(movie_id, {}).get("genres", "")
                for genre in genre_line.split("|"):
                    if genre:
                        genres.setdefault(genre, []).extend(movie_ratings)
            result = {}
            for genre, values in genres.items():
                result[genre] = round(mean(values), 2)
            return sorted_dict_by_value(result, limit=try_int(n))

    class Users(Movies):
        """
        Анализ пользователей. Методы похожи на методы для фильмов,
        только группировка идет по userId.
        """

        def __init__(self, parent):
            super().__init__(parent)

        def dist_by_num_of_ratings(self):
            users = {}
            for user_id, ratings in self.parent._ratings_by_user().items():
                users[user_id] = len(ratings)
            return sorted_dict_by_value(users)

        def dist_by_rating(self, metric="average"):
            users = {}
            for user_id, ratings in self.parent._ratings_by_user().items():
                value = median(ratings) if metric == "median" else mean(ratings)
                users[user_id] = round(value, 2)
            return sorted_dict_by_value(users)

        def top_controversial(self, n):
            users = {}
            for user_id, ratings in self.parent._ratings_by_user().items():
                if len(ratings) > 1:
                    users[user_id] = round(variance(ratings), 2)
            return sorted_dict_by_value(users, limit=try_int(n))

        def strict_users(self, n):
            users = {}
            for user_id, ratings in self.parent._ratings_by_user().items():
                users[user_id] = round(mean(ratings), 2)
            items = sorted(users.items(), key=lambda item: (item[1], item[0]))
            return dict(items[:try_int(n)])
