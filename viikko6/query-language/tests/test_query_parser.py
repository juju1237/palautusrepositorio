import unittest
from unittest.mock import Mock

from player import Player
from query_parser import parse
from statistics import Statistics


class QueryParserTest(unittest.TestCase):
    def test_team_matches_only_the_given_team(self):
        matcher = parse("team = NYR")

        self.assertTrue(matcher.test(Player("Player", "NYR", 10, 5)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 10, 5)))

    def test_invalid_team_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse("team =")

    def test_at_least_includes_the_boundary(self):
        matcher = parse("goals >= 10")

        self.assertTrue(matcher.test(Player("Player", "NYR", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "NYR", 9, 0)))

    def test_fewer_than_excludes_the_boundary(self):
        matcher = parse("assists < 10")

        self.assertTrue(matcher.test(Player("Player", "NYR", 0, 9)))
        self.assertFalse(matcher.test(Player("Player", "NYR", 0, 10)))

    def test_points_uses_the_player_property(self):
        matcher = parse("points >= 50")

        self.assertTrue(matcher.test(Player("Player", "EDM", 20, 30)))
        self.assertFalse(matcher.test(Player("Player", "EDM", 20, 29)))

    def test_and_requires_both_conditions(self):
        matcher = parse("team = NYR and goals >= 10")

        self.assertTrue(matcher.test(Player("Player", "NYR", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "NYR", 9, 0)))

    def test_three_conditions_match_nyr_example(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        for goals in (17, 12, 10):
            with self.subTest(goals=goals):
                self.assertTrue(matcher.test(Player("Player", "NYR", goals, 0)))
        for team, goals in (("NYR", 9), ("NYR", 20), ("PHI", 17)):
            with self.subTest(team=team, goals=goals):
                self.assertFalse(matcher.test(Player("Player", team, goals, 0)))

    def test_and_binds_more_tightly_than_or(self):
        matcher = parse("team = NYR or team = PHI and goals >= 10")

        self.assertTrue(matcher.test(Player("Player", "NYR", 0, 0)))
        self.assertTrue(matcher.test(Player("Player", "PHI", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 9, 0)))

    def test_and_before_or_and_multiple_or_groups(self):
        matcher = parse("team = PHI and goals >= 10 or team = EDM or team = NYR")

        self.assertTrue(matcher.test(Player("Player", "PHI", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 9, 0)))
        self.assertTrue(matcher.test(Player("Player", "EDM", 0, 0)))
        self.assertTrue(matcher.test(Player("Player", "NYR", 0, 0)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 20, 0)))

    def test_combined_example(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertTrue(matcher.test(Player("Player", "PHI", 9, 10)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 10, 10)))
        self.assertTrue(matcher.test(Player("Player", "EDM", 20, 30)))
        self.assertFalse(matcher.test(Player("Player", "EDM", 20, 29)))

    def test_whitespace_and_signed_integers(self):
        matcher = parse("  team=NYR\tand\n goals>=+10  and goals<20 ")
        negative = parse("goals >= -1")

        self.assertTrue(matcher.test(Player("Player", "NYR", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "NYR", 20, 0)))
        self.assertTrue(negative.test(Player("Player", "NYR", 0, 0)))

    def test_invalid_queries_raise_value_error(self):
        invalid_queries = (
            "", "  ", "team", "team =", "= NYR", "goals >=",
            "goals > 10", "goals <= 10", "goals = 10", "goals >= ten",
            "team = +NYR", "team = NYR extra", "team = NYR and",
            "or team = NYR", "team = NYR or", "team = NYR and or team = PHI",
            "team = NYR and and goals >= 10", "(team = NYR)",
        )
        for query in invalid_queries:
            with self.subTest(query=query), self.assertRaises(ValueError):
                parse(query)

    def test_statistics_matches_nyr_example_in_original_order(self):
        players = [
            Player("Alexis Lafreni\u00e8re", "NYR", 17, 28),
            Player("Other Player", "NYR", 20, 5),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Other Team", "PHI", 15, 5),
            Player("Adam Fox", "NYR", 10, 51),
        ]
        reader = Mock()
        reader.get_players.return_value = players
        stats = Statistics(reader)

        result = stats.matches(parse("team = NYR and goals >= 10 and goals < 20"))

        self.assertEqual(result, [players[0], players[2], players[4]])
        self.assertEqual(
            [str(player) for player in result],
            [
                "Alexis Lafreni\u00e8re    NYR          17 + 28 = 45",
                "Jonny Brodzinski     NYR          12 + 7  = 19",
                "Adam Fox             NYR          10 + 51 = 61",
            ],
        )


if __name__ == "__main__":
    unittest.main()