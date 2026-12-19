"""rate-tracker: command-line entry point.

Usage: python3 main.py <command> [arguments]
"""
import sys

from tracker import storage, stats, alerts, report


def main():
    config = storage.load_config()
    history = storage.load_history(config["history_file"])

    if len(sys.argv) < 2:
        print(report.usage())
        return

    command = sys.argv[1]

    if command == "summary":
        print(report.summary(history, config))

    elif command == "history":
        print(report.history_table(history, config))

    elif command == "alert":
        latest = history[-1]
        message = alerts.check(latest["rate"], config["limit"])
        print(f"{latest['date']}: {message}")

    elif command == "add":
        if len(sys.argv) != 4:
            print("Usage: python3 main.py add YYYY-MM-DD RATE")
            return
        date = sys.argv[2]
        rate = float(sys.argv[3])
        if storage.add_rate(history, date, rate):
            storage.save_history(config["history_file"], history)
            print(f"Added {date}: {rate}")
        else:
            print(f"{date} is already in the history. Nothing changed.")

    else:
        print(f"Unknown command: {command}")
        print(report.usage())


if __name__ == "__main__":
    main()
