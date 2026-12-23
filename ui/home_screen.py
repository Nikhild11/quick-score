import flet as ft
from ui.shared import app_footer


def show_home(page, on_stats, on_setup):
    page.clean()
    page.padding = 0
    page.spacing = 0
    page.bgcolor = "#F8F8F4"
    page.scroll = ft.ScrollMode.AUTO

    def card(icon, tag, title, description, action, primary):
        return ft.Container(ft.Column([
            ft.Row([ft.Container(ft.Text(icon, size=24), width=48, height=48, alignment=ft.Alignment(0, 0), bgcolor="#FFCC21" if primary else "#F0F0EB", border_radius=12), ft.Text(tag, size=11, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Text(title, size=22, weight=ft.FontWeight.BOLD), ft.Text(description, color="#64748B"),
            ft.Button(f"Start {title}  →", on_click=lambda e: action(), style=ft.ButtonStyle(bgcolor="#FFCC21" if primary else "#FFFFFF", color="#111111", padding=ft.Padding(18, 14, 18, 14))),
        ], spacing=14), padding=24, bgcolor="#FFFFFF", border=ft.Border.all(1, "#E1E1D9"), border_radius=22)

    header = ft.Container(ft.Row([
        ft.Row([ft.Container(ft.Image(src="mark.webp", width=42, height=42), width=42, height=42, border_radius=12, clip_behavior=ft.ClipBehavior.ANTI_ALIAS), ft.Text("QUICK SCORE.", size=20, weight=ft.FontWeight.BOLD)], spacing=10),
        ft.Text("◉  Cricket scoring simplified"),
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.Padding(38, 16, 38, 16), bgcolor="#FFFFFF")

    hero = ft.Container(ft.Image(src="section_home.png", fit=ft.BoxFit.CONTAIN), margin=ft.Margin(38, 36, 38, 34), border_radius=28, clip_behavior=ft.ClipBehavior.ANTI_ALIAS)
    content = ft.Container(ft.Column([
        ft.Text("Choose your scoring mode", size=34, weight=ft.FontWeight.BOLD),
        ft.Text("Pick the level of detail that works for your match.", color="#64748B"),
        ft.Row([card("♙", "PLAYER TRACKING", "Stats Mode", "Track every ball with individual batting stats and a detailed match record.", on_stats, True), card("ϟ", "QUICK SCORING", "Non-Stats Mode", "Keep it simple with team-level runs, wickets, and overs. No player setup needed.", on_setup, False)], spacing=18),
    ], spacing=10), padding=ft.Padding(38, 0, 38, 38))
    page.add(header, hero, content, app_footer())
