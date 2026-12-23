import flet as ft


def app_footer():
    return ft.Container(
        ft.Row([
            ft.Text("Quick Score", size=11, weight=ft.FontWeight.BOLD, color="#334155"),
            ft.Text("Match data stays in this tab until you refresh.", size=11, color="#64748B"),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        width=float("inf"),
        height=52,
        padding=ft.Padding(38, 0, 38, 0),
        alignment=ft.Alignment(0, 0),
        bgcolor="#FFFFFF",
        border=ft.Border(top=ft.BorderSide(1, "#E1E1D9")),
    )
