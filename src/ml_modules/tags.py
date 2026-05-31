from .common import read_csv, sorted_dict_by_value, try_int, validate_columns


class Tags:
    """
    Analyzing data from tags.csv
    """

    def __init__(self, path_to_the_file):
        self.path = path_to_the_file
        self.data = read_csv(path_to_the_file)
        validate_columns(self.data, ["userId", "movieId", "tag", "timestamp"], "tags.csv")

    def _unique_tags(self):
        tags = []
        seen = set()
        for row in self.data:
            tag = row["tag"]
            if tag not in seen:
                tags.append(tag)
                seen.add(tag)
        return tags

    def most_words(self, n):
        big_tags = {}
        for tag in self._unique_tags():
            big_tags[tag] = len(tag.split())
        return sorted_dict_by_value(big_tags, limit=try_int(n))

    def longest(self, n):
        tags = self._unique_tags()
        tags = sorted(tags, key=lambda tag: (-len(tag), tag))
        return tags[:try_int(n)]

    def most_words_and_longest(self, n):
        by_words = set(self.most_words(n).keys())
        by_length = set(self.longest(n))
        return sorted(list(by_words.intersection(by_length)))

    def most_popular(self, n):
        popular_tags = {}
        for row in self.data:
            tag = row["tag"]
            popular_tags[tag] = popular_tags.get(tag, 0) + 1
        return sorted_dict_by_value(popular_tags, limit=try_int(n))

    def tags_with(self, word):
        word = str(word).lower()
        result = []
        seen = set()
        for tag in self._unique_tags():
            if word in tag.lower() and tag not in seen:
                result.append(tag)
                seen.add(tag)
        return sorted(result)

    def average_words(self):
        tags = self._unique_tags()
        if not tags:
            return 0
        words_count = [len(tag.split()) for tag in tags]
        return round(sum(words_count) / len(words_count), 2)
