"""Turns the numbers into text for the terminal."""
from tracker import stats


def usage():
    return ("Commands:\n"
            "  summary                 average, highest, lowest, change\n"
            "  history                 every saved day\n"
            "  alert                   check the latest rate against the limit\n"
            "  add YYYY-MM-DD RATE     save a new day's rate")


def summary(history, config):
    pair = f"{config['base']} -> {config['target']}"
    top = stats.highest(history)
    bottom = stats.lowest(history)
    move = stats.change(history)
    direction = "up" if move > 0 else "down"
    lines = [
        f"{pair} from {history[0]['date']} to {history[-1]['date']}",
        f"Average: {stats.average(history):.2f}",
        f"Highest: {top['rate']} on {top['date']}",
        f"Lowest:  {bottom['rate']} on {bottom['date']}",
        f"Change:  {move:+.2f} ({direction})",
    ]
    return "\n".join(lines)


def history_table(history, config):
    low = stats.lowest(history)["rate"]
    lines = [f"{'Date':<12}{'Rate':>7}"]
    for row in history:
        bar = "#" * int((row["rate"] - low) * 50 + 1)
        flag = "  <- above limit" if row["rate"] > config["limit"] else ""
        lines.append(f"{row['date']:<12}{row['rate']:>7.2f}  {bar}{flag}")
    return "\n".join(lines)
