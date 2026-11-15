from nicegui import ui
from nicegui.testing import User


async def test_active_pages_render(user: User) -> None:
    await user.open('/')
    await user.should_see('Tus trámites, paso a paso.')

    await user.open('/login')
    await user.should_see('Accede a tu cuenta de Administración Central')

    await user.open('/dashboard')
    await user.should_see('Asistente Virtual AC')
    await user.should_see('¿En qué trámite puedo ayudarte hoy?')
    await user.should_see('ACCIONES RÁPIDAS')
    await user.should_see('Nueva Consulta')


async def test_dashboard_returns_a_simulated_response(user: User) -> None:
    await user.open('/dashboard')

    user.find(ui.input).type('Necesito ayuda con el IRPF').trigger('keydown.enter')

    await user.should_see('Necesito ayuda con el IRPF')
    await user.should_see('Para la declaración del IRPF necesitarás:', retries=15)


async def test_dashboard_handles_empty_input(user: User) -> None:
    await user.open('/dashboard')

    user.find(ui.input).clear().trigger('keydown.enter')

    await user.should_see('¿En qué trámite puedo ayudarte hoy?')


async def test_dashboard_suggested_query_gets_response(user: User) -> None:
    await user.open('/dashboard')

    buttons = user.find(ui.button)
    buttons.elements = {button for button in buttons.elements if button.text == 'IRPF'}
    assert buttons.elements
    buttons.click()

    await user.should_see('Necesito ayuda con el IRPF')
    await user.should_see('Para la declaración del IRPF necesitarás:', retries=15)


async def test_dashboard_tramite_cards_use_the_selected_tramite(user: User) -> None:
    await user.open('/dashboard')

    rows = user.find(ui.row)
    cards = sorted(
        (row for row in rows.elements if 'tramite-card' in row.classes),
        key=lambda row: row.id,
    )
    rows.elements = {cards[0]}
    rows.trigger('keydown.enter')
    await user.should_see('Quiero información sobre Declaración IRPF')

    rows.elements = {cards[1]}
    rows.click()
    await user.should_see('Quiero información sobre Renovar DNI')


async def test_admin_navigation_and_return(user: User) -> None:
    await user.open('/dashboard')
    user.find('Panel de Administración', kind=ui.button).click()

    await user.should_see('Documentos Brutos del BOE')
    await user.should_see('Vista de demostración: los datos y las operaciones son simulados.')
    assert user.back_history[-1] == '/admin'

    user.find('Volver al Chat', kind=ui.button).click()
    await user.should_see('¿En qué trámite puedo ayudarte hoy?')
    assert user.back_history[-1] == '/dashboard'


async def test_admin_delete_confirmation_updates_demo_table(user: User, monkeypatch) -> None:
    from pages import admin

    monkeypatch.setattr(admin, 'DOCUMENTOS_BOE', [document.copy() for document in admin.DOCUMENTOS_BOE])
    await user.open('/admin')
    document = admin.DOCUMENTOS_BOE[0]
    user.find(ui.table).trigger('delete', document)

    await user.should_see('¿Estás seguro?')
    buttons = user.find(ui.button)
    buttons.elements = {button for button in buttons.elements if button.text == 'Eliminar'}
    assert buttons.elements
    buttons.click()

    assert all(item['id'] != document['id'] for item in admin.DOCUMENTOS_BOE)
    assert all(item['id'] != document['id'] for item in next(iter(user.find(ui.table).elements)).rows)


async def test_landing_validates_api_connection(user: User, monkeypatch) -> None:
    from pages import landing

    monkeypatch.setattr(
        landing.users_api,
        'hello_world',
        lambda: 'Hello from administracioncentral!',
    )

    await user.open('/')
    user.find('Ver demo').click()

    await user.should_see(
        'API responde: Hello from administracioncentral!',
        retries=15,
    )