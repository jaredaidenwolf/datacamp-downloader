import os
from pathlib import Path
from typing import List, Optional

import typer

from . import active_session, datacamp
from .helper import Logger
from .templates.lang import Language

__version__ = "3.3.0"


def version_callback(value: bool):
    if value:
        typer.echo(f"Datacamp Downloader CLI Version: {__version__}")
        raise typer.Exit()


def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show version.",
    ),
):
    pass


app = typer.Typer(callback=main)


@app.command()
def login(
    username: str = typer.Option(..., "-u", "--username", prompt=True),
    password: str = typer.Option(..., "-p", "--password", prompt=True, hide_input=True),
):
    """Log in to Datacamp using your username and password."""
    datacamp.login(username, password)


@app.command()
def set_token(
    token: Optional[str] = typer.Argument(
        None,
        help="Datacamp _dct cookie value. Falls back to TOKEN in .env or environment.",
    ),
):
    """Log in to Datacamp using your token."""
    from .env import get_token_from_env

    resolved = (token or get_token_from_env() or "").strip()
    if not resolved:
        Logger.error(
            "No token provided. Pass it as an argument or set TOKEN in a .env file."
        )
        raise typer.Exit(code=1)
    datacamp.set_token(resolved)


@app.command()
def tracks(
    refresh: Optional[bool] = typer.Option(
        False, "--refresh", "-r", is_flag=True, help="Refresh completed tracks."
    )
):
    """List your completed tracks."""
    datacamp.list_completed_tracks(refresh)


@app.command()
def courses(
    refresh: Optional[bool] = typer.Option(
        False, "--refresh", "-r", is_flag=True, help="Refresh completed courses."
    )
):
    """List your completed courses."""
    datacamp.list_completed_courses(refresh)


@app.command()
def download(
    ids: List[str] = typer.Argument(
        ...,
        help="IDs for courses/tracks to download or `all` to download all your completed courses or `all-t` to download all your completed tracks.",
    ),
    path: Path = typer.Option(
        Path(os.getcwd() + "/Datacamp"),
        "--path",
        "-p",
        help="Path to the download directory.",
        dir_okay=True,
        file_okay=False,
    ),
    slides: Optional[bool] = typer.Option(
        True,
        "--slides/--no-slides",
        help="Download slides.",
    ),
    datasets: Optional[bool] = typer.Option(
        True,
        "--datasets/--no-datasets",
        help="Download datasets.",
    ),
    videos: Optional[bool] = typer.Option(
        True,
        "--videos/--no-videos",
        help="Download videos.",
    ),
    exercises: Optional[bool] = typer.Option(
        True,
        "--exercises/--no-exercises",
        help="Download exercises.",
    ),
    subtitles: Optional[List[Language]] = typer.Option(
        [Language.EN.value],
        "--subtitles",
        "-st",
        help="Choose subtitles to download.",
        case_sensitive=False,
    ),
    audios: Optional[bool] = typer.Option(
        False,
        "--audios/--no-audios",
        help="Download audio files.",
    ),
    scripts: Optional[bool] = typer.Option(
        True,
        "--scripts/--no-scripts",
        "--transcript/--no-transcript",
        show_default=True,
        help="Download scripts or transcripts.",
    ),
    python_file: Optional[bool] = typer.Option(
        True,
        "--python-file/--no-python-file",
        show_default=True,
        help="Download your own solution as a python file if available.",
    ),
    warnings: Optional[bool] = typer.Option(
        True,
        "--no-warnings",
        flag_value=False,
        is_flag=True,
        help="Disable warnings.",
    ),
    overwrite: Optional[bool] = typer.Option(
        False,
        "--overwrite",
        "-w",
        flag_value=True,
        is_flag=True,
        help="Overwrite files if exist.",
    ),
):
    """Download courses/tracks given their ids.

    Example: `datacamp download id1 id2 id3`\n
    To download all your completed courses run:
    \t`datacamp download all`\n
    To download all your completed tracks run:
    \t`datacamp download all-t`
    """
    Logger.show_warnings = warnings
    datacamp.download(
        ids,
        path,
        slides=slides,
        datasets=datasets,
        videos=videos,
        exercises=exercises,
        subtitles=subtitles,
        audios=audios,
        scripts=scripts,
        overwrite=overwrite,
        last_attempt=python_file,
    )


@app.command()
def inspect(
    course_id: str = typer.Argument(
        ...,
        help="Course API id, or 1-based ID from `datacamp courses` if you listed courses first.",
    ),
    deep: bool = typer.Option(
        False,
        "--deep",
        "-d",
        help="Fetch sample exercise and video JSON per chapter (slower).",
    ),
    all_keys: bool = typer.Option(
        False,
        "--all-keys",
        "-k",
        help="List every dotted key path in the API response.",
    ),
    json_out: Optional[Path] = typer.Option(
        None,
        "--json",
        "-j",
        help="Write full course (+ samples if --deep) JSON to this file.",
    ),
    max_chapters: Optional[int] = typer.Option(
        None,
        "--max-chapters",
        "-m",
        help="With --deep, only sample this many chapters (default: all).",
    ),
):
    """Show course/chapter fields available from the API (notes, descriptions, scripts)."""
    datacamp.inspect_course(
        course_id,
        deep=deep,
        all_keys=all_keys,
        json_out=json_out,
        max_chapters=max_chapters,
    )


@app.command()
def reset():
    """Restart the session."""
    active_session.reset()
