import os

from ml_modules import Links, Movies, Ratings, Tags


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "ml-latest-small")


def data_path(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(
            "Не нашел файл данных "
            + filename
            + ". CSV-файлы MovieLens должны лежать в папке src/ml-latest-small/ml-latest-small."
        )
    return path


def invalid_files_demo():
    checks = {
        "Movies with ratings.csv": (Movies, (data_path("ratings.csv"),)),
        "Tags with movies.csv": (Tags, (data_path("movies.csv"),)),
        "Ratings with movies.csv": (Ratings, (data_path("movies.csv"), data_path("movies.csv"))),
        "Links with movies.csv": (Links, (data_path("movies.csv"), data_path("movies.csv"))),
    }
    result = {}
    for name, check in checks.items():
        class_name = check[0]
        arguments = check[1]
        try:
            class_name(*arguments)
            result[name] = "error was not raised"
        except ValueError as error:
            result[name] = str(error)
    return result


class Tests:
    """
    Небольшие pytest-тесты. Я держу их рядом с проектом,
    чтобы было проще запустить и проверить модуль.
    """

    @staticmethod
    def is_sorted_desc(values):
        return list(values) == sorted(values, reverse=True)

    @staticmethod
    def is_sorted_asc(values):
        return list(values) == sorted(values)

    def setup_method(self):
        self.movies = Movies(data_path("movies.csv"))
        self.ratings = Ratings(data_path("ratings.csv"), data_path("movies.csv"))
        self.tags = Tags(data_path("tags.csv"))
        self.links = Links(data_path("links.csv"), data_path("movies.csv"))

    def test_movies_methods(self):
        by_release = self.movies.dist_by_release()
        by_genres = self.movies.dist_by_genres()
        most_genres = self.movies.most_genres(5)
        by_genre = self.movies.movies_by_genre("Comedy", 5)
        assert isinstance(by_release, dict)
        assert isinstance(by_genres, dict)
        assert isinstance(most_genres, dict)
        assert isinstance(by_genre, list)
        assert self.is_sorted_desc(by_release.values())
        assert self.is_sorted_desc(by_genres.values())
        assert self.is_sorted_desc(most_genres.values())
        assert by_genre == sorted(by_genre)

    def test_tags_methods(self):
        most_words = self.tags.most_words(5)
        longest = self.tags.longest(5)
        both = self.tags.most_words_and_longest(5)
        popular = self.tags.most_popular(5)
        tags_with = self.tags.tags_with("fun")
        average_words = self.tags.average_words()
        assert isinstance(most_words, dict)
        assert isinstance(longest, list)
        assert isinstance(both, list)
        assert isinstance(popular, dict)
        assert isinstance(tags_with, list)
        assert isinstance(average_words, float)
        assert self.is_sorted_desc(most_words.values())
        assert longest == sorted(longest, key=lambda tag: (-len(tag), tag))
        assert both == sorted(both)
        assert self.is_sorted_desc(popular.values())
        assert tags_with == sorted(tags_with)

    def test_ratings_movies_methods(self):
        by_year = self.ratings.movies.dist_by_year()
        by_rating = self.ratings.movies.dist_by_rating()
        by_count = self.ratings.movies.top_by_num_of_ratings(5)
        by_average = self.ratings.movies.top_by_ratings(5)
        controversial = self.ratings.movies.top_controversial(5)
        top_genres = self.ratings.movies.top_genres_by_rating(5)
        assert isinstance(by_year, dict)
        assert isinstance(by_rating, dict)
        assert isinstance(by_count, dict)
        assert isinstance(by_average, dict)
        assert isinstance(controversial, dict)
        assert isinstance(top_genres, dict)
        assert self.is_sorted_asc(by_year.keys())
        assert self.is_sorted_asc(by_rating.keys())
        assert self.is_sorted_desc(by_count.values())
        assert self.is_sorted_desc(by_average.values())
        assert self.is_sorted_desc(controversial.values())
        assert self.is_sorted_desc(top_genres.values())

    def test_ratings_users_methods(self):
        by_count = self.ratings.users.dist_by_num_of_ratings()
        by_rating = self.ratings.users.dist_by_rating()
        controversial = self.ratings.users.top_controversial(5)
        strict_users = self.ratings.users.strict_users(5)
        assert isinstance(by_count, dict)
        assert isinstance(by_rating, dict)
        assert isinstance(controversial, dict)
        assert isinstance(strict_users, dict)
        assert self.is_sorted_desc(by_count.values())
        assert self.is_sorted_desc(by_rating.values())
        assert self.is_sorted_desc(controversial.values())
        assert list(strict_users.values()) == sorted(strict_users.values())

    def test_links_methods(self):
        imdb = self.links.get_imdb([1, 2], ["Title", "IMDb URL", "TMDb URL"])
        directors = self.links.top_directors(3)
        expensive = self.links.most_expensive(3)
        profitable = self.links.most_profitable(3)
        longest = self.links.longest(3)
        costs = self.links.top_cost_per_minute(3)
        local_links = self.links.local_links(3)
        assert isinstance(imdb, list)
        assert isinstance(directors, dict)
        assert isinstance(expensive, dict)
        assert isinstance(profitable, dict)
        assert isinstance(longest, dict)
        assert isinstance(costs, dict)
        assert isinstance(local_links, list)
        assert imdb == sorted(imdb, key=lambda item: item[0], reverse=True)
        assert self.is_sorted_desc(directors.values())
        assert self.is_sorted_desc(expensive.values())
        assert self.is_sorted_desc(profitable.values())
        assert self.is_sorted_desc(longest.values())
        assert self.is_sorted_desc(costs.values())


if __name__ == "__main__":
    movies = Movies(data_path("movies.csv"))
    ratings = Ratings(data_path("ratings.csv"), data_path("movies.csv"))
    tags = Tags(data_path("tags.csv"))
    print("Top genres:", movies.dist_by_genres())
    print("Ratings by year:", ratings.movies.dist_by_year())
    print("Popular tags:", tags.most_popular(5))
