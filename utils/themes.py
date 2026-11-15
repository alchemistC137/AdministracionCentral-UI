"""Gestión de temas claro/oscuro"""

from nicegui import ui, app

LIGHT_THEME = {
    'bg': '#F6F8FB',
    'text': '#0F172A',
    'scrollbar': '#CBD5E1',
}

DARK_THEME = {
    'bg': '#0B1220',
    'text': '#F1F5F9',
    'scrollbar': '#334155',
}

def get_theme_colors(dark: bool = False) -> dict:
    """Obtiene los colores del tema actual"""
    return DARK_THEME if dark else LIGHT_THEME

def get_theme_css_rules(dark: bool = False) -> str:
    """Genera las reglas CSS del tema (sin etiquetas <style>)"""
    theme = get_theme_colors(dark)

    return f'''
            body {{
                background-color: {theme['bg']} !important;
                color: {theme['text']} !important;
            }}

            ::-webkit-scrollbar {{
                width: 6px;
                height: 6px;
            }}

            ::-webkit-scrollbar-track {{
                background: {theme['bg']};
            }}

            ::-webkit-scrollbar-thumb {{
                background: {theme['scrollbar']};
                border-radius: 3px;
            }}
    '''

def get_theme_css(dark: bool = False) -> str:
    """Genera CSS dinámico según el tema"""
    return f'''
        <style id="nicegui-theme-dynamic">
{get_theme_css_rules(dark)}        </style>
    '''

def init_dark_mode():
    """Inicializa el modo oscuro desde almacenamiento"""
    dark = ui.dark_mode()
    saved = app.storage.user.get('dark_mode', False)
    if saved:
        dark.enable()
    else:
        dark.disable()
    return dark

def toggle_theme(dark_mode):
    """Cambia el tema y guarda preferencia"""
    if dark_mode.value:
        dark_mode.disable()
    else:
        dark_mode.enable()

    app.storage.user['dark_mode'] = dark_mode.value

    ui.notify(
        'Modo oscuro activado' if dark_mode.value else 'Modo claro activado',
        position='top-right',
        timeout=2000
    )

    # Actualizar CSS dinámicamente sin recargar la página
    css_rules = get_theme_css_rules(bool(dark_mode.value))
    ui.run_javascript(f'''
        (function() {{
            var existing = document.getElementById('nicegui-theme-dynamic');
            if (existing) {{ existing.remove(); }}
            var style = document.createElement('style');
            style.id = 'nicegui-theme-dynamic';
            style.textContent = {repr(css_rules)};
            document.head.appendChild(style);
        }})();
    ''')

@ui.refreshable
def create_theme_toggle(dark_mode):
    """Crea un botón de toggle de tema"""
    def handle_click():
        toggle_theme(dark_mode)
        create_theme_toggle.refresh()

    next_mode = 'modo claro' if dark_mode.value else 'modo oscuro'
    with ui.element('div').classes('theme-toggle') as theme_btn:
        ui.icon('light_mode' if dark_mode.value else 'dark_mode')
    theme_btn.props(f'role=button tabindex=0 aria-label="Cambiar a {next_mode}"')
    theme_btn.tooltip(f'Cambiar a {next_mode}')
    theme_btn.on('click', handle_click)
    theme_btn.on('keydown.enter', handle_click)
    return theme_btn
