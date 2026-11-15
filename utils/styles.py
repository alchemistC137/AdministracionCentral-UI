"""Carga de hojas de estilo locales."""

from pathlib import Path

from nicegui import ui


def add_stylesheet(name: str) -> None:
    css = (Path(__file__).parent / name).read_text(encoding='utf-8')
    ui.add_head_html(f'<style>{css}</style>')
