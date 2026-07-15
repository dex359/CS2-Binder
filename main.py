import asyncio
import sys

from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, RichLog, Label, RadioButton
from textual.binding import Binding


from bootstrap import cfg, load_config, save_config, log, init_logging




def make_loguru_sink(widget):
    # loguru sink that writes colorized (ANSI) messages into a RichLog.
    def sink(message):
        widget.write(Text.from_ansi(str(message)))
        #print(repr(Text.from_ansi(str(message))))
    return sink






# ---------------------------------------------------------------------------
# Главный экран: состояние сверху, лог по центру, футер с хоткеями
# ---------------------------------------------------------------------------
class MainScreen(Screen):
    BINDINGS = [
        Binding("x", "app.quit", "Exit"),
        Binding("s", "open_settings", "Settings"),
        Binding("r", "open_raw", "Raw info"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Static("Game: ...\nPlayer: ...", id="state_content"),
            id="state_container",
        )
        yield RichLog(id="log", highlight=True, markup=True)
        yield Footer()

    def action_open_settings(self) -> None:
        self.app.push_screen(SettingsScreen())

    def action_open_raw(self) -> None:
        self.app.push_screen(RawInfoScreen())

    def on_mount(self, event: events.Mount) -> None:

        init_logging(make_loguru_sink(self.query_one("#log")), cfg["logging"]["debug"], cfg["logging"]["to_file"])


# ---------------------------------------------------------------------------
# Raw GSI: чёрное поле с обновляемым JSON, футер только с exit
# ---------------------------------------------------------------------------
class RawInfoScreen(Screen):
    BINDINGS = [
        Binding("x", "close", "Exit to main"),
    ]

    def compose(self) -> ComposeResult:
        yield Static("", id="raw_content")
        yield Footer()

    def update_raw(self, raw_json: str) -> None:
        self.query_one("#raw_content", Static).update(raw_json)

    def action_close(self) -> None:
        self.app.pop_screen()


# ---------------------------------------------------------------------------
# Настройки: вертикальный список пар "надпись — радиокнопка", футер save/exit
# ---------------------------------------------------------------------------
class SettingsScreen(Screen):
    BINDINGS = [
        Binding("s", "save", "Save and exit"),
        Binding("x", "discard", "Exit without saving"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="settings_container"):
            with Horizontal(classes="setting_row"):
                yield Label("Option one")
                yield RadioButton(id="option_one")
            with Horizontal(classes="setting_row"):
                yield Label("Option two")
                yield RadioButton(id="option_two")
            with Horizontal(classes="setting_row"):
                yield Label("Option three")
                yield RadioButton(id="option_three")
        yield Footer()

    def action_save(self) -> None:
        # тут читать значения радиокнопок и сохранять в конфиг
        self.app.pop_screen()

    def action_discard(self) -> None:
        self.app.pop_screen()


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
class CS2Binder(App):
    CSS_PATH = "app.tcss"
    TITLE = "CS2-Binder"

    async def on_mount(self):
        await self.push_screen(MainScreen())

        log.info("App started")
        log.debug("Debug logging enabled")
        log.warning("Warning logging enabled")


if __name__ == "__main__":
    load_config()
    CS2Binder().run()