"""Identidad corporativa: colores, tipografías y logotipos."""

from pathlib import Path

from nicegui import ui

from utils.styles import add_stylesheet
from utils.themes import get_theme_css

ASSETS_DIR = Path(__file__).parent / 'assets'
ASSETS_URL = '/brand'
FAVICON = ASSETS_DIR / 'favicon.png'

NAVY = '#0F172A'
BLUE = '#1A73E8'
BLUE_DARK_MODE = '#4285F4'
BLUE_LIGHT = '#BBD3FB'
WHITE = '#FFFFFF'

LOGO_ALT = 'Administración Central'


def apply_brand(dark_mode) -> None:
    """Aplica paleta, tipografías y estilos base de la marca a la página actual."""
    ui.colors(primary=BLUE, secondary=NAVY, accent=BLUE_DARK_MODE, dark=NAVY, dark_page='#0B1220')
    ui.add_head_html(get_theme_css(bool(dark_mode.value)))
    add_stylesheet('brand.css')


def brand_logo(variant: str = 'auto', classes: str = '') -> None:
    """Logotipo horizontal.

    Los PNG tienen fondo opaco (blanco o azul marino), así que deben ir sobre
    superficies de ese mismo color. ``auto`` alterna según el modo de color.
    """
    with ui.element('div').classes(f'brand-logo brand-logo-{variant} {classes}'):
        if variant in ('auto', 'light'):
            ui.element('img').props(f'src={ASSETS_URL}/logo-ac-light.png alt="{LOGO_ALT}"').classes('brand-logo-light')
        if variant in ('auto', 'dark'):
            ui.element('img').props(f'src={ASSETS_URL}/logo-ac-dark.png alt="{LOGO_ALT}"').classes('brand-logo-dark')


def brand_icon(classes: str = '') -> None:
    """Isotipo de la marca (fondo transparente)."""
    ui.element('img').props(f'src={ASSETS_URL}/logo-ac-icon.png alt="{LOGO_ALT}"').classes(f'brand-icon-img {classes}')
