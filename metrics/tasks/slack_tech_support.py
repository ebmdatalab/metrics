import datetime
import os
import sys

import structlog

from metrics.slack.api import get_app, iter_messages
from metrics.timescaledb import db, tables


log = structlog.get_logger()


def main():
    slack_signing_secret = os.environ["SLACK_SIGNING_SECRET"]
    slack_token = os.environ["SLACK_TOKEN"]
    tech_support_channel_id = os.environ["SLACK_TECH_SUPPORT_CHANNEL_ID"]

    app = get_app(slack_signing_secret, slack_token)
    messages = iter_messages(app, tech_support_channel_id)

    rows = filtered_rows(messages)
    db.reset_table(tables.SlackTechSupport)
    db.write(tables.SlackTechSupport, rows)


def filtered_rows(messages):
    for msg in messages:
        if "bot_id" not in msg:
            continue
        reactions = {}
        if "reactions" in msg:
            reactions = {
                reaction["name"]: reaction["count"] for reaction in msg["reactions"]
            }

        time = datetime.datetime.fromtimestamp(float(msg["ts"]), tz=datetime.UTC)
        name = msg.get("bot_profile", {}).get("name")

        # Digital Ocean's name is not obvious from the message
        if name is None and msg.get("subtype", "") == "bot_message":
            footer = msg.get("attachments", [{}])[0].get("footer", "")
            if "digitalocean" in footer:
                name = "Digital Ocean"

        # Look for Hyperping
        if name is None and msg.get("subtype", "") == "bot_message":
            text = msg.get("attachments", [{}])[0].get("text", "")
            if "hyperping" in text:
                name = "Hyperping"

        # Look for Slack itself
        if name is None and msg.get("user", "") == "USLACKBOT":
            name = "Slack"

        name = name or "Unknown"

        yield {
            "time": time,
            "has_reaction_check_mark": reactions.get("white_check_mark", 0) > 0,
            "has_reaction_eyes": reactions.get("eyes", 0) > 0,
            "name": name,
        }


if __name__ == "__main__":
    sys.exit(main())
