"""The alert rule. Keep these as pure functions (no database, no internet) so they are easy to test."""
RAIN_LIMIT = 70      # % chance of rain
HEAT_LIMIT = 35.0    # °C


def alert_reasons(rain_chance, max_temp):
    """A list of short reasons to alert, e.g. ['🌧 85% chance of rain ...']. Empty list = no alert."""
    # TODO


def build_message(city, day, reasons):
    # TODO
    pass
