class And:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True


class PlaysIn:
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value


class All:
    def test(self, player):
        return True


class Not:
    def __init__(self, matcher):
        self._matcher = matcher

    def test(self, player):
        return not self._matcher.test(player)


class HasFewerThan:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value < self._value


class Or:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if matcher.test(player):
                return True

        return False


class QueryBuilder:
    def __init__(self):
        self.query_list = []

    def plays_in(self, team):
        self._team = team
        self.query_list.append(PlaysIn(team))
        return self

    def has_at_least(self, value, attr):
        self._value = value
        self._attr = attr
        self.query_list.append(HasAtLeast(value, attr))
        return self

    def has_fewer_than(self, value, attr):
        self._value = value
        self._attr = attr
        self.query_list.append(HasFewerThan(value, attr))
        return self

    def one_of(self, *queries):
        self._built = []
        for q in queries:
            self._built.append(q.build())
        self.query_list.append(Or(*self._built))

        return self


    def build(self):
        if len(self.query_list) > 0:
            return And(*self.query_list)

        return All()
