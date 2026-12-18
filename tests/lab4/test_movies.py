import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab4.movies import DATA_DIR, MovieRecommender, parse_movie_ids


class MovieRecommenderTestCase(unittest.TestCase):
    def test_given_example(self):
        recommender = MovieRecommender.from_files(DATA_DIR / "movies.txt", DATA_DIR / "history.txt")
        self.assertEqual(recommender.recommend(parse_movie_ids("2,4")), "Дюна")

    def test_counts_all_views_for_candidates(self):
        recommender = MovieRecommender(
            {1: "Первый", 2: "Второй", 3: "Третий", 4: "Четвёртый", 5: "Пятый", 6: "Шестой"},
            [[1, 2, 4], [1, 3, 5, 5], [4, 4, 4, 4, 6, 6, 6, 6, 6, 6]],
        )
        self.assertEqual(recommender.recommend([1, 2, 3]), "Четвёртый")

    def test_half_threshold_and_repeated_ids(self):
        recommender = MovieRecommender(
            {1: "Первый", 2: "Второй", 3: "Третий", 4: "Четвёртый"},
            [[1, 1, 4, 4, 4], [1, 2, 3]],
        )
        self.assertEqual(recommender.recommend([1, 2]), "Четвёртый")
        self.assertIsNone(recommender.recommend([1, 1, 2, 3]))

    def test_weighted_recommendation(self):
        recommender = MovieRecommender({3: "A", 4: "B"}, [[1, 3, 3], [1, 2, 4], [1, 2, 4]])
        self.assertEqual(recommender.recommend([1, 2]), "A")
        self.assertEqual(recommender.recommend([1, 2], weighted=True), "B")

    def test_ties_and_no_matches(self):
        recommender = MovieRecommender({2: "Два", 3: "Три"}, [[1, 3, 2, 9]])
        self.assertEqual(recommender.recommend([]), "Два")
        self.assertEqual(recommender.recommend([], weighted=True), "Два")
        self.assertIsNone(recommender.recommend([1, 2, 3]))
        self.assertIsNone(recommender.recommend([8, 10]))

    def test_titles_containing_commas(self):
        with TemporaryDirectory() as directory:
            titles = Path(directory) / "movies.txt"
            history = Path(directory) / "history.txt"
            titles.write_text("1,Хороший, плохой, злой\n\n", encoding="utf-8-sig")
            history.write_text("1, 1\n\n", encoding="utf-8")
            self.assertEqual(MovieRecommender.from_files(titles, history).recommend([]), "Хороший, плохой, злой")
        self.assertEqual(parse_movie_ids(" "), [])
