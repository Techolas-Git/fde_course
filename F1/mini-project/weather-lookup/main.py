"""Weather lookup tool: type a city, see the weather now and for 3 days.
'history' shows your last 5 searches, 'quit' stops."""
from weather import find_city, get_weather, format_report, WeatherError
from history import get_conn, save_search, last_searches


def main():
    # TODO: connect and create the table (schema.sql)
    # TODO: loop: read input, handle 'quit', 'history', a city that isn't found, and WeatherError
    pass


if __name__ == "__main__":
    main()
