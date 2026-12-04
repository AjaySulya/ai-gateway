import os
import reflex as rx

render_port = os.getenv("PORT")
frontend_port = int(render_port or "3000")
backend_port = int(render_port or "8080")

config = rx.Config(
    app_name="ai_gateway_ui",
    # The browser uses api_url to connect to Reflex's event backend. Keep this
    # separate from GATEWAY_URL, which the server-side HTTP client uses for the
    # AI Gateway's REST API.
    api_url=os.getenv(
        "REFLEX_API_URL",
        f"http://localhost:{backend_port}",
    ),
    frontend_port=frontend_port,
    backend_port=backend_port,
    # Give the production static-page pass room on Render's small build runners.
    static_page_generation_timeout=120,
    hydrate_fallback="ai_gateway_ui.components.prerender_fallback",
    plugins=[rx.plugins.RadixThemesPlugin(theme=rx.theme(accent_color="cyan", gray_color="slate", radius="medium"))],
)

