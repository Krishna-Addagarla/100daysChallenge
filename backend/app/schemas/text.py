"""Text that a person typed. It is cleaned here, so nothing unusual can reach the database."""

from typing import Annotated

from pydantic import AfterValidator


def clean(text: str) -> str:
    """PostgreSQL cannot store the zero character."""
    return text.replace("\x00", "")


def one_line(text: str) -> str:
    text = " ".join(clean(text).split())
    if not text:
        raise ValueError("empty")
    return text


Typed = Annotated[str, AfterValidator(clean)]
Line = Annotated[str, AfterValidator(one_line)]
