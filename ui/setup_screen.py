import flet as ft
from ui.shared import viewport


def show_non_stats_setup(page, home, message, start_scoring, initial=None):
    page.clean(); page.padding = 0; page.spacing = 0; page.bgcolor = "#F5F5EF"; page.scroll = ft.ScrollMode.HIDDEN
    mobile = viewport(page)["phone"]
    def form_row(first, second):
        return ft.Column([first, second], spacing=10) if mobile else ft.Row([first, second], spacing=10)
    def field(label, control):
        return ft.Column([ft.Text(label, size=11), control], spacing=5, expand=True)
    outline = ft.OutlineInputBorder(border_radius=12, side=ft.BorderSide(color="#DFE1D8"))
    initial = initial or {}
    team_a = ft.TextField(value=initial.get("team_a", "Team A"), height=46, border=outline, bgcolor="#F5F5EF", text_size=13)
    team_b = ft.TextField(value=initial.get("team_b", "Team B"), height=46, border=outline, bgcolor="#F5F5EF", text_size=13)
    overs = ft.TextField(value=str(initial.get("overs", 10)), height=46, keyboard_type=ft.KeyboardType.NUMBER, border=outline, bgcolor="#F5F5EF", text_size=13)
    dropdown_style = {"height": 46, "border": outline, "bgcolor": "#F5F5EF", "text_size": 13, "content_padding": ft.Padding(12, 0, 8, 0), "trailing_icon": ft.Icons.ARROW_DROP_DOWN}
    card_width = min(page.width - 32, 580) if page.width else 580
    players = ft.Dropdown(value=str(initial.get("players", 6)), options=[ft.dropdown.Option(str(i), f"{i} players") for i in range(2, 12)], **dropdown_style)
    wide = ft.Dropdown(value=str(initial.get("wide_penalty", 0)), options=[ft.dropdown.Option(str(i), f"{i} runs") for i in range(3)], **dropdown_style)
    noball = ft.Dropdown(value=str(initial.get("no_ball_penalty", 0)), options=[ft.dropdown.Option(str(i), f"{i} runs") for i in range(3)], **dropdown_style)
    toss_winner = ft.Dropdown(value=initial.get("toss_winner", team_a.value), options=[ft.dropdown.Option(team_a.value), ft.dropdown.Option(team_b.value)], **dropdown_style)
    toss_decision = ft.Dropdown(value=initial.get("toss_decision", "bat"), options=[ft.dropdown.Option("bat", "Batting"), ft.dropdown.Option("field", "Fielding")], **dropdown_style)
    def refresh_toss_options(e=None):
        a, b = (team_a.value or "Team A").strip(), (team_b.value or "Team B").strip()
        current = toss_winner.value
        toss_winner.options = [ft.dropdown.Option(a), ft.dropdown.Option(b)]
        toss_winner.value = current if current in (a, b) else a
        toss_winner.update()
    team_a.on_change = refresh_toss_options
    team_b.on_change = refresh_toss_options
    def submit(e):
        a, b = (team_a.value or '').strip(), (team_b.value or '').strip()
        if not a or not b: return message("Please enter both team names.")
        if a.casefold() == b.casefold(): return message("Team names must be different.")
        try: count = int(overs.value)
        except (ValueError, TypeError): return message("Please enter valid overs.")
        if not 1 <= count <= 50: return message("Overs must be between 1 and 50.")
        show_preview({'team_a': a, 'team_b': b, 'overs': count, 'players': int(players.value), 'max_wickets': 10, 'wide_penalty': int(wide.value), 'no_ball_penalty': int(noball.value), 'toss_winner': toss_winner.value, 'toss_decision': toss_decision.value})
    def show_preview(config):
        page.clean(); page.padding = 0; page.bgcolor = "#F5F5EF"
        header = ft.Container(ft.Row([ft.Row([ft.Container(ft.Image(src="mark.webp", width=30 if mobile else 34, height=30 if mobile else 34), width=30 if mobile else 34, height=30 if mobile else 34, border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS), ft.Text("QUICK SCORE.", size=13 if mobile else 14, weight=ft.FontWeight.BOLD)], spacing=6 if mobile else 8), ft.Text("◉  Cricket scoring simplified", size=11) if not mobile else ft.Container()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(16 if mobile else 95, 8 if mobile else 10, 16 if mobile else 95, 8 if mobile else 10), bgcolor="#FFFFFF")
        rules = [
            ("Overs per innings", config["overs"]),
            ("Players per team", config["players"]),
            ("Maximum wickets", config["max_wickets"]),
            ("Wide penalty", f"{config['wide_penalty']} run(s)"),
            ("No-ball penalty", f"{config['no_ball_penalty']} run(s)"),
        ]
        body = ft.Container(ft.Column([
            ft.Button(
                "←  Back to setup",
                on_click=lambda e: show_non_stats_setup(page, home, message, start_scoring),
                style=ft.ButtonStyle(
                    bgcolor="#FFCD1B", color="#191B15",
                    padding=ft.Padding(20, 14, 20, 14),
                    shape=ft.RoundedRectangleBorder(radius=12),
                ),
            ),
            ft.Row([ft.Container(ft.Text("NON-STATS MODE", size=10, weight=ft.FontWeight.BOLD), padding=ft.Padding(9, 5, 9, 5), bgcolor="#FFF1B5", border_radius=15), ft.Text("STEP 2 OF 2", size=10, weight=ft.FontWeight.BOLD, color="#64748B")], spacing=8),
            ft.Text("Match configuration", size=30, weight=ft.FontWeight.W_600, color="#191B15"), ft.Text("Review the teams and rules before you start scoring.", size=14, color="#575A50"),
            ft.Container(ft.Column([ft.Text("MATCHUP", size=10, weight=ft.FontWeight.BOLD, color="#FFCD1B"), ft.Text(f"{config['team_a']}  vs  {config['team_b']}", size=20, weight=ft.FontWeight.BOLD, color="#FFFFFF"), ft.Text(f"{config['toss_winner']} elected to {'bat' if config['toss_decision'] == 'bat' else 'field'} first.", size=11, color="#FFFFFF")], spacing=7), width=min(page.width - 32, 580) if page.width else 580, padding=18, bgcolor="#171913", border_radius=ft.BorderRadius(14, 14, 0, 0)),
            ft.Container(ft.Column([ft.Row([ft.Text(label, size=11, color="#64748B"), ft.Text(str(value), size=11, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN) for label, value in rules], spacing=0), padding=18, bgcolor="#FFFFFF", border=ft.Border.all(1, "#E1E1D9"), border_radius=ft.BorderRadius(0, 0, 14, 14), margin=ft.Margin(0, -12, 0, 0)),
            ft.Row([ft.Button("Confirm Setup  →", on_click=lambda e: start_scoring(config), style=ft.ButtonStyle(bgcolor="#FFCC21", color="#111111", padding=ft.Padding(18, 12, 18, 12))), ft.Button("Edit Setup", on_click=lambda e: show_non_stats_setup(page, home, message, start_scoring, config))], spacing=10),
        ], spacing=12), width=min(page.width - 32, 580) if page.width else 580, padding=ft.Padding(0, 20 if mobile else 32, 0, 50))
        page.scroll = None
        page.add(ft.Column([
            header,
            ft.Column([ft.Row([body], alignment=ft.MainAxisAlignment.CENTER)], expand=True, scroll=ft.ScrollMode.AUTO),
        ], expand=True, spacing=0))
    header = ft.Container(ft.Row([ft.Row([ft.Container(ft.Image(src="mark.webp", width=30 if mobile else 34, height=30 if mobile else 34), width=30 if mobile else 34, height=30 if mobile else 34, border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS), ft.Text("QUICK SCORE.", size=13 if mobile else 14, weight=ft.FontWeight.BOLD)], spacing=6 if mobile else 8), ft.Text("◉  Cricket scoring simplified", size=11) if not mobile else ft.Container()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(16 if mobile else 95, 8 if mobile else 10, 16 if mobile else 95, 8 if mobile else 10), bgcolor="#FFFFFF")
    content = ft.Container(ft.Column([
        ft.Button(
            "←  Back to home",
            on_click=lambda e: home(),
            style=ft.ButtonStyle(
                bgcolor="#FFCD1B", color="#191B15",
                padding=ft.Padding(20, 14, 20, 14),
                shape=ft.RoundedRectangleBorder(radius=12),
            ),
        ),
        ft.Row([ft.Container(ft.Text("NON-STATS MODE", size=10, weight=ft.FontWeight.BOLD), padding=ft.Padding(9, 5, 9, 5), bgcolor="#FFF1B5", border_radius=15), ft.Text("STEP 1 OF 2", size=10, weight=ft.FontWeight.BOLD, color="#64748B")], spacing=8),
        ft.Text("Match setup", size=30, weight=ft.FontWeight.W_600, color="#191B15"), ft.Text("Set your teams and match rules before the first ball.", size=14, color="#575A50"),
            ft.Container(ft.Column([ft.Container(ft.Text("Teams", size=16, weight=ft.FontWeight.BOLD, color="#695407"), bgcolor="#FFF1B7", padding=ft.Padding(12, 7, 12, 7), border_radius=100), form_row(field("Team A name", team_a), field("Team B name", team_b))], spacing=14), width=card_width, padding=20, bgcolor="#FFFFFF", border=ft.Border.all(1, "#DFE1D8"), border_radius=22),
            ft.Container(ft.Column([ft.Container(ft.Text("Match rules", size=16, weight=ft.FontWeight.BOLD, color="#695407"), bgcolor="#FFF1B7", padding=ft.Padding(12, 7, 12, 7), border_radius=100), form_row(field("Overs per innings", overs), field("Players per team", players)), form_row(field("Wide ball penalty", wide), field("No-ball penalty", noball))], spacing=14), width=card_width, padding=20, bgcolor="#FFFFFF", border=ft.Border.all(1, "#DFE1D8"), border_radius=22),
            ft.Container(ft.Column([ft.Container(ft.Text("Toss", size=16, weight=ft.FontWeight.BOLD, color="#695407"), bgcolor="#FFF1B7", padding=ft.Padding(12, 7, 12, 7), border_radius=100), form_row(field("Toss won by", toss_winner), field("Elected to", toss_decision))], spacing=14), width=card_width, padding=20, bgcolor="#FFFFFF", border=ft.Border.all(1, "#DFE1D8"), border_radius=22),
        ft.Button("Continue  →", on_click=submit, style=ft.ButtonStyle(bgcolor="#FFCC21", color="#111111", padding=ft.Padding(18, 12, 18, 12))),
    ], spacing=12), width=min(page.width - 32, 580) if page.width else 580, padding=ft.Padding(0, 20 if mobile else 32, 0, 50))
    page.scroll = None
    page.add(ft.SafeArea(ft.Column([
        header,
        ft.Column([ft.Row([content], alignment=ft.MainAxisAlignment.CENTER)], expand=True,
                  alignment=ft.MainAxisAlignment.CENTER, scroll=ft.ScrollMode.AUTO),
    ], expand=True, spacing=0), expand=True))
