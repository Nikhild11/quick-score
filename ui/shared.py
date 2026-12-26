import flet as ft


def viewport(page):
    width = page.width or 0
    return {"width": width, "phone": width < 640, "tablet": 640 <= width < 1024, "wide": width >= 1024}


def app_footer(page):
    mobile = bool(page.width and page.width < 600)
    content = ft.Column([
        ft.Text("Quick Score", size=11, weight=ft.FontWeight.BOLD, color="#334155"),
        ft.Text("Match data stays in this tab until you refresh.", size=10, color="#64748B"),
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2) if mobile else ft.Row([
        ft.Text("Quick Score", size=11, weight=ft.FontWeight.BOLD, color="#334155"),
        ft.Text("Match data stays in this tab until you refresh.", size=11, color="#64748B"),
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
    return ft.Container(content, width=float("inf"), expand=True,
                       height=58 if mobile else 52,
                       padding=ft.Padding(16 if mobile else 38, 0, 16 if mobile else 38, 0),
                       alignment=ft.Alignment(0, 0), bgcolor="#FFFFFF",
                       border=ft.Border(top=ft.BorderSide(1, "#E1E1D9")))
