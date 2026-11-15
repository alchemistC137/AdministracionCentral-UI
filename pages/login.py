"""Página de login y registro"""

from nicegui import ui

from utils.branding import apply_brand, brand_logo
from utils.constants import USER_ROLES
from utils.styles import add_stylesheet
from utils.themes import create_theme_toggle, init_dark_mode

BRAND_POINTS = [
    ('gavel', 'Respuestas basadas en el BOE y la Agencia Tributaria'),
    ('menu_book', 'Cada dato con su documento y página'),
    ('verified_user', 'Si no hay información suficiente, te lo dice'),
]


def create_login_page():
    """Crea la página de login"""
    dark_mode = init_dark_mode()
    apply_brand(dark_mode)
    add_stylesheet('login.css')

    def form_header(title: str, subtitle: str):
        ui.label(title).classes('ac-title login-title')
        ui.label(subtitle).classes('login-subtitle')

    def primary_button(text: str, icon: str, handler):
        ui.button(text, icon=icon, color=None).props('unelevated no-caps') \
            .classes('ac-button-primary login-submit').on('click', handler)

    def switch_link(question: str, action: str, mode: str):
        with ui.row().classes('login-switch'):
            ui.label(question)
            ui.button(action, color=None).props('flat dense no-caps').classes('ac-link') \
                .on('click', lambda: change_form(mode))

    def login_form():
        """Formulario de inicio de sesión"""
        with ui.column().classes('login-form'):
            form_header('Iniciar sesión', 'Accede a tu cuenta de Administración Central')
            email = ui.input('Email', placeholder='tu@email.com').props('outlined').classes('w-full')
            password = ui.input('Contraseña', password=True, password_toggle_button=True).props('outlined').classes('w-full')
            with ui.row().classes('login-options'):
                ui.checkbox('Recordarme')
                ui.button('¿Olvidaste tu contraseña?', color=None).props('flat dense no-caps').classes('ac-link') \
                    .on('click', lambda: change_form('forgot'))
            primary_button('Iniciar sesión', 'login', lambda: do_login(email.value, password.value))
            switch_link('¿No tienes cuenta?', 'Crear cuenta', 'register')

    def register_form():
        """Formulario de registro"""
        with ui.column().classes('login-form'):
            form_header('Crear cuenta', 'Regístrate en Administración Central')
            name = ui.input('Nombre completo', placeholder='María García').props('outlined').classes('w-full')
            email = ui.input('Email', placeholder='tu@email.com').props('outlined').classes('w-full')
            password = ui.input('Contraseña', password=True, password_toggle_button=True).props('outlined').classes('w-full')
            ui.input('Confirmar contraseña', password=True, password_toggle_button=True).props('outlined').classes('w-full')
            ui.select(USER_ROLES, value='Ciudadano', label='Tipo de usuario').props('outlined').classes('w-full')
            ui.checkbox('Acepto los términos y condiciones')
            primary_button('Crear cuenta', 'person_add', lambda: do_register(name.value, email.value, password.value))
            switch_link('¿Ya tienes cuenta?', 'Iniciar sesión', 'login')

    def forgot_form():
        """Formulario de recuperación"""
        with ui.column().classes('login-form'):
            form_header('Recuperar contraseña', 'Te enviaremos un enlace de recuperación')
            email = ui.input('Email', placeholder='tu@email.com').props('outlined').classes('w-full')
            primary_button('Enviar enlace', 'mail_outline', lambda: do_reset(email.value))
            with ui.row().classes('login-switch'):
                ui.button('Volver al inicio de sesión', icon='arrow_back', color=None).props('flat dense no-caps') \
                    .classes('ac-link').on('click', lambda: change_form('login'))

    def change_form(mode: str):
        """Cambia entre formularios"""
        form_container.clear()
        with form_container:
            if mode == 'login':
                login_form()
            elif mode == 'register':
                register_form()
            else:
                forgot_form()

    def do_login(email: str, password: str):
        """Procesa login"""
        if email and password:
            ui.notify('Inicio de sesión correcto', type='positive', position='top')
            ui.timer(1.0, lambda: ui.navigate.to('/dashboard'), once=True)
        else:
            ui.notify('Completa todos los campos', type='negative', position='top')

    def do_register(name: str, email: str, password: str):
        """Procesa registro"""
        if name and email and password:
            ui.notify('Cuenta creada correctamente', type='positive', position='top')
            ui.timer(1.0, lambda: change_form('login'), once=True)
        else:
            ui.notify('Completa todos los campos', type='negative', position='top')

    def do_reset(email: str):
        """Procesa recuperación"""
        if email:
            ui.notify('Enlace de recuperación enviado', type='positive', position='top')
            ui.timer(2.0, lambda: change_form('login'), once=True)
        else:
            ui.notify('Introduce tu email', type='negative', position='top')

    with ui.element('div').classes('login-shell'):
        with ui.column().classes('login-brand-panel'):
            brand_logo('dark', classes='login-brand-logo')
            with ui.column().classes('login-brand-copy'):
                ui.label('Tus trámites, paso a paso.').classes('ac-title login-brand-title')
                ui.label('Tu asistente para trámites administrativos, con respuestas que puedes comprobar.') \
                    .classes('login-brand-text')
                with ui.column().classes('login-brand-points'):
                    for icon, text in BRAND_POINTS:
                        with ui.row().classes('login-brand-point'):
                            ui.icon(icon)
                            ui.label(text)
            ui.label('Fuentes: BOE · Agencia Tributaria').classes('ac-source login-brand-source')

        with ui.column().classes('login-form-panel'):
            with ui.row().classes('login-topbar'):
                ui.button('Volver al inicio', icon='arrow_back', color=None).props('flat dense no-caps') \
                    .classes('ac-link').on('click', lambda: ui.navigate.to('/'))
                create_theme_toggle(dark_mode)
            brand_logo(classes='login-mobile-logo')
            with ui.column().classes('login-card'):
                form_container = ui.column().classes('w-full')
                with form_container:
                    login_form()
