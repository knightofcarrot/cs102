import argparse
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

DATA_DIR = Path(__file__).parent


def parse_movie_ids(line: str) -> List[int]:
    if not line.strip():
        return []
    return [int(value) for value in line.split(",")]


class MovieRecommender:
    def __init__(self, titles: Dict[int, str], histories: Iterable[Iterable[int]]) -> None:
        self.titles = dict(titles)
        self.histories = [Counter(history) for history in histories]
        self.total_views: Counter[int] = Counter()
        for history in self.histories:
            self.total_views.update(history)

    @classmethod
    def from_files(cls, movies_path: Path, histories_path: Path) -> "MovieRecommender":
        titles = {}
        with movies_path.open(encoding="utf-8-sig") as file:
            for line in file:
                if line.strip():
                    movie_id, title = line.rstrip("\r\n").split(",", 1)
                    titles[int(movie_id)] = title.strip()

        with histories_path.open(encoding="utf-8-sig") as file:
            return cls(titles, (parse_movie_ids(line) for line in file if line.strip()))

    def recommend(self, watched: Iterable[int], weighted: bool = False) -> Optional[str]:
        watched_ids = set(watched)
        candidates: Set[int] = set()
        weighted_views: Counter[int] = Counter()
        for history in self.histories:
            overlap = len(watched_ids.intersection(history))
            if overlap * 2 < len(watched_ids):
                continue
            unwatched = history.keys() - watched_ids
            candidates.update(unwatched)
            if weighted:
                weight = overlap if watched_ids else 1
                for movie_id in unwatched:
                    weighted_views[movie_id] += history[movie_id] * weight

        candidates.intersection_update(self.titles)
        if not candidates:
            return None
        views = weighted_views if weighted else self.total_views
        best_id = min(candidates, key=lambda movie_id: (-views[movie_id], movie_id))
        return self.titles[best_id]


def main() -> None:
    parser = argparse.ArgumentParser(description="Рекомендации фильмов")
    parser.add_argument("--movies", type=Path, default=DATA_DIR / "movies.txt")
    parser.add_argument("--history", type=Path, default=DATA_DIR / "history.txt")
    parser.add_argument("--weighted", action="store_true", help="Учитывать долю общих фильмов")
    args = parser.parse_args()
    recommender = MovieRecommender.from_files(args.movies, args.history)
    title = recommender.recommend(parse_movie_ids(input()), weighted=args.weighted)
    print(title if title is not None else "Нет рекомендаций")


if __name__ == "__main__":
    main()
