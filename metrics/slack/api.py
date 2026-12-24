from slack_bolt import App


def get_app(signing_secret, token):
    return App(token=token, signing_secret=signing_secret)


def iter_messages(app, channel_id):
    start = end = 0

    for page in app.client.conversations_history(
        channel=channel_id,
        include_all_metadata=True,
        latest=end,
        oldest=start,
    ):
        for message in page["messages"]:  # noqa: UP028
            yield message
