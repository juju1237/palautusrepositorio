import re

from matchers import QueryBuilder


def parse(query):
    groups = []
    for group in re.split(r"\bor\b", query):
        builder = QueryBuilder()
        for condition in re.split(r"\band\b", group):
            _add_condition(builder, condition)
        groups.append(builder)

    if len(groups) == 1:
        return groups[0].build()
    return QueryBuilder().one_of(*groups).build()


def _add_condition(builder, condition):
    match = re.fullmatch(
        r"\s*([A-Za-z_][A-Za-z0-9_]*)\s*(>=|<|=)\s*([A-Za-z0-9_+-]+)\s*",
        condition,
    )
    if not match:
        raise ValueError("Invalid query")

    attribute, operator, value = match.groups()
    if attribute == "team" and operator == "=" and re.fullmatch(r"[A-Za-z0-9_]+", value):
        builder.plays_in(value)
    elif operator in (">=", "<") and re.fullmatch(r"[+-]?\d+", value):
        if operator == ">=":
            builder.has_at_least(int(value), attribute)
        else:
            builder.has_fewer_than(int(value), attribute)
    else:
        raise ValueError("Invalid query")