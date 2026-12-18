import argparse
import sys
from bisect import bisect_left
from dataclasses import dataclass, field
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class Respondent:
    name: str
    age: int

    @classmethod
    def from_line(cls, line: str) -> "Respondent":
        name, age = line.rsplit(",", 1)
        return cls(name.strip(), int(age))


@dataclass
class AgeGroup:
    lowest_age: int
    highest_age: Optional[int]
    respondents: List[Respondent] = field(default_factory=list)

    def format(self) -> str:
        if self.highest_age is None:
            label = f"{self.lowest_age}+"
        else:
            label = f"{self.lowest_age}-{self.highest_age}"
        people = sorted(self.respondents, key=lambda person: (-person.age, person.name))
        names = ", ".join(f"{person.name} ({person.age})" for person in people)
        return f"{label}: {names}"


class Survey:
    def __init__(self, limits: Iterable[int]) -> None:
        self.limits = list(limits)
        if any(low >= high for low, high in zip([-1] + self.limits, self.limits)):
            raise ValueError("Границы групп должны быть неотрицательными и строго возрастающими")
        starts = [0] + [limit + 1 for limit in self.limits]
        ends = self.limits + [None]
        self.groups = [AgeGroup(low, high) for low, high in zip(starts, ends)]

    def add(self, respondent: Respondent) -> None:
        if respondent.age < 0:
            raise ValueError("Возраст не может быть отрицательным")
        index = bisect_left(self.limits, respondent.age)
        self.groups[index].respondents.append(respondent)

    def read(self, lines: Iterable[str]) -> None:
        for line in lines:
            if line.strip() == "END":
                break
            if line.strip():
                self.add(Respondent.from_line(line))

    def format(self) -> str:
        return "\n".join(group.format() for group in reversed(self.groups) if group.respondents)


def main() -> None:
    parser = argparse.ArgumentParser(description="Распределение респондентов по возрастным группам")
    parser.add_argument("limits", nargs="+", type=int, help="Верхние границы групп")
    args = parser.parse_args()
    try:
        survey = Survey(args.limits)
        survey.read(sys.stdin)
    except ValueError as error:
        parser.error(str(error))
    output = survey.format()
    if output:
        print(output)


if __name__ == "__main__":
    main()
