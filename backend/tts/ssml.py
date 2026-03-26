def build_word_ssml(
    word: str,
    voice: str = "de-DE-ConradNeural",
    rate: str = "slow",
) -> str:
    return (
        f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="de-DE">'
        f'<voice name="{voice}">'
        f'<prosody rate="{rate}">{word}</prosody>'
        f"</voice></speak>"
    )


def build_article_noun_ssml(
    article: str,
    noun: str,
    voice: str = "de-DE-ConradNeural",
) -> str:
    return (
        f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="de-DE">'
        f'<voice name="{voice}">'
        f'<prosody rate="slow">{article}<break time="200ms"/>{noun}</prosody>'
        f"</voice></speak>"
    )
