"""Reflex admin console for the AI Gateway - app setup and routes."""

import reflex as rx

from .pages.api_keys import api_keys_page
from .pages.dashboard import dashboard_page
from .pages.login import login_page
from .pages.playground import playground_page
from .pages.policies import policies_page
from .pages.providers import providers_page
from .pages.requests import requests_page
from .pages.workspace import workspace_page
from .state import State

app = rx.App(
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap",
        "/console.css",
    ],
    style={
        "font_family": "'DM Sans', system-ui, sans-serif",
        "background": "#f3f9fb",
        "color": "#123744",
        "min_height": "100vh",
    },
)

app.add_page(
    login_page, route="/login", title="Sign in - AI Gateway", on_load=State.login_page_load
)
app.add_page(dashboard_page, route="/", title="Dashboard - AI Gateway", on_load=State.init_dashboard_page)
app.add_page(
    workspace_page, route="/workspace", title="Workspace - AI Gateway", on_load=State.init_workspace_page
)
app.add_page(
    providers_page,
    route="/providers",
    title="Providers and models - AI Gateway",
    on_load=State.init_providers_page,
)
app.add_page(
    policies_page, route="/policies", title="Policies - AI Gateway", on_load=State.init_policies_page
)
app.add_page(
    api_keys_page, route="/api-keys", title="API keys - AI Gateway", on_load=State.init_api_keys_page
)
app.add_page(
    playground_page,
    route="/playground",
    title="Playground - AI Gateway",
    on_load=State.init_playground_page,
)
app.add_page(
    requests_page,
    route="/requests",
    title="Requests - AI Gateway",
    on_load=State.init_requests_page,
)
