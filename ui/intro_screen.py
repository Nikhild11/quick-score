from pathlib import Path
import time
import flet as ft
import flet_video as ftv


def show_intro(page, on_finished):
    page.clean(); page.padding = 0; page.spacing = 0; page.bgcolor = "#000000"; page.scroll = None
    path = (Path(__file__).parent.parent / "assets" / "intro.mp4").resolve()
    if not path.exists(): return on_finished()
    started = {"value": None}; finished = {"value": False}
    def loaded(e): started["value"] = time.monotonic()
    def complete(e):
        if not finished["value"] and started["value"] is not None and time.monotonic() - started["value"] >= .7:
            finished["value"] = True; on_finished()
    video = ftv.Video(
        autoplay=True,
        controls=None,
        expand=True,
        fit=ft.BoxFit.CONTAIN,
        playlist=[
            ftv.VideoMedia("intro.mp4"),
        ],
        on_complete=on_finished,
        on_error=lambda e: print("VIDEO ERROR:", e.data))
    page.add(ft.Container(content=video, expand=True, bgcolor="#000000"))
