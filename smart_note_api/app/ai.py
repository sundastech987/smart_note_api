
import re


async def summarize_text(text: str) -> str:
    sentences = text.split(".")

    summary = ".".join(sentences[:2]).strip()

    if summary:
        return summary.rstrip(".") + "."

    return "No content available to summarize."


async def answer_from_notes(question: str, notes: list) -> str:
    question_words = re.findall(r"\b\w+\b", question.lower())

    for note in notes:
        note_text = (note.title + " " + note.content).lower()

        note_words = re.findall(r"\b\w+\b", note_text)

        for word in question_words:
            if len(word) > 2 and word in note_words:
                return (
                    f"Relevant information found in your note "
                    f"'{note.title}': {note.content}"
                )

    return "I could not find relevant information in your notes."
