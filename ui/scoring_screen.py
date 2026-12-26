import flet as ft
from core.match_engine import MatchState
from ui.shared import viewport


def show_scoring_screen(page, config, home, setup):
    page.padding = 0
    page.spacing = 0
    page.bgcolor = "#F8F8F4"
    page.scroll = ft.ScrollMode.HIDDEN
    mode = viewport(page)
    mobile = mode["phone"]
    state = MatchState()
    pending_action = {"value": None}
    innings = {"number": 1, "first_runs": None}
    previous_over_view = {"value": None}
    toss_batting_first = config["toss_winner"] if config["toss_decision"] == "bat" else (config["team_b"] if config["toss_winner"] == config["team_a"] else config["team_a"])
    chasing_team = config["team_b"] if toss_batting_first == config["team_a"] else config["team_a"]
    dialogs = {"first_innings": False, "result": False}
    def complete():
        target_reached = (innings["number"] == 2 and innings["first_runs"] is not None
                          and state.runs >= innings["first_runs"] + 1)
        return target_reached or state.wickets >= config['max_wickets'] or state.balls >= config['overs'] * 6
    def render():
        page.clean(); done = complete()
        def score(r):
            if done: return
            action = pending_action["value"]
            state.save()
            over_number = state.balls // 6
            if action == "wide":
                total = config["wide_penalty"] + r
                display = f"wd+{r}" if r else "wd"
                state.record(runs=r, kind="wide", legal=False, display=display, penalty=config["wide_penalty"])
            elif action == "noball":
                display = f"NB+{r}" if r else "NB"
                state.record(runs=r, kind="noball", legal=False, display=display, penalty=config["no_ball_penalty"])
            elif action == "grant":
                state.record(runs=r, kind="grant", legal=False, display=f"GB+{r}")
            else:
                state.record(runs=r, display=str(r))
            pending_action["value"] = None
            render()
        def select_action(action):
            if not done and pending_action["value"] is None:
                pending_action["value"] = action
                render()
        def cancel_action(e):
            pending_action["value"] = None
            render()
        def start_second_innings(e):
            if innings["number"] != 1 or not complete(): return
            page.pop_dialog()
            innings["first_runs"] = state.runs
            innings["number"] = 2
            state.runs = state.wickets = state.balls = 0
            state.deliveries.clear(); state.history.clear()
            pending_action["value"] = None
            dialogs["first_innings"] = False
            render()
        def wicket(e):
            if done: return
            state.record_wicket()
            render()
        action = pending_action["value"]
        # Start a fresh ball-by-ball row as soon as an over is complete.
        # This keeps the previous over in the match history while leaving the
        # new over visibly empty until its first delivery is recorded.
        current_over = state.balls // 6 if state.balls and state.balls % 6 == 0 else max(0, (state.balls - 1) // 6)
        visible_over = current_over - 1 if done and state.balls % 6 == 0 else current_over
        selected_balls = (previous_over_view["value"]
                          if previous_over_view["value"] is not None else
                          [item["display"] for item in state.deliveries if item["over"] == visible_over])
        delivery_rows = []
        for row_start in range(0, len(selected_balls), 6):
            delivery_rows.append(ft.Row([
                ft.Container(
                    content=ft.Text(ball, weight=ft.FontWeight.BOLD, color="white"),
                    width=46, height=46, alignment=ft.Alignment(0, 0),
                    border_radius=23,
                    bgcolor=(
                        "#DC2626" if ball == "W"
                        else "#FACC15" if ball.startswith(("wd", "NB"))
                        else "#22C55E" if ball in ("4", "6")
                        else "#173B66"
                    ),
                )
                for ball in selected_balls[row_start:row_start + 6]
            ], spacing=8))
        def show_previous_over(e):
            previous_over_view["value"] = [
                item["display"] for item in state.deliveries
                if item["over"] == current_over - 1
            ]
            render()
        def show_current_over(e):
            previous_over_view["value"] = None
            render()
        def result_card():
            if state.runs == innings["first_runs"]:
                winner, margin = "MATCH TIED!", "Both teams scored the same number of runs."
            elif state.runs > innings["first_runs"]:
                winner, margin = f"{chasing_team} WON THE MATCH!", "Won by reaching the target."
            else:
                winner, margin = f"{toss_batting_first} WON THE MATCH!", f"Won by {innings['first_runs'] - state.runs} runs."
            return ft.Column([
                ft.Text("🏆 MATCH RESULT", size=20, weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER),
                ft.Text(winner, size=22, weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER),
                ft.Text(margin, text_align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12)
        def undo_from_result(e):
            page.pop_dialog()
            state.undo()
            dialogs["result"] = False
            render()
        def undo_from_first_innings(e):
            page.pop_dialog()
            state.undo()
            dialogs["first_innings"] = False
            render()
        heading = {
            "wide": "SELECT ADDITIONAL RUNS FOR WIDE",
            "noball": "SELECT ADDITIONAL RUNS FOR NO-BALL",
            "grant": "GRANT WITHOUT BALL - SELECT RUNS",
        }.get(action, "RUNS")
        batting_team = toss_batting_first if innings["number"] == 1 else (config['team_b'] if toss_batting_first == config['team_a'] else config['team_a'])
        target_text = (
            ft.Text(
                f"Target: {innings['first_runs'] + 1} · {max(innings['first_runs'] + 1 - state.runs, 0)} runs needed from {max(config['overs'] * 6 - state.balls, 0)} balls",
                size=11, weight=ft.FontWeight.BOLD, color="#FFCC21"
            )
            if innings["number"] == 2 else None
        )
        header = ft.Container(ft.Row([
            ft.Row([ft.Container(ft.Image(src="mark.webp", width=34, height=34), width=34, height=34, border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS), ft.Text("QUICK SCORE.", size=14, weight=ft.FontWeight.BOLD)], spacing=8),
            ft.Text("◉  Cricket scoring simplified", size=11) if not mobile else ft.Container(),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(16 if mobile else 95, 10, 16 if mobile else 95, 10), bgcolor="#FFFFFF")
        scoreboard = ft.Column([
            ft.Container(ft.Column([ft.Row([
                ft.Column([
                    ft.Text(f"•  LIVE SCOREBOARD  ·  INNINGS {innings['number']}", size=10, weight=ft.FontWeight.BOLD, color="#FFCC21"),
                    ft.Text(batting_team, size=22, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    ft.Text(f"vs {chasing_team if innings['number'] == 1 else toss_batting_first} · Non-Stats Mode", size=10, color="#FFFFFF"),
                ], spacing=3, expand=True),
                ft.Column([
                    ft.Text(f"{state.runs}/{state.wickets}", size=42, weight=ft.FontWeight.BOLD, color="#FFCC21"),
                    ft.Text(f"{state.overs()} / {config['overs']} overs", size=10, color="#FFFFFF"),
                ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=0),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), target_text if target_text is not None else ft.Container(height=0)], spacing=8), padding=ft.Padding(18, 14, 18, 14), bgcolor="#11140F", border_radius=16),
            ft.Text('INNINGS COMPLETED' if done else 'Innings in progress', color='#15803D' if done else '#64748B'),
            ft.Row([
                ft.Text(
                    f"OVER {state.balls // 6 if done and state.balls % 6 == 0 else state.balls // 6 + 1}",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Button(
                    "Current over" if previous_over_view["value"] is not None else "Previous over",
                    visible=current_over > 0 or previous_over_view["value"] is not None,
                    on_click=show_current_over if previous_over_view["value"] is not None else show_previous_over,
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            # Keep the first delivery-row space visible before any run is entered.
            # This prevents RUNS from moving when the first delivery is added.
            ft.Container(
                ft.Column(delivery_rows, spacing=8),
                height=max(54, len(delivery_rows) * 54),
            ),
            ft.Text(heading, size=18, weight=ft.FontWeight.BOLD),
            ft.Row([ft.Button(str(r), width=(max(48, (min(page.width - 32, 580) - 18) // 4) if mode["phone"] else
                                      max(48, (min(page.width - 32, 580) - 30) // 6) if mode["tablet"] else None),
                              height=52,
                              disabled=done or previous_over_view["value"] is not None, on_click=lambda e, r=r: score(r),
                              style=ft.ButtonStyle(padding=ft.Padding(0, 0, 0, 0)))
                    for r in range(11)], wrap=True, spacing=6, run_spacing=6),
            ft.Text('EXTRAS & MATCH ACTIONS', size=18, weight=ft.FontWeight.BOLD),
            ft.Row([
                ft.Button('Wide', disabled=done or action is not None or previous_over_view["value"] is not None, on_click=lambda e: select_action('wide')),
                ft.Button('No-ball', disabled=done or action is not None or previous_over_view["value"] is not None, on_click=lambda e: select_action('noball')),
                ft.Button('Grant Without Ball', disabled=done or action is not None or previous_over_view["value"] is not None, on_click=lambda e: select_action('grant')),
            ], wrap=True),
            ft.Row([ft.Button('Wicket', disabled=done or action is not None or previous_over_view["value"] is not None, on_click=wicket), ft.Button('Undo', disabled=not state.history or previous_over_view["value"] is not None, on_click=lambda e: (state.undo(), render())), ft.Button('Back to Home', on_click=lambda e: home())], wrap=True),
            ft.Button('Cancel Selection', disabled=previous_over_view["value"] is not None, on_click=cancel_action) if action is not None else ft.Container(),
            ft.Container(),
        ], spacing=12, width=min(page.width - 32, 580) if page.width else 580)
        page.scroll = None
        page.add(ft.SafeArea(ft.Column([
            header,
            ft.Column([ft.Row([scoreboard], alignment=ft.MainAxisAlignment.CENTER)], expand=True, scroll=ft.ScrollMode.AUTO),
        ], expand=True, spacing=0), expand=True))
        if done and innings["number"] == 1 and not dialogs["first_innings"]:
            dialogs["first_innings"] = True
            page.show_dialog(ft.AlertDialog(
                modal=True,
                bgcolor="#FFFFFF",
                title=ft.Text('First innings completed', size=20, weight=ft.FontWeight.BOLD, color="#11140F"),
                content=ft.Container(
                    ft.Column([
                        ft.Text(f"{chasing_team} target", size=13, color="#715A00"),
                        ft.Text(str(state.runs + 1), size=38, weight=ft.FontWeight.BOLD, color="#11140F"),
                        ft.Text("runs to win", size=13, color="#715A00"),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                    width=320,
                    height=105,
                    alignment=ft.Alignment(0, 0),
                ),
                actions=[
                    ft.Button('Undo', on_click=undo_from_first_innings),
                    ft.Button('Start 2nd Innings', on_click=start_second_innings, style=ft.ButtonStyle(bgcolor="#FFCC21", color="#11140F")),
                ],
            ))
        elif done and innings["number"] == 2 and not dialogs["result"]:
            dialogs["result"] = True
            page.show_dialog(ft.AlertDialog(
                modal=True,
                bgcolor="#FFFFFF",
                title=ft.Text('Match result', size=20, weight=ft.FontWeight.BOLD, color="#11140F"),
                content=ft.Container(
                    result_card(),
                    width=320,
                    height=120,
                    alignment=ft.Alignment(0, 0),
                ),
                actions=[
                    ft.Button('Undo', on_click=undo_from_result),
                    ft.Button('Back to Home', on_click=lambda e: (page.pop_dialog(), home()), style=ft.ButtonStyle(bgcolor="#FFCC21", color="#11140F")),
                ],
            ))
    render()
