"""Landing page de la aplicación"""

import logging
from datetime import date

from nicegui import ui, run

from services.api.endpoints.users import users_api
from utils.branding import apply_brand, brand_icon, brand_logo
from utils.constants import APP_TITLE, APP_VERSION
from utils.styles import add_stylesheet
from utils.themes import create_theme_toggle, init_dark_mode

PRINCIPLES = [
    ('gavel', 'Solo fuentes oficiales',
     'Responde con el BOE y los manuales de la Agencia Tributaria, sin opiniones ni fuentes no contrastadas.'),
    ('menu_book', 'Cada dato, con su cita',
     'Indica de qué documento y de qué página sale cada respuesta para que puedas comprobarla.'),
    ('verified_user', 'Si no lo sabe, lo dice',
     'Cuando la documentación no basta, lo reconoce en lugar de inventar una respuesta.'),
]


async def probar_api():
    try:
        result = await run.io_bound(users_api.hello_world)
        ui.notify(f"API responde: {result}", type="positive")
    except Exception:
        logging.getLogger(__name__).exception('Error llamando API')
        ui.notify('No se pudo contactar con el API en este momento.', type='negative')


def create_landing_page():
    """Crea la landing page"""
    dark_mode = init_dark_mode()
    apply_brand(dark_mode)
    add_stylesheet('landing.css')

    with ui.header().classes('landing-header'):
        with ui.row().classes('landing-container landing-nav'):
            brand_logo(classes='landing-logo')
            with ui.row().classes('landing-nav-actions'):
                create_theme_toggle(dark_mode)
                ui.button('Iniciar sesión', icon='login', color=None) \
                    .props('unelevated no-caps').classes('ac-button-primary') \
                    .on('click', lambda: ui.navigate.to('/login'))

    with ui.column().classes('landing-page'):
        with ui.element('section').classes('landing-container landing-hero'):
            with ui.column().classes('landing-hero-copy'):
                ui.label('Asistente de trámites').classes('ac-eyebrow')
                ui.label('Tus trámites, paso a paso.').classes('ac-title landing-hero-title')
                ui.label(
                    'Administración Central te acompaña en tus trámites, empezando por la declaración '
                    'de la renta. Responde solo con documentos oficiales y te dice de qué documento '
                    'y página sale cada dato. Si no lo sabe, lo dice.'
                ).classes('ac-lead')
                with ui.row().classes('landing-hero-actions'):
                    ui.button('Comenzar ahora', color=None) \
                        .props('unelevated no-caps icon-right=arrow_forward').classes('ac-button-primary') \
                        .on('click', lambda: ui.navigate.to('/login'))
                    ui.button('Ver demo', icon='play_circle_outline', color=None) \
                        .props('flat no-caps').classes('ac-button-secondary') \
                        .on_click(probar_api)

            with ui.column().classes('landing-examples'):
                with ui.column().classes('landing-example'):
                    ui.label('Ejemplo de consulta').classes('ac-eyebrow')
                    ui.label('¿Hasta cuándo se puede presentar la renta?').classes('ac-title landing-example-title')
                    ui.html(
                        'La Renta 2025 se pudo presentar del <strong>8 de abril al 30 de junio de 2026</strong>, '
                        'ambos inclusive.', sanitize=False,
                    ).classes('landing-example-text')
                    ui.label('Fuente: Orden HAC/277/2026, art. 7, pág. 12').classes('ac-source')
                with ui.column().classes('landing-example landing-example-dark'):
                    ui.label('Sin información suficiente').classes('ac-eyebrow')
                    ui.label('¿Cuánto cuesta renovar el pasaporte?').classes('ac-title landing-example-title')
                    ui.label('No tengo información suficiente en la documentación para responder a esa pregunta.') \
                        .classes('landing-example-text')
                    ui.label('Sin fuente: no se inventa nada').classes('ac-source')
                ui.label('Ejemplos ilustrativos').classes('landing-example-note')

        with ui.element('section').classes('landing-container landing-principles'):
            with ui.column().classes('landing-section-heading'):
                ui.label('Cómo trabaja').classes('ac-eyebrow')
                ui.label('Respuestas que puedes comprobar').classes('ac-title landing-section-title')
            with ui.element('div').classes('landing-principles-grid'):
                for icon, title, text in PRINCIPLES:
                    with ui.column().classes('landing-principle'):
                        with ui.element('div').classes('landing-principle-icon'):
                            ui.icon(icon)
                        ui.label(title).classes('landing-principle-title')
                        ui.label(text).classes('landing-principle-text')

        with ui.element('section').classes('landing-container'):
            with ui.row().classes('landing-cta'):
                with ui.column().classes('landing-cta-copy'):
                    ui.label('Empieza por tu declaración de la renta').classes('ac-title landing-cta-title')
                    ui.label('Pregunta en lenguaje natural y recibe la respuesta con su fuente oficial.') \
                        .classes('landing-cta-text')
                ui.button('Comenzar ahora', color=None) \
                    .props('unelevated no-caps icon-right=arrow_forward').classes('ac-button-primary') \
                    .on('click', lambda: ui.navigate.to('/login'))

        with ui.element('footer').classes('landing-container landing-footer'):
            with ui.row().classes('landing-footer-brand'):
                brand_icon('landing-footer-icon')
                ui.label(f'© {date.today().year} {APP_TITLE}')
                ui.label(f'v{APP_VERSION}').classes('landing-version')
            with ui.row().classes('landing-footer-links'):
                for link in ('Términos', 'Privacidad', 'Contacto'):
                    ui.button(link, color=None).props('flat dense no-caps').classes('ac-link landing-footer-link')
