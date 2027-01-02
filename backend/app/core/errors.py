"""
100 Days Challenge - errors

Every problem becomes a sentence that a person understands. Technical details go to the log only.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

log = logging.getLogger("uvicorn.error")

# The field that was wrong -> what the person should do
HELP = {
    "name": "Please enter your name, with 2 to 100 characters.",
    "email": "Please enter a complete email address, like you@example.com.",
    "password": "Please use a password with 8 to 128 normal characters.",
    "title": "Please enter a title. It can have at most 200 characters, or 120 for an extra day.",
    "url": "Please enter the address of a web page, like https://example.com/page, or leave the link empty.",
    "minutes": "Please choose between 5 minutes and 6 hours.",
    "notes": "The notes cannot be saved. They can have at most 20,000 normal characters.",
    "today": "Your computer's date looks wrong. Please check it.",
}


def add_error_answers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def wrong_input(request: Request, error: RequestValidationError):
        """The default answer repeats what was typed, even a password, and can fail on broken text."""
        where = error.errors()[0]["loc"]
        if where[0] == "path":
            return JSONResponse({"detail": "This page does not exist."}, 404)
        return JSONResponse({"detail": HELP.get(str(where[-1]), "Please check what you entered.")}, 422)

    @app.middleware("http")
    async def no_bare_crash(request: Request, call_next):
        try:
            return await call_next(request)
        except Exception:
            log.exception("%s %s failed", request.method, request.url.path)
            return JSONResponse({"detail": "The server had a problem. Please try again in a minute."}, 500)
