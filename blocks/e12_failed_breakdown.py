"""Failed breakdown.

Rule: buy when today's low undercuts the lowest low of the prior n days but today's close holds above that low.
"""

ID = "E12"
NAME = "Failed breakdown"
UNIVERSE = "ALL23"
NEW = False
SOURCE = "Raschke & Connors 1995, \"Street Smarts\" (Turtle Soup), adapted to close confirmation"
GRID = [dict(n=n) for n in (10, 20)]


def signal(d, n):
    prior_low = d.low.shift(1).rolling(n).min()
    return (d.low < prior_low) & (d.close > prior_low)
