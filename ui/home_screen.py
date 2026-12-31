import flet as ft

from ui.shared import viewport


BG, WHITE, INK = "#F5F5EF", "#FFFFFF", "#191B15"
HERO, YELLOW, MUTED, BORDER = "#171913", "#FFCD1B", "#575A50", "#DFE1D8"


def badge(label, dark=False):
    return ft.Container(ft.Text(label, size=10, weight=ft.FontWeight.BOLD,
        color="#FFE166" if dark else "#695407"),
        bgcolor="#363219" if dark else "#FFF1B7", padding=ft.Padding(12, 6, 12, 6),
        border_radius=100)


def mode_card(title, label, description, icon, action, width):
    return ft.Container(width=width, bgcolor=WHITE, border=ft.Border.all(1, BORDER),
        border_radius=22, padding=20, content=ft.Column([
            ft.Row([ft.Container(ft.Icon(icon, color=INK, size=23), width=48, height=48,
                bgcolor=YELLOW, border_radius=12, alignment=ft.Alignment(0, 0)),
                badge(label)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Column([ft.Text(title, size=23, weight=ft.FontWeight.W_600, color=INK),
                ft.Text(description, size=14, color=MUTED)], spacing=4),
            ft.Button(content=ft.Text(f"Start {title}  →", size=14, weight=ft.FontWeight.BOLD),
                height=48, bgcolor=YELLOW, color=INK,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                on_click=lambda _: action()),
        ], spacing=14))


def show_home(page, on_stats, on_setup, on_history=None):
    page.clean(); page.padding = 0; page.spacing = 0; page.bgcolor = BG
    page.scroll = ft.ScrollMode.AUTO
    mobile = viewport(page)["phone"]
    side = 16 if mobile else 28
    width = min(460, max(280, (page.width or 460) - side * 2))

    header = ft.Container(bgcolor=WHITE, padding=ft.Padding(side, 12 if mobile else 16, side, 12 if mobile else 16),
        content=ft.Row([ft.Row([
            ft.Container(ft.Image(src="mark.webp", width=40, height=40), width=40, height=40,
                border_radius=11, clip_behavior=ft.ClipBehavior.ANTI_ALIAS),
            ft.Text("QUICK SCORE.", size=19, weight=ft.FontWeight.BOLD, color=INK)], spacing=10),
            ft.IconButton(icon=ft.Icons.HISTORY, icon_color=INK, tooltip="Match history",
                          on_click=lambda e: on_history() if on_history else None)],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    # section_home.png is the complete Figma hero card. Keep it as one image so
    # its typography, spacing, artwork, and rounded corners stay exactly intact.
    hero = ft.Container(width=width, content=ft.Image(
        src="section_home.png", width=width,
        fit=ft.BoxFit.CONTAIN,
    ))

    body = ft.Container(width=width, padding=ft.Padding(0, 24, 0, 32), content=ft.Column([
        hero,
        ft.Column([ft.Text("Choose your scoring mode", size=25 if mobile else 27,
            weight=ft.FontWeight.W_600, color=INK),
            ft.Text("Pick the level of detail that works for your match.", size=14, color=MUTED)], spacing=5),
        ft.Column([
            mode_card("Stats Mode", "PLAYER TRACKING", "Track every ball with individual batting stats and a detailed match record.",
                ft.Icons.BAR_CHART, on_stats, width),
            mode_card("Quick Mode", "TEAM SCORING", "Keep a running team total with runs, wickets, and overs.",
                ft.Icons.BOLT, on_setup, width),
        ], spacing=16),
    ], spacing=20))
    page.add(ft.SafeArea(ft.Column([header, body], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=0), expand=True))
