import flet as ft
from core.match_engine import MatchState
from core.match_service import MatchService
from ui.shared import viewport


def show_scoring_screen(page, config, home, setup):
    page.clean()
    page.padding = 0
    page.spacing = 0
    page.bgcolor = "#F8F8F4"
    page.scroll = ft.ScrollMode.HIDDEN
    mode = viewport(page)
    mobile = mode["phone"]
    state = MatchState()
    match_service = MatchService()
    pending = {"value": None}
    innings = {"number": 1, "first_runs": None}
    previous_over = {"value": None}
    dialogs = {"first": False, "result": False}
    toss_batting_first = config["toss_winner"] if config["toss_decision"] == "bat" else (
        config["team_b"] if config["toss_winner"] == config["team_a"] else config["team_a"]
    )
    chasing_team = config["team_b"] if toss_batting_first == config["team_a"] else config["team_a"]
    match_id, innings_id = match_service.start_quick_match(config, toss_batting_first)

    def complete():
        return ((innings["number"] == 2 and innings["first_runs"] is not None
                 and state.runs >= innings["first_runs"] + 1)
                or state.wickets >= config["max_wickets"]
                or state.balls >= config["overs"] * 6)

    def ball_control(ball):
        return ft.Container(
            ft.Text(ball, weight=ft.FontWeight.BOLD, color="white"), width=46, height=46,
            alignment=ft.Alignment(0, 0), border_radius=23,
            bgcolor=("#DC2626" if ball == "W" else
                     "#FACC15" if ball.startswith(("wd", "NB")) else
                     "#22C55E" if ball in ("4", "6") else "#173B66"),
        )

    def visible_balls():
        current = state.balls // 6 if state.balls and state.balls % 6 == 0 else max(0, (state.balls - 1) // 6)
        shown = current - 1 if complete() and state.balls % 6 == 0 else current
        if previous_over["value"] is not None:
            return previous_over["value"]
        return [item["display"] for item in state.deliveries if item["over"] == shown]

    def update_delivery_row():
        delivery_column.controls.clear()
        balls = visible_balls()
        for start in range(0, len(balls), 6):
            delivery_column.controls.append(ft.Row(
                [ball_control(ball) for ball in balls[start:start + 6]], spacing=8
            ))
        delivery_container.height = max(54, len(delivery_column.controls) * 54)

    def update_controls():
        finished = complete()
        score_text.value = f"{state.runs}/{state.wickets}"
        overs_text.value = f"{state.overs()} / {config['overs']} overs"
        batting_team = toss_batting_first if innings["number"] == 1 else (
            config["team_b"] if toss_batting_first == config["team_a"] else config["team_a"]
        )
        innings_text.value = f"LIVE SCOREBOARD · INNINGS {innings['number']}"
        batting_text.value = batting_team
        opposition_text.value = f"vs {chasing_team if innings['number'] == 1 else toss_batting_first} · Non-Stats Mode"
        status_text.value = "INNINGS COMPLETED" if finished else "Innings in progress"
        status_text.color = "#15803D" if finished else "#64748B"
        heading_text.value = {
            "wide": "SELECT ADDITIONAL RUNS FOR WIDE",
            "noball": "SELECT ADDITIONAL RUNS FOR NO-BALL",
            "grant": "GRANT WITHOUT BALL - SELECT RUNS",
        }.get(pending["value"], "RUNS")
        target_text.visible = innings["number"] == 2
        if target_text.visible:
            target_text.value = (f"Target: {innings['first_runs'] + 1} · "
                                 f"{max(innings['first_runs'] + 1 - state.runs, 0)} runs needed from "
                                 f"{max(config['overs'] * 6 - state.balls, 0)} balls")
        over_text.value = f"OVER {state.balls // 6 if finished and state.balls % 6 == 0 else state.balls // 6 + 1}"
        previous_button.visible = previous_over["value"] is not None or state.balls // 6 > 0
        previous_button.content = "Current over" if previous_over["value"] is not None else "Previous over"
        update_delivery_row()
        viewing_previous = previous_over["value"] is not None
        for button in run_buttons:
            button.disabled = finished or viewing_previous
        for button in extra_buttons:
            button.disabled = finished or pending["value"] is not None or viewing_previous
        wicket_button.disabled = finished or pending["value"] is not None or viewing_previous
        undo_button.disabled = not state.history or viewing_previous
        cancel_button.visible = pending["value"] is not None
        cancel_button.disabled = viewing_previous

    def show_previous_over(e):
        current = state.balls // 6 if state.balls and state.balls % 6 == 0 else max(0, (state.balls - 1) // 6)
        previous_over["value"] = [item["display"] for item in state.deliveries if item["over"] == current - 1]
        update_controls(); page.update()

    def show_current_over(e):
        previous_over["value"] = None
        update_controls(); page.update()

    def toggle_over(e):
        if previous_over["value"] is not None:
            show_current_over(e)
        else:
            show_previous_over(e)

    def score(r):
        if complete():
            return
        action = pending["value"]
        if action == "wide":
            state.record(runs=r, kind="wide", legal=False, display=f"wd+{r}" if r else "wd", penalty=config["wide_penalty"])
        elif action == "noball":
            state.record(runs=r, kind="noball", legal=False, display=f"NB+{r}" if r else "NB", penalty=config["no_ball_penalty"])
        elif action == "grant":
            state.record(runs=r, kind="grant", legal=False, display=f"GB+{r}")
        else:
            state.record(runs=r, display=str(r))
        match_service.save_delivery(match_id, innings_id, state, state.deliveries[-1], action or "normal")
        pending["value"] = None
        update_controls(); page.update(); show_completion_dialog()

    def select_action(action):
        if not complete() and pending["value"] is None:
            pending["value"] = action
            update_controls(); page.update()

    def cancel_action(e):
        pending["value"] = None
        update_controls(); page.update()

    def wicket(e):
        if complete():
            return
        state.record_wicket()
        match_service.save_delivery(match_id, innings_id, state, state.deliveries[-1], "wicket")
        update_controls(); page.update(); show_completion_dialog()

    def undo():
        if state.undo():
            match_service.undo_last_delivery(match_id, innings_id, state)
        update_controls(); page.update()

    def undo_first(e):
        page.pop_dialog()
        if state.undo():
            match_service.undo_last_delivery(match_id, innings_id, state)
        dialogs["first"] = False
        update_controls(); page.update()

    def undo_result(e):
        page.pop_dialog()
        if state.undo():
            match_service.undo_last_delivery(match_id, innings_id, state)
            match_service.reopen_match(match_id)
        dialogs["result"] = False
        update_controls(); page.update()

    def start_second(e):
        nonlocal innings_id
        if innings["number"] != 1 or not complete():
            return
        page.pop_dialog()
        innings["first_runs"] = state.runs
        match_service.complete_innings(innings_id, state)
        innings["number"] = 2
        innings_id = match_service.start_innings(match_id, 2, chasing_team)
        state.runs = state.wickets = state.balls = 0
        state.deliveries.clear(); state.history.clear()
        pending["value"] = None; previous_over["value"] = None; dialogs["first"] = False
        update_controls(); page.update()

    def result_card():
        if state.runs == innings["first_runs"]:
            winner, margin = "MATCH TIED!", "Both teams scored the same number of runs."
        elif state.runs > innings["first_runs"]:
            winner, margin = f"{chasing_team} WON THE MATCH!", "Won by reaching the target."
        else:
            winner, margin = f"{toss_batting_first} WON THE MATCH!", f"Won by {innings['first_runs'] - state.runs} runs."
        return ft.Column([
            ft.Text("MATCH RESULT", size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            ft.Text(winner, size=22, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            ft.Text(margin, text_align=ft.TextAlign.CENTER),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12)

    def show_completion_dialog():
        if not complete():
            return
        if innings["number"] == 1 and not dialogs["first"]:
            dialogs["first"] = True
            page.show_dialog(ft.AlertDialog(
                modal=True, bgcolor="#FFFFFF", title=ft.Text("First innings completed", size=20, weight=ft.FontWeight.BOLD),
                content=ft.Container(ft.Column([
                    ft.Text(f"{chasing_team} target", size=13, color="#715A00"),
                    ft.Text(str(state.runs + 1), size=38, weight=ft.FontWeight.BOLD),
                    ft.Text("runs to win", size=13, color="#715A00"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4), width=320, height=105, alignment=ft.Alignment(0, 0)),
                actions=[ft.Button("Undo", on_click=undo_first), ft.Button("Start 2nd Innings", on_click=start_second,
                                  style=ft.ButtonStyle(bgcolor="#FFCC21", color="#11140F"))],
            ))
        elif innings["number"] == 2 and not dialogs["result"]:
            dialogs["result"] = True
            match_service.complete_innings(innings_id, state)
            match_service.complete_match(match_id)
            page.show_dialog(ft.AlertDialog(
                modal=True, bgcolor="#FFFFFF", title=ft.Text("Match result", size=20, weight=ft.FontWeight.BOLD),
                content=ft.Container(result_card(), width=320, height=120, alignment=ft.Alignment(0, 0)),
                actions=[ft.Button("Undo", on_click=undo_result), ft.Button("Back to Home", on_click=lambda e: (page.pop_dialog(), home()),
                                  style=ft.ButtonStyle(bgcolor="#FFCC21", color="#11140F"))],
            ))

    score_text = ft.Text("0/0", size=42, weight=ft.FontWeight.BOLD, color="#FFCC21")
    overs_text = ft.Text(f"0.0 / {config['overs']} overs", size=10, color="#FFFFFF")
    target_text = ft.Text("", size=11, weight=ft.FontWeight.BOLD, color="#FFCC21", visible=False)
    innings_text = ft.Text("LIVE SCOREBOARD · INNINGS 1", size=10, weight=ft.FontWeight.BOLD, color="#FFCC21")
    batting_text = ft.Text(toss_batting_first, size=22, weight=ft.FontWeight.BOLD, color="#FFFFFF")
    opposition_text = ft.Text(f"vs {chasing_team} · Non-Stats Mode", size=10, color="#FFFFFF")
    status_text = ft.Text("Innings in progress", color="#64748B")
    heading_text = ft.Text("RUNS", size=18, weight=ft.FontWeight.BOLD)
    over_text = ft.Text("OVER 1", size=18, weight=ft.FontWeight.BOLD)
    delivery_column = ft.Column(spacing=8)
    delivery_container = ft.Container(delivery_column, height=54)
    previous_button = ft.Button("Previous over", visible=False, on_click=toggle_over)
    run_buttons = [ft.Button(str(r), width=(max(48, (min(page.width - 32, 580) - 18) // 4) if mobile else max(48, (min(page.width - 32, 580) - 30) // 6) if mode["tablet"] else None), height=52, on_click=lambda e, r=r: score(r), style=ft.ButtonStyle(padding=ft.Padding(0, 0, 0, 0))) for r in range(11)]
    extra_buttons = [ft.Button("Wide", on_click=lambda e: select_action("wide")), ft.Button("No-ball", on_click=lambda e: select_action("noball")), ft.Button("Grant Without Ball", on_click=lambda e: select_action("grant"))]
    wicket_button = ft.Button("Wicket", on_click=wicket)
    undo_button = ft.Button("Undo", on_click=lambda e: undo())
    cancel_button = ft.Button("Cancel Selection", on_click=cancel_action, visible=False)

    header = ft.Container(ft.Row([
        ft.Row([ft.Container(ft.Image(src="mark.webp", width=34, height=34), width=34, height=34, border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS), ft.Text("QUICK SCORE.", size=14, weight=ft.FontWeight.BOLD)], spacing=8),
        ft.Text("Cricket scoring simplified", size=11) if not mobile else ft.Container(),
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(16 if mobile else 95, 10, 16 if mobile else 95, 10), bgcolor="#FFFFFF")
    scoreboard = ft.Container(ft.Column([
        ft.Row([ft.Column([innings_text, batting_text, opposition_text], spacing=3, expand=True), ft.Column([score_text, overs_text], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=0)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), target_text,
    ], spacing=8), padding=ft.Padding(18, 14, 18, 14), bgcolor="#11140F", border_radius=16)
    scoreboard_column = ft.Column([scoreboard, status_text, ft.Row([over_text, previous_button], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), delivery_container, heading_text, ft.Row(run_buttons, wrap=True, spacing=6, run_spacing=6), ft.Text("EXTRAS & MATCH ACTIONS", size=18, weight=ft.FontWeight.BOLD), ft.Row(extra_buttons, wrap=True), ft.Row([wicket_button, undo_button, ft.Button("Back to Home", on_click=lambda e: home())], wrap=True), cancel_button, ft.Container()], spacing=12, width=min(page.width - 32, 580))
    page.add(ft.SafeArea(ft.Column([header, ft.Column([ft.Row([scoreboard_column], alignment=ft.MainAxisAlignment.CENTER)], expand=True, scroll=ft.ScrollMode.AUTO)], expand=True, spacing=0), expand=True))
    update_controls()
