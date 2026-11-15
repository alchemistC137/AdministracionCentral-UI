"""Panel de Administración - AdministracionCentral"""
from datetime import date
from nicegui import ui
from utils.branding import apply_brand, brand_logo
from utils.constants import APP_VERSION
from utils.styles import add_stylesheet
from utils.themes import init_dark_mode, create_theme_toggle

# --- Datos Mock (Simulación de base de datos/archivos) ---
# En producción, esto vendría de tu sistema de archivos o base de datos
DOCUMENTOS_BOE = [
    {'id': 1, 'fecha': '2026-11-15', 'titulo': 'BOE-A-2026-12345.pdf', 'tipo': 'Legislación', 'tamaño': '1.2 MB', 'estado': 'Procesado'},
    {'id': 2, 'fecha': '2026-11-15', 'titulo': 'BOE-B-2026-67890.pdf', 'tipo': 'Nombramientos', 'tamaño': '450 KB', 'estado': 'Procesado'},
    {'id': 3, 'fecha': '2026-11-14', 'titulo': 'BOE-A-2026-11111.pdf', 'tipo': 'Ayudas', 'tamaño': '2.1 MB', 'estado': 'Pendiente'},
    {'id': 4, 'fecha': '2026-11-13', 'titulo': 'BOE-A-2026-99999.pdf', 'tipo': 'Legislación', 'tamaño': '890 KB', 'estado': 'Procesado'},
]

def create_admin_page():
    dark_mode = init_dark_mode()
    apply_brand(dark_mode)
    add_stylesheet('dashboard.css')
    add_stylesheet('admin.css')

    with ui.row().classes('dashboard-shell admin-shell'):
        with ui.column().classes('dashboard-sidebar admin-sidebar'):
            with ui.column().classes('dashboard-brand'):
                brand_logo(classes='sidebar-logo')
                ui.label(f'Administración · v{APP_VERSION}').classes('brand-caption')

            with ui.column().classes('admin-navigation'):
                ui.label('ADMINISTRACIÓN').classes('sidebar-heading')
                _menu_item('RAG y Documentos', 'storage', active=True)
                _menu_item('Gestión de Usuarios', 'group')
                _menu_item('Configuración General', 'settings')
                _menu_item('Logs del Sistema', 'receipt_long')

            with ui.column().classes('sidebar-footer'):
                ui.button('Volver al Chat', icon='arrow_back', color=None,
                          on_click=lambda: ui.navigate.to('/dashboard')) \
                    .props('flat no-caps').classes('admin-action')

        with ui.column().classes('dashboard-main admin-main'):
            with ui.row().classes('dashboard-topbar admin-topbar'):
                with ui.column().classes('topbar-copy'):
                    ui.label('ADMINISTRACIÓN').classes('dashboard-eyebrow')
                    ui.label('Panel de Administración').classes('ac-title topbar-title')
                    ui.label('Configuración del RAG y gestión del BOE').classes('topbar-subtitle')
                with ui.element('div').classes('chat-header-theme-toggle'):
                    create_theme_toggle(dark_mode)

            with ui.column().classes('admin-content'):
                with ui.row().classes('admin-demo-notice'):
                    ui.icon('info_outline')
                    ui.label('Vista de demostración: los datos y las operaciones son simulados.')

                with ui.element('div').classes('admin-stats'):
                    _stat_card('Documentos Totales', '1,245', 'description')
                    _stat_card('Fechas con Descargas', '45', 'calendar_month')
                    _stat_card('Documentos Pendientes', '12', 'pending_actions')
                    _stat_card('Espacio en Disco', '1.4 GB', 'storage')

                with ui.column().classes('admin-documents'):
                    with ui.row().classes('admin-section-heading'):
                        with ui.column().classes('admin-heading-copy'):
                            ui.label('Documentos Brutos del BOE').classes('admin-section-title')
                            ui.label('Consulta y gestiona los documentos del repositorio.').classes('admin-section-subtitle')

                    with ui.row().classes('admin-toolbar'):
                        date_input = ui.input('Fecha de descarga', value=date.today().isoformat()) \
                            .props('type=date outlined dense').classes('admin-date')
                        ui.button('Sincronizar BOE', icon='cloud_download', color=None) \
                            .props('unelevated no-caps').classes('ac-button-primary admin-primary-button') \
                            .on('click', lambda: descargar_sumario_boe(date_input.value))
                        ui.button('Eliminar Seleccionados', icon='delete_outline', color=None) \
                            .props('flat no-caps').classes('ac-button-secondary admin-delete-button') \
                            .on('click', lambda: ui.notify('Función de borrado en desarrollo', type='warning'))

                    columns = [
                        {'name': 'fecha', 'label': 'Fecha', 'field': 'fecha', 'align': 'left', 'sortable': True},
                        {'name': 'titulo', 'label': 'Nombre del Archivo', 'field': 'titulo', 'align': 'left', 'sortable': True},
                        {'name': 'tipo', 'label': 'Tipo', 'field': 'tipo', 'align': 'left'},
                        {'name': 'tamaño', 'label': 'Tamaño', 'field': 'tamaño', 'align': 'center'},
                        {'name': 'estado', 'label': 'Estado', 'field': 'estado', 'align': 'center'},
                        {'name': 'acciones', 'label': 'Acciones', 'field': 'acciones', 'align': 'center'},
                    ]
                    table = ui.table(columns=columns, rows=DOCUMENTOS_BOE.copy(),
                                     row_key='id', selection='multiple').classes('admin-table')
                    table.add_slot('body-cell-estado', '''
                        <q-td :props="props">
                            <span class="admin-status" :class="props.value === 'Procesado' ? 'is-processed' : 'is-pending'">
                                {{ props.value }}
                            </span>
                        </q-td>
                    ''')
                    table.add_slot('body-cell-acciones', '''
                        <q-td :props="props">
                            <q-btn icon="download" class="admin-row-action" aria-label="Descargar" title="Descargar" flat dense round size="sm" @click.stop="$parent.$emit('download', props.row)" />
                            <q-btn icon="visibility" class="admin-row-action" aria-label="Ver" title="Ver" flat dense round size="sm" @click.stop="$parent.$emit('view', props.row)" />
                            <q-btn icon="delete_outline" class="admin-row-action is-delete" aria-label="Eliminar" title="Eliminar" flat dense round size="sm" @click.stop="$parent.$emit('delete', props.row)" />
                        </q-td>
                    ''')
                    table.on('download', lambda e: ui.notify(f'Descarga simulada: {e.args["titulo"]}'))
                    table.on('view', lambda e: ui.notify(f'Visor simulado: {e.args["titulo"]}'))
                    table.on('delete', lambda e: confirmar_borrado(e.args, table))


