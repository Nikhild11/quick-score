"""Completed match detail screen."""
from datetime import datetime
import flet as ft

from ui.shared import viewport


BG = "#F5F5EF"
WHITE = "#FFFFFF"
INK = "#191B15"
MUTED = "#73776D"
HERO = "#171913"
YELLOW = "#FFCD1B"
BORDER = "#3D4138"


def _date(value):
    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y")
    except (TypeError, ValueError):
        return value[:10] if value else ""


def _score(innings):
    return f"{innings['runs']}/{innings['wickets']}"


def _result(match):
    innings = match["innings"]
    if len(innings) < 2:
        return "Match completed"
    first, second = innings[0], innings[1]
    if second["runs"] == first["runs"]:
        return "Match tied"
    if second["runs"] > first["runs"]:
        return f"{second['batting_team_name']} won by {max(match['players_per_team'] - second['wickets'], 0)} wickets"
    return f"{first['batting_team_name']} won by {first['runs'] - second['runs']} runs"


def _overs(match):
    return f"{match['overs']}-over match"


def show_match_detail(page, match, back):
    page.clean()
    page.padding = 0
    page.spacing = 0
    page.bgcolor = BG
    page.scroll = ft.ScrollMode.AUTO
    mobile = viewport(page)["phone"]
    side = 16 if mobile else 28
    width = min(460, max(280, (page.width or 460) - side * 2))
    innings = match.get("innings", [])
    first = innings[0] if innings else None
    second = innings[1] if len(innings) > 1 else None
    result = _result(match)

    score_rows = []
    if first:
        score_rows.append(ft.Row([
            ft.Column([ft.Text(first["batting_team_name"], size=13, color=WHITE),
                       ft.Text(f"{first['balls'] // 6}.{first['balls'] % 6} overs", size=10, color="#B7B9B0")],
                       spacing=2, expand=True),
            ft.Text(_score(first), size=23, weight=ft.FontWeight.BOLD, color=YELLOW),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN))
    if second:
        score_rows.append(ft.Row([
            ft.Column([ft.Text(second["batting_team_name"], size=13, color=WHITE),
                       ft.Text(f"{second['balls'] // 6}.{second['balls'] % 6} overs", size=10, color="#B7B9B0")],
                       spacing=2, expand=True),
            ft.Text(_score(second), size=23, weight=ft.FontWeight.BOLD, color=YELLOW),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    summary_rows = []
    if first:
        summary_rows.append(ft.Row([
            ft.Text(first["batting_team_name"], size=10, color=INK, expand=True),
            ft.Text("Batted first", size=10, color=MUTED),
        ]))
    if second:
        target = first["runs"] + 1 if first else 0
        summary_rows.append(ft.Row([
            ft.Text(second["batting_team_name"], size=10, color=INK, expand=True),
            ft.Text(f"Chased {target} to win", size=10, color=MUTED),
        ]))

    header = ft.Container(
        bgcolor=WHITE,
        padding=ft.Padding(side, 12 if mobile else 16, side, 12 if mobile else 16),
        content=ft.Row([
            ft.Container(ft.Image(src="mark.webp", width=40, height=40), width=40, height=40,
                         border_radius=11, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
            ft.Text("QUICK SCORE.", size=19, weight=ft.FontWeight.BOLD, color=INK),
        ], spacing=10),
    )

    content = ft.Column([
        ft.Button("←  Match history", on_click=lambda e: back(),
                  style=ft.ButtonStyle(bgcolor=WHITE, color=INK, padding=ft.Padding(10, 8, 10, 8),
                                       shape=ft.RoundedRectangleBorder(radius=9),
                                       side=ft.BorderSide(1, "#E1E1D9"))),
        ft.Container(
            ft.Column([
                ft.Row([
                    ft.Text("✓  FINAL RESULT", size=9, weight=ft.FontWeight.BOLD, color=YELLOW, expand=True),
                    ft.Container(ft.Text("Quick Mode", size=9, color="#FFF2A8"), bgcolor="#363A29",
                                 padding=ft.Padding(8, 5, 8, 5), border_radius=7),
                ]),
                ft.Text(f"{_date(match.get('completed_at'))} · {_overs(match)}", size=10, color="#B7B9B0"),
                ft.Container(ft.Column(score_rows, spacing=8), border=ft.Border(top=ft.BorderSide(1, BORDER),
                                                                                  bottom=ft.BorderSide(1, BORDER)),
                             padding=ft.Padding(10, 9, 0, 9)),
                ft.Text(result, size=10, weight=ft.FontWeight.BOLD, color=YELLOW),
            ], spacing=9), bgcolor=HERO, border_radius=18, padding=ft.Padding(13, 13, 13, 13), width=width),
        ft.Container(
            ft.Column([
                ft.Text("Innings summary", size=15, weight=ft.FontWeight.BOLD, color=INK),
                ft.Column(summary_rows, spacing=8),
            ], spacing=10), bgcolor=WHITE, border=ft.Border.all(1, "#E1E1D9"),
            border_radius=14, padding=ft.Padding(12, 12, 12, 12), width=width),
        ft.Text("Quick Mode records team totals, not individual player stats.", size=10, color=MUTED),
    ], spacing=12, width=width)

    page.add(ft.SafeArea(
        ft.Column([
            header,
            ft.Column([content], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                      scroll=ft.ScrollMode.AUTO, expand=True),
        ], expand=True, spacing=0),
        expand=True,
    ))
