import flet as ft
import logging
from ui.home_screen import show_home
from ui.setup_screen import show_non_stats_setup
from ui.scoring_screen import show_scoring_screen
from ui.intro_screen import show_intro
from ui.history_screen import show_history


def main(page: ft.Page):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    page.title = "Quick Score"
    page.window.icon = "icon.png"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.bgcolor = "#F5F7FA"
    page.scroll = ft.ScrollMode.AUTO

    def home():
        show_home(page, stats_message, setup, history)

    def history():
        show_history(page, home)

    def message(text):
        page.clean()
        page.add(ft.Column([ft.Text(text, size=18), ft.Button("Back to Home", on_click=lambda e: home())], spacing=15))

    def stats_message():
        message("Stats Mode will be developed in a later milestone.")

    def setup():
        show_non_stats_setup(page, home, message,
                             lambda config: show_scoring_screen(page, config, home, setup))

    show_intro(page, home)
