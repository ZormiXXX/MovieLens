from pathlib import Path

import pytest

from movielens_analysis import Links, Movies, Ratings, Tags, invalid_files_demo


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "src" / "ml-latest-small"


@pytest.fixture
def movies():
    return Movies(DATA_DIR / "movies.csv")


@pytest.fixture
def ratings():
    return Ratings(DATA_DIR / "ratings.csv", DATA_DIR / "movies.csv")


@pytest.fixture
def tags():
    return Tags(DATA_DIR / "tags.csv")


@pytest.fixture
def links(monkeypatch):
    links_object = Links(DATA_DIR / "links.csv", DATA_DIR / "movies.csv")
    monkeypatch.setattr(links_object, "_load_imdb_page", lambda imdb_id: "")
    return links_object


def is_sorted_desc(values):
    values = list(values)
    return values == sorted(values, reverse=True)


def is_sorted_asc(values):
    values = list(values)
    return values == sorted(values)


def test_movies_dist_by_release(movies):
    result = movies.dist_by_release()
    assert isinstance(result, dict)
    assert all(isinstance(year, int) for year in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_movies_constructor_checks_wrong_file():
    with pytest.raises(ValueError):
        Movies(DATA_DIR / "ratings.csv")


def test_movies_dist_by_genres(movies):
    result = movies.dist_by_genres()
    assert isinstance(result, dict)
    assert all(isinstance(genre, str) for genre in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())
    assert "Drama" in result


def test_movies_most_genres(movies):
    result = movies.most_genres(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_movies_titles_bonus(movies):
    result = movies.titles(5)
    assert isinstance(result, list)
    assert len(result) == 5
    assert all(isinstance(title, str) for title in result)


def test_movies_by_genre_bonus(movies):
    result = movies.movies_by_genre("Comedy", 10)
    assert isinstance(result, list)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert result == sorted(result)


def test_tags_most_words(tags):
    result = tags.most_words(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(tag, str) for tag in result)
    assert all(isinstance(words, int) for words in result.values())
    assert is_sorted_desc(result.values())


def test_tags_constructor_checks_wrong_file():
    with pytest.raises(ValueError):
        Tags(DATA_DIR / "movies.csv")


def test_tags_longest(tags):
    result = tags.longest(10)
    assert isinstance(result, list)
    assert len(result) <= 10
    assert all(isinstance(tag, str) for tag in result)
    assert result == sorted(result, key=lambda tag: (-len(tag), tag))


def test_tags_most_words_and_longest(tags):
    result = tags.most_words_and_longest(10)
    assert isinstance(result, list)
    assert all(isinstance(tag, str) for tag in result)
    assert result == sorted(result)
    assert set(result) <= set(tags.most_words(10))
    assert set(result) <= set(tags.longest(10))


def test_tags_most_popular(tags):
    result = tags.most_popular(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(tag, str) for tag in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_tags_with(tags):
    result = tags.tags_with("fun")
    assert isinstance(result, list)
    assert all(isinstance(tag, str) for tag in result)
    assert all("fun" in tag.lower() for tag in result)
    assert result == sorted(result)


def test_tags_average_words_bonus(tags):
    result = tags.average_words()
    assert isinstance(result, float)
    assert result > 0


def test_ratings_movies_dist_by_year(ratings):
    result = ratings.movies.dist_by_year()
    assert isinstance(result, dict)
    assert all(isinstance(year, int) for year in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_asc(result.keys())


def test_ratings_constructor_merges_movies_data(ratings):
    first_row = ratings.data[0]
    assert "title" in first_row
    assert "genres" in first_row
    assert first_row["title"] == "Toy Story (1995)"


def test_ratings_constructor_checks_wrong_file():
    with pytest.raises(ValueError):
        Ratings(DATA_DIR / "movies.csv", DATA_DIR / "movies.csv")


def test_ratings_movies_dist_by_rating(ratings):
    result = ratings.movies.dist_by_rating()
    assert isinstance(result, dict)
    assert all(isinstance(rating, float) for rating in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_asc(result.keys())


def test_ratings_movies_top_by_num_of_ratings(ratings):
    result = ratings.movies.top_by_num_of_ratings(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_movies_top_by_average_rating(ratings):
    result = ratings.movies.top_by_ratings(10, "average")
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_movies_top_by_median_rating(ratings):
    result = ratings.movies.top_by_ratings(10, "median")
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_movies_top_controversial(ratings):
    result = ratings.movies.top_controversial(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_movies_top_genres_by_rating_bonus(ratings):
    result = ratings.movies.top_genres_by_rating(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(genre, str) for genre in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_users_dist_by_num_of_ratings(ratings):
    result = ratings.users.dist_by_num_of_ratings()
    assert isinstance(result, dict)
    assert all(isinstance(user_id, int) for user_id in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_users_inherits_from_movies(ratings):
    assert isinstance(ratings.users, ratings.Movies)


def test_ratings_users_dist_by_rating(ratings):
    result = ratings.users.dist_by_rating("average")
    assert isinstance(result, dict)
    assert all(isinstance(user_id, int) for user_id in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_users_dist_by_median_rating(ratings):
    result = ratings.users.dist_by_rating("median")
    assert isinstance(result, dict)
    assert all(isinstance(user_id, int) for user_id in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_users_top_controversial(ratings):
    result = ratings.users.top_controversial(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(user_id, int) for user_id in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_desc(result.values())


def test_ratings_users_strict_users_bonus(ratings):
    result = ratings.users.strict_users(10)
    assert isinstance(result, dict)
    assert len(result) <= 10
    assert all(isinstance(user_id, int) for user_id in result)
    assert all(isinstance(score, float) for score in result.values())
    assert is_sorted_asc(result.values())


def test_links_get_imdb(links):
    result = links.get_imdb([1, 2, 3], ["Title", "IMDb URL", "TMDb URL"])
    assert isinstance(result, list)
    assert len(result) == 3
    assert result == sorted(result, key=lambda item: item[0], reverse=True)
    assert all(isinstance(row[0], int) for row in result)
    assert all(isinstance(row[1], str) for row in result)
    assert all(row[2].startswith("https://www.imdb.com/title/tt") for row in result)


def test_links_constructor_merges_movies_data(links):
    first_row = links.data[0]
    assert "title" in first_row
    assert "genres" in first_row
    assert first_row["title"] == "Toy Story (1995)"


def test_links_constructor_checks_wrong_file():
    with pytest.raises(ValueError):
        Links(DATA_DIR / "movies.csv", DATA_DIR / "movies.csv")


def test_links_http_errors_are_handled(monkeypatch):
    links_object = Links(DATA_DIR / "links.csv", DATA_DIR / "movies.csv", use_network=True)

    def broken_urlopen(request, timeout=4):
        raise OSError("network is down")

    monkeypatch.setattr("urllib.request.urlopen", broken_urlopen)
    result = links_object.get_imdb([1], ["Title", "Director"])
    assert result == [[1, "Toy Story (1995)", "Unknown"]]


def test_invalid_files_demo_returns_handled_errors():
    result = invalid_files_demo()
    assert isinstance(result, dict)
    assert all("wrong structure" in message for message in result.values())


def test_links_top_directors(links):
    result = links.top_directors(5)
    assert isinstance(result, dict)
    assert len(result) <= 5
    assert all(isinstance(director, str) for director in result)
    assert all(isinstance(count, int) for count in result.values())
    assert is_sorted_desc(result.values())


def test_links_most_expensive(links):
    result = links.most_expensive(5)
    assert isinstance(result, dict)
    assert len(result) <= 5
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(budget, int) for budget in result.values())
    assert is_sorted_desc(result.values())


def test_links_most_profitable(links):
    result = links.most_profitable(5)
    assert isinstance(result, dict)
    assert len(result) <= 5
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(profit, int) for profit in result.values())
    assert is_sorted_desc(result.values())


def test_links_longest(links):
    result = links.longest(5)
    assert isinstance(result, dict)
    assert len(result) <= 5
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(runtime, int) for runtime in result.values())
    assert is_sorted_desc(result.values())


def test_links_top_cost_per_minute(links):
    result = links.top_cost_per_minute(5)
    assert isinstance(result, dict)
    assert len(result) <= 5
    assert all(isinstance(title, str) for title in result)
    assert all(isinstance(cost, (int, float)) for cost in result.values())
    assert is_sorted_desc(result.values())


def test_links_local_links_bonus(links):
    result = links.local_links(5)
    assert isinstance(result, list)
    assert len(result) == 5
    assert all(isinstance(item, dict) for item in result)
    assert all(set(item) == {"movieId", "title", "imdb", "tmdb"} for item in result)
    assert all(isinstance(item["movieId"], int) for item in result)
    assert all(item["imdb"].startswith("https://www.imdb.com/title/tt") for item in result)
