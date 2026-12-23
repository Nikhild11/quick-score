import flet as ft


def app_footer():
    return ft.Container(ft.Row([
        ft.Text("◉  Quick Score", size=11, color="#334155"),
        ft.Text("Match data stays in this tab until you refresh.", size=11, color="#64748B"),
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(86, 18, 86, 18), bgcolor="#F8F8F4", border=ft.Border(top=ft.BorderSide(1, "#E1E1D9")))
