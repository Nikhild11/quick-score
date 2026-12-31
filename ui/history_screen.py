"""Completed-match history screen."""
from datetime import datetime
import flet as ft

from storage.repositories.match_repository import MatchRepository
from ui.shared import viewport


BG = "#F5F5EF"
WHITE = "#FFFFFF"
INK = "#191B15"
MUTED = "#6B6F65"
HERO = "#171913"
YELLOW = "#FFCD1B"
BORDER = "#DFE1D8"


def _date(value):
    if not value:
        return ""
    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y")
    except ValueError:
        return value[:10]


def _score(match, team_name):
    innings = next((item for item in match["innings"] if item["batting_team_name"] == team_name), None)
    return f"{innings['runs']}/{innings['wickets']}" if innings else "—"


def _result(match):
    innings = match["innings"]
    if len(innings) < 2:
        return "Match completed"
    first, second = innings[0], innings[1]
    first_target = first["runs"] + 1
    if second["runs"] == first["runs"]:
        return "Match tied"
    if second["runs"] >= first_target:
        wickets_left = max(match["players_per_team"] - second["wickets"], 0)
        return f"{second['batting_team_name']} won by {wickets_left} wickets"
    return f"{first['batting_team_name']} won by {first['runs'] - second['runs']} runs"


def _mode_badge(mode):
    is_stats = mode == "stats"
    return ft.Container(
        ft.Text("Stats Mode" if is_stats else "Quick Mode", size=9, weight=ft.FontWeight.BOLD,
                color="#41684B" if is_stats else "#695407"),
        bgcolor="#E7F0E6" if is_stats else "#FFF1B7",
        padding=ft.Padding(9, 5, 9, 5), border_radius=7,
    )


def _match_card(match, width, on_click):
    team_a = match["team_a_name"]
    team_b = match["team_b_name"]
    return ft.Container(
        width=width, bgcolor=WHITE, border=ft.Border.all(1, BORDER),
        border_radius=14, padding=ft.Padding(10, 10, 10, 8),
        on_click=on_click,
        content=ft.Column([
            ft.Row([_mode_badge(match["mode"]), ft.Text(_date(match["completed_at"]), size=10, color=MUTED)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([
                ft.Column([
                    ft.Text(team_a, size=12, color=INK),
                    ft.Text(team_b, size=12, color=INK),
                ], spacing=5, expand=True),
                ft.Column([
                    ft.Text(_score(match, team_a), size=14, weight=ft.FontWeight.BOLD, color=INK),
                    ft.Text(_score(match, team_b), size=14, weight=ft.FontWeight.BOLD, color=INK),
                ], spacing=3, horizontal_alignment=ft.CrossAxisAlignment.END),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(
                ft.Row([ft.Text(_result(match), size=10, color="#275235", expand=True),
                       ft.Icon(ft.Icons.CHEVRON_RIGHT, size=16, color=INK)],
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
                border=ft.Border(top=ft.BorderSide(1, BORDER)),
                padding=ft.Padding(0, 8, 0, 0),
            ),
        ], spacing=8),
    )


def show_history(page, back):
    page.clean()
    page.padding = 0
    page.spacing = 0
    page.bgcolor = BG
    page.scroll = ft.ScrollMode.AUTO
    mobile = viewport(page)["phone"]
    side = 16 if mobile else 28
    width = min(460, max(280, (page.width or 460) - side * 2))
    repository = MatchRepository()
    selected = {"mode": None}

    def render(mode=None):
        selected["mode"] = mode
        matches = repository.list_completed_matches(mode)
        filters = []
        for label, value in (("All matches", None), ("Quick Mode", "quick"), ("Stats Mode", "stats")):
            active = value == mode
            filters.append(ft.Button(label, height=34,
                style=ft.ButtonStyle(
                    bgcolor=YELLOW if active else WHITE,
                    color=INK, padding=ft.Padding(10, 0, 10, 0),
                    shape=ft.RoundedRectangleBorder(radius=9),
                    side=ft.BorderSide(1, BORDER),
                ), on_click=lambda e, value=value: render(value)))

        from ui.match_detail_screen import show_match_detail
        cards = [_match_card(
            match, width,
            lambda e, match=match: show_match_detail(page, match, lambda: render(selected["mode"])),
        ) for match in matches]
        if not cards:
            cards = [ft.Container(ft.Text("No completed matches yet.", size=13, color=MUTED),
                                  padding=ft.Padding(4, 24, 4, 24))]
        header = ft.Container(
            bgcolor=WHITE,
            padding=ft.Padding(side, 12 if mobile else 16, side, 12 if mobile else 16),
            content=ft.Row([
                ft.Row([
                    ft.Container(ft.Image(src="mark.webp", width=40, height=40), width=40, height=40,
                                 border_radius=11, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
                    ft.Text("QUICK SCORE.", size=19, weight=ft.FontWeight.BOLD, color=INK),
                ], spacing=10),
            ], alignment=ft.MainAxisAlignment.START),
        )
        content = ft.Column([
            ft.Button("←  Back to Home", on_click=lambda e: back(),
                      style=ft.ButtonStyle(bgcolor=WHITE, color=INK, padding=ft.Padding(10, 8, 10, 8),
                                           shape=ft.RoundedRectangleBorder(radius=9),
                                           side=ft.BorderSide(1, BORDER))),
            ft.Container(
                ft.Column([
                    ft.Row([
                        ft.Text("MATCH ARCHIVE", size=9, weight=ft.FontWeight.BOLD, color=YELLOW, expand=True),
                        ft.Container(ft.Text(f"{len(matches)} completed", size=9, weight=ft.FontWeight.BOLD, color="#FFF2A8"),
                                     bgcolor="#363A29", padding=ft.Padding(8, 5, 8, 5), border_radius=7),
                    ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Text("Match history", size=23, weight=ft.FontWeight.BOLD, color=WHITE),
                    ft.Text("Revisit final scores and player stats.", size=10, color="#B7B9B0"),
                ], spacing=7), bgcolor=HERO, border_radius=18, padding=ft.Padding(14, 14, 14, 14), width=width),
            ft.Row(filters, spacing=7, scroll=ft.ScrollMode.HIDDEN),
            ft.Row([ft.Text("Completed matches", size=16, weight=ft.FontWeight.BOLD, color=INK),
                    ft.Text("Newest first", size=10, color=MUTED)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Column(cards, spacing=10),
        ], spacing=12, width=width)
        page.controls.clear()
        page.add(ft.SafeArea(
            ft.Column([
                header,
                ft.Column([content], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                          scroll=ft.ScrollMode.AUTO, expand=True),
            ], expand=True, spacing=0),
            expand=True,
        ))
        page.update()

    render()
