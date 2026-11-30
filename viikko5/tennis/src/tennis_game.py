class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.score_player1 = 0
        self.score_player2 = 0

        self.score_names = {
            0: "Love",
            1: "Fifteen",
            2: "Thirty",
            3: "Forty"}

    def won_point(self, player_name):
        if player_name == "player1":
            self.score_player1 = self.score_player1 + 1
        else:
            self.score_player2 = self.score_player2 + 1

    def score_name(self, score):
        return self.score_names[score]

    def both_scores_under_4_game_not_tied(self):
        return f'{self.score_name(self.score_player1)}-{self.score_name(self.score_player2)}'

    def scores_are_tied(self):
        if self.score_player1 >= 3:
            return 'Deuce'
        return f'{self.score_name(self.score_player1)}-All'

    def advantage(self, scores_difference):
        if scores_difference == 1:
            return "Advantage player1"
        return "Advantage player2"

    def win_situation(self, scores_difference):
        if scores_difference >= 2:
            return "Win for player1"
        elif scores_difference <= -2:
            return "Win for player2"

    def is_advantage_or_win(self):
        scores_difference = self.score_player1 - self.score_player2

        if abs(scores_difference) == 1:
            return self.advantage(scores_difference)

        elif abs(scores_difference) >= 2:
            return self.win_situation(scores_difference)

    def get_score(self):
        if self.score_player1 == self.score_player2:
            return self.scores_are_tied()
        elif self.score_player1 >= 4 or self.score_player2 >= 4:
            return self.is_advantage_or_win()
        else:
            return self.both_scores_under_4_game_not_tied()
