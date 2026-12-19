"""Weather alert bot: one run = check every subscribed city once and alert its subscribers. Cron runs it daily."""
from datetime import datetime


def log(msg):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def run():
    # TODO 1: read subscribers grouped by city
    # TODO 2: for each city, fetch today's forecast (one failing city must not stop the others)
    # TODO 3: work out the alert reasons; if any, send the message to every subscriber in that city
    # TODO 4: log what happened, so `tail bot.log` tells the story
    pass


if __name__ == "__main__":
    run()
