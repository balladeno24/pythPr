from nicegui import ui

ui.label('IT WORKS').classes('text-2xl font-bold')
ui.button('Click me', on_click=lambda: ui.notify('Hello!'))

ui.run(
    host='0.0.0.0',
    port=8080
)
