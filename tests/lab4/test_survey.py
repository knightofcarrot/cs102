import unittest
from io import StringIO

from src.lab4.survey import Respondent, Survey


class SurveyTestCase(unittest.TestCase):
    def test_sorting_groups_and_respondents(self):
        survey = Survey([18, 25, 35, 45, 60, 80, 100])
        survey.read(
            StringIO(
                "Егоров Алан Петрович,7\n"
                "Иванов Варлам Якунович,88\n"
                "Ярилова Розалия Трофимовна,29\n"
                "Кошельков Захар Брониславович,105\n"
                "Дьячков Нисон Иринеевич,88\n"
                "\n"
                "Соколов Андрей Сергеевич,15\n"
                "Старостин Ростислав Ермолаевич,50\n"
                "END\n"
                "Лишний,123\n"
            )
        )
        self.assertEqual(
            survey.format(),
            "101+: Кошельков Захар Брониславович (105)\n"
            "81-100: Дьячков Нисон Иринеевич (88), Иванов Варлам Якунович (88)\n"
            "46-60: Старостин Ростислав Ермолаевич (50)\n"
            "26-35: Ярилова Розалия Трофимовна (29)\n"
            "0-18: Соколов Андрей Сергеевич (15), Егоров Алан Петрович (7)",
        )

    def test_inclusive_boundaries(self):
        survey = Survey([18, 25])
        for age in (0, 18, 19, 25, 26):
            survey.add(Respondent(f"Участник {age}", age))
        self.assertEqual(
            survey.format(),
            "26+: Участник 26 (26)\n"
            "19-25: Участник 25 (25), Участник 19 (19)\n"
            "0-18: Участник 18 (18), Участник 0 (0)",
        )

    def test_empty_groups(self):
        survey = Survey([18, 25])
        survey.read(["END", "Лишний,123"])
        self.assertEqual(survey.format(), "")

    def test_invalid_input(self):
        for limits in ([-1, 10], [10, 5], [10, 10]):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                Survey(limits)
        with self.assertRaises(ValueError):
            Survey([18]).add(Respondent("Участник", -1))
