from __future__ import annotations

from pathlib import Path
import threading

import PySimpleGUI as sg

from ..config_loader import load_config
from ..engine import SearchEngine
from ..events import EventType


def run_gui(config_path: str = "config/config.yaml") -> None:
    config = load_config(Path(config_path))
    theme = config.get("ui", {}).get("theme", "DefaultNoMoreNagging")
    sg.theme(theme)

    layout = [
        [sg.Text("Root Path"), sg.Input(key="-ROOT-", expand_x=True), sg.FolderBrowse()],
        [sg.Text("File Pattern"), sg.Input("*", key="-PATTERN-")],
        [sg.Text("Search String"), sg.Input("", key="-SEARCH-")],
        [sg.Button("Search", key="-SEARCH_BTN-"), sg.Button("Stop", key="-STOP_BTN-", disabled=True)],
        [sg.Text("Status:"), sg.Text("Idle", key="-STATUS-", expand_x=True)],
        [sg.Multiline(size=(110, 25), key="-RESULTS-", autoscroll=True, disabled=True, expand_x=True, expand_y=True)],
    ]

    window = sg.Window("pySearch", layout, resizable=True, finalize=True)
    engine_holder: dict[str, SearchEngine | None] = {"engine": None}

    def start_search() -> None:
        root = window["-ROOT-"].get().strip() or "."
        pattern = window["-PATTERN-"].get().strip() or "*"
        search_term = window["-SEARCH-"].get()
        extensions = set(config.get("archives", {}).get("extensions", []))

        engine = SearchEngine(root, pattern, search_term, archive_extensions=extensions)
        engine_holder["engine"] = engine

        def listener(event) -> None:
            if event.type == EventType.MATCH:
                window.write_event_value("-MATCH-", str(event.element))
            elif event.type == EventType.END:
                window.write_event_value("-DONE-", "Search finished")

        engine.add_search_engine_listener(listener)

        window["-RESULTS-"].update("")
        window["-STATUS-"].update("Searching...")
        window["-SEARCH_BTN-"].update(disabled=True)
        window["-STOP_BTN-"].update(disabled=False)

        threading.Thread(target=engine.search, daemon=True).start()

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, "Exit"):
            break
        if event == "-SEARCH_BTN-":
            start_search()
        elif event == "-STOP_BTN-":
            if engine_holder["engine"] is not None:
                engine_holder["engine"].set_stopped(True)
                window["-STATUS-"].update("Stopping...")
        elif event == "-MATCH-":
            current = window["-RESULTS-"].get()
            line = values["-MATCH-"]
            window["-RESULTS-"].update((current + "\n" + line).strip())
        elif event == "-DONE-":
            window["-STATUS-"].update(values["-DONE-"])
            window["-SEARCH_BTN-"].update(disabled=False)
            window["-STOP_BTN-"].update(disabled=True)

    window.close()


if __name__ == "__main__":
    run_gui()