# --- Funciones Auxiliares y de Lógica ---

def _menu_item(text, icon, active=False):
    """Genera un ítem del menú lateral"""
    with ui.row().classes(f'admin-menu-item {"is-active" if active else ""}'):
        ui.icon(icon)
        ui.label(text).classes('font-medium')

def _stat_card(title, value, icon):
    """Genera una tarjeta de estadística"""
    with ui.column().classes('admin-stat'):
        with ui.row().classes('admin-stat-heading'):
            ui.label(title).classes('admin-stat-title')
            with ui.element('div').classes('admin-stat-icon'):
                ui.icon(icon)
        ui.label(value).classes('admin-stat-value')
        ui.label('Datos de ejemplo').classes('admin-stat-caption')

def descargar_sumario_boe(fecha_str):
    """Simula la descarga del BOE usando el cliente que creamos anteriormente"""
    ui.notify(f'Simulando la sincronización del BOE para la fecha {fecha_str}...', type='info')
    # Aquí integrarías tu BOEClient:
    # from src.services.boe_client import BOEClient
    # client = BOEClient()
    # archivos = client.descargar_sumario_completo(fecha_str, directorio_destino="data/pdfs")
    
    # Simulamos un tiempo de carga y éxito
    with ui.dialog() as dialog, ui.card().classes('admin-dialog admin-progress'):
        ui.spinner(size='lg', color='primary')
        ui.label('Simulando descarga de documentos del BOE...')
    dialog.open()
    
    # Simulamos retardo de red
    ui.timer(2.0, lambda: [dialog.close(), ui.notify('Simulación completada; no se han descargado documentos.', type='positive')], once=True)

def confirmar_borrado(row_data, table):
    """Muestra un diálogo de confirmación antes de borrar"""
    with ui.dialog() as dialog, ui.card().classes('admin-dialog'):
        ui.label('¿Estás seguro?').classes('ac-title admin-dialog-title')
        ui.label(f'Se eliminará el documento "{row_data["titulo"]}" de la lista de demostración.').classes('admin-dialog-description')
        with ui.row().classes('admin-dialog-actions'):
            ui.button('Cancelar', color=None, on_click=dialog.close).props('flat no-caps').classes('ac-button-secondary')
            ui.button('Eliminar', color=None, on_click=lambda: [dialog.close(), borrar_doc(row_data, table)]) \
                .props('unelevated no-caps').classes('admin-danger-button')
    dialog.open()

def borrar_doc(row_data, table):
    """Lógica real de borrado (Mock)"""
    # Aquí iría tu lógica para borrar el archivo del sistema de archivos y de la base de datos vectorial
    global DOCUMENTOS_BOE
    DOCUMENTOS_BOE = [d for d in DOCUMENTOS_BOE if d['id'] != row_data['id']]
    table.rows = DOCUMENTOS_BOE
    table.update()
    ui.notify('Documento eliminado de la lista de demostración.', type='positive')