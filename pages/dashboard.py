"""Dashboard principal"""

import asyncio
from datetime import datetime
from functools import partial
from uuid import uuid4
from nicegui import ui
from config.settings import settings
from services.async_client import AsyncApiClient
from utils.branding import apply_brand, brand_icon, brand_logo
from utils.constants import APP_VERSION, TRAMITES
from utils.styles import add_stylesheet
from utils.themes import create_theme_toggle, init_dark_mode

def create_dashboard_page():
    """Crea la página del dashboard"""
    dark_mode = init_dark_mode()
    # Cada mensaje es una tupla (id_autor, nombre_autor, texto, hora).
    messages = []
    chat_api_client = AsyncApiClient(settings.api_base_url)
    
    apply_brand(dark_mode)
    add_stylesheet('dashboard.css')
    
    user = {
        'id': str(uuid4()),
        'name': 'María García López',
        'email': 'maria.garcia@email.es',
        'role': 'Ciudadano'
    }
    
    @ui.refreshable
    def chat_messages(own_id: str):
        """Muestra mensajes del chat"""
        if messages:
            for msg_id, msg_name, text, stamp in messages:
                is_own = own_id == msg_id
                with ui.row().classes(f'dashboard-message {"dashboard-message-own" if is_own else ""}'):
                    if not is_own:
                        with ui.avatar(color=None).classes('message-avatar assistant-avatar'):
                            ui.icon('account_balance')
                    
                    with ui.column().classes(f'message-bubble {"message-bubble-own" if is_own else "message-bubble-other"}'):
                        if not is_own:
                            ui.label(msg_name).classes('message-author')
                        ui.label(text).classes('message-text')
                        if not is_own:
                            ui.label('Sin fuente: respuesta de demostración').classes('ac-source message-source')
                        ui.label(stamp).classes('message-time')
                    
                    if is_own:
                        with ui.avatar(color=None).classes('message-avatar user-avatar'):
                            ui.icon('person')
        else:
            with ui.column().classes('dashboard-welcome'):
                brand_icon('welcome-logo')
                ui.label('ASISTENCIA PERSONALIZADA').classes('dashboard-eyebrow')
                ui.label('¡Bienvenido a AC! Soy tu asistente virtual').classes('ac-title welcome-title')
                ui.label('¿En qué trámite puedo ayudarte hoy?').classes('welcome-subtitle')
                ui.label('Puedes empezar con una consulta frecuente').classes('welcome-hint')
                with ui.row().classes('suggested-queries'):
                    ui.button('IRPF', icon='request_quote', color=None).props('outline no-caps').classes('suggestion-button').on('click', lambda: send_suggested_message('Necesito ayuda con el IRPF'))
                    ui.button('Renovar DNI', icon='badge', color=None).props('outline no-caps').classes('suggestion-button').on('click', lambda: send_suggested_message('Quiero renovar el DNI'))
                    ui.button('Licencia', icon='forest', color=None).props('outline no-caps').classes('suggestion-button').on('click', lambda: send_suggested_message('Información sobre licencia de limpieza de montes'))
        
        ui.run_javascript('''
            setTimeout(() => {
                const container = document.querySelector('.dashboard-messages .q-scrollarea__container');
                if (container) container.scrollTop = container.scrollHeight;
            }, 50);
        ''')

    async def stream_ai_response():
            """Consume el stream SSE del backend y actualiza la UI progresivamente."""
            stamp = datetime.now().strftime('%H:%M')
            # Añadimos un mensaje de IA vacío como marcador de posición
            messages.append(('ai', 'Asistente AC', "", stamp))
            chat_messages.refresh()
            
            # Mapeamos el historial local al formato DTO requerido por el backend [{"role", "content"}].
            # La API rechaza mensajes vacíos, así que se omiten.
            backend_messages = [
                {
                    "role": "user" if m[0] == user['id'] else "assistant",
                    "content": m[2]
                }
                for m in messages[:-1]  # Excluimos el marcador vacío actual
                if m[2].strip()
            ]
            
            try:
                full_response = ""
                # Iteramos de forma asíncrona sobre los tokens del cliente HTTP
                async for token in chat_api_client.stream_chat(backend_messages):
                    full_response += token
                    # Actualizamos el último elemento de la tupla con el texto acumulado
                    messages[-1] = ('ai', 'Asistente AC', full_response, stamp)
                    chat_messages.refresh()
            except Exception as e:
                error_msg = f"Error de conexión con el servidor: {e}"
                messages[-1] = ('ai', 'Asistente AC', error_msg, stamp)
                chat_messages.refresh()
    
    async def send_message():
        """Envía mensaje"""
        text = text_input.value
        if text and text.strip():
            stamp = datetime.now().strftime('%H:%M')
            messages.append((user['id'], user['name'], text, stamp))
            text_input.value = ''
            chat_messages.refresh()
            await stream_ai_response()

    def send_suggested_message(query: str):
        """Envía una consulta sugerida desde el estado vacío"""
        stamp = datetime.now().strftime('%H:%M')
        messages.append((user['id'], user['name'], query, stamp))
        chat_messages.refresh()
        with chat_panel:
            ui.timer(0.4, lambda msg=query: asyncio.create_task(stream_ai_response()), once=True)
    
    def add_ai_response(user_message: str):
        """Respuesta de IA"""
        stamp = datetime.now().strftime('%H:%M')
        responses = {
            'irpf': 'Para la declaración del IRPF necesitarás:\n\n• Certificado de retenciones\n• Datos catastrales actualizados\n• Justificantes de deducciones\n\n¿Quieres que te guíe paso a paso?',
            'dni': 'Para renovar el DNI:\n\n1. Pide cita previa en la web oficial\n2. Prepara: foto reciente, DNI anterior\n3. Paga la tasa correspondiente\n\n¿Te ayudo a solicitar la cita?',
            'licencia': 'La licencia de limpieza de montes requiere:\n\n• Solicitud formal (Modelo 023)\n• Plano catastral de la parcela\n• Autorización ambiental\n\n¿Procedemos con la solicitud?',
            'montes': 'La licencia de limpieza de montes requiere:\n\n• Solicitud formal (Modelo 023)\n• Plano catastral de la parcela\n• Autorización ambiental\n\n¿Procedemos con la solicitud?',
        }
        
        response = "Entiendo tu consulta. Como asistente virtual de la Administración Central, puedo ayudarte con diversos trámites.\n\nPuedo asistirte con:\n• Declaración de IRPF\n• Renovación de DNI\n• Licencias y permisos\n• Certificados oficiales"
        
        for key, resp in responses.items():
            if key in user_message.lower():
                response = resp
                break
        
        messages.append(('ai', 'Asistente AC', response, stamp))
        chat_messages.refresh()
    
    async def handle_tramite_click(tramite: dict):
        """Click en trámite"""
        auto_message = f"Quiero información sobre {tramite['name']}"
        stamp = datetime.now().strftime('%H:%M')
        messages.append((user['id'], user['name'], auto_message, stamp))
        chat_messages.refresh()
        await stream_ai_response()
    
    with ui.row().classes('dashboard-shell'):
        with ui.column().classes('dashboard-sidebar'):
            with ui.column().classes('dashboard-brand'):
                brand_logo(classes='sidebar-logo')
                ui.label(f'Área personal · v{APP_VERSION}').classes('brand-caption')

            with ui.column().classes('dashboard-profile'):
                with ui.row().classes('profile-identity'):
                    with ui.avatar(color=None).classes('profile-avatar'):
                        ui.icon('person')
                    with ui.column().classes('profile-copy'):
                        ui.label(user['name']).classes('profile-name')
                        ui.label(user['email']).classes('profile-email')
                        ui.label(user['role']).classes('profile-role')
                with ui.row().classes('profile-actions'):
                    ui.button('Perfil', icon='person_outline', color=None).props('flat dense no-caps').classes('profile-action')
                    ui.button('Ajustes', icon='settings', color=None).props('flat dense no-caps').classes('profile-action')
                    ui.button('Salir', icon='logout', color=None).props('flat dense no-caps').classes('profile-action').on('click', lambda: ui.navigate.to('/'))

            with ui.column().classes('sidebar-section'):
                ui.label('ACCIONES RÁPIDAS').classes('sidebar-heading')
                actions = [
                    ('Nueva Consulta', 'add_circle_outline'),
                    ('Mis Expedientes', 'folder_open'),
                    ('Citas Previas', 'event'),
                    ('Notificaciones', 'notifications_none'),
                ]
                with ui.element('div').classes('quick-actions'):
                    for action, icon in actions:
                        ui.button(action, icon=icon, color=None).props('flat no-caps').classes('quick-action')

            with ui.column().classes('sidebar-section'):
                ui.label('TRÁMITES DISPONIBLES').classes('sidebar-heading')
                for tramite in TRAMITES:
                    with ui.row().classes('tramite-card dashboard-tramite') as card:
                        with ui.element('div').classes('tramite-icon'):
                            ui.icon(tramite['icon'])
                        with ui.column().classes('tramite-copy'):
                            ui.label(tramite['name']).classes('tramite-name')
                            ui.label(tramite['desc']).classes('tramite-description')
                        ui.icon('chevron_right').classes('tramite-arrow')
                        card.props('tabindex=0 role=button')
                        card.on('click', partial(handle_tramite_click, tramite))
                        card.on('keydown.enter', partial(handle_tramite_click, tramite))
                        card.on('keydown.space.prevent', partial(handle_tramite_click, tramite))

            with ui.column().classes('sidebar-footer'):
                ui.button('Panel de Administración', icon='admin_panel_settings', color=None) \
                    .props('flat no-caps').classes('admin-action') \
                    .on('click', lambda: ui.navigate.to('/admin'))
                with ui.row().classes('sidebar-session'):
                    ui.icon('lock_outline')
                    ui.label('Sesión activa')

        with ui.column().classes('dashboard-main'):
            with ui.row().classes('dashboard-topbar'):
                with ui.column().classes('topbar-copy'):
                    ui.label('ÁREA PERSONAL').classes('dashboard-eyebrow')
                    ui.label('Asistente Virtual AC').classes('ac-title topbar-title')
                    ui.label('Tu espacio de ayuda para trámites').classes('topbar-subtitle')
                with ui.row().classes('topbar-actions'):
                    with ui.row().classes('status-indicator'):
                        ui.element('span').classes('status-dot')
                        ui.label('En línea')
                    with ui.element('div').classes('chat-header-theme-toggle'):
                        create_theme_toggle(dark_mode)

            with ui.column().classes('dashboard-chat') as chat_panel:
                with ui.row().classes('chat-heading'):
                    with ui.row().classes('chat-heading-title'):
                        with ui.element('div').classes('chat-heading-icon'):
                            ui.icon('forum')
                        with ui.column().classes('chat-heading-copy'):
                            ui.label('Conversación').classes('chat-title')
                            ui.label('Asistencia para tus gestiones').classes('chat-subtitle')
                    ui.label('Asistente virtual').classes('chat-badge')

                with ui.scroll_area().classes('dashboard-messages'):
                    with ui.column().classes('messages-content'):
                        chat_messages(user['id'])

                with ui.column().classes('dashboard-composer'):
                    with ui.row().classes('composer-box'):
                        ui.button(icon='attach_file', color=None).props('flat round dense').classes('composer-icon').tooltip('Adjuntar')
                        text_input = ui.input(placeholder='Escribe tu consulta aquí...') \
                            .on('keydown.enter', send_message) \
                            .props('borderless').classes('composer-input')
                        ui.button(icon='mic', color=None).props('flat round dense').classes('composer-icon').tooltip('Dictar')
                        ui.button(icon='stop', color=None).props('flat round dense aria-label="Detener respuesta (próximamente)"') \
                            .classes('composer-icon').disable().tooltip('Detener respuesta (próximamente)')
                        ui.button(icon='send', color=None).props('unelevated round dense').classes('send-button').on('click', send_message).tooltip('Enviar')
                    ui.label('La información facilitada es orientativa.').classes('composer-note')