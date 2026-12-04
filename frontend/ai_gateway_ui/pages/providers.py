import reflex as rx

from ..components import card, data_table, field, page, requires_project
from ..state import PROVIDER_PRESETS, PROVIDER_TYPES, State


def _provider_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["name"]),
        rx.table.cell(rx.code(item["provider_type"])),
        rx.table.cell(rx.code(item["credential_ref"])),
        rx.table.cell(rx.code(item["extra_config"])),
        rx.table.cell(
            rx.cond(
                item["circuit"] == "open",
                rx.badge("Circuit open", color_scheme="red", variant="soft"),
                rx.cond(item["circuit"] == "unknown", rx.badge("Unknown", color_scheme="gray", variant="soft"), rx.badge("Circuit closed", color_scheme="green", variant="soft")),
            )
        ),
        rx.table.cell(
            rx.cond(
                item["is_active"] == "true",
                rx.badge("Enabled", color_scheme="green", variant="soft"),
                rx.badge("Disabled", color_scheme="gray", variant="soft"),
            )
        ),
        rx.table.cell(rx.button(rx.icon("pencil", size=14), "Edit", size="1", variant="soft", color_scheme="cyan", on_click=State.begin_provider_edit(item["id"]))),
    )


def _model_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["provider_name"]),
        rx.table.cell(rx.code(item["model_name"])),
        rx.table.cell(item["display_name"]),
        rx.table.cell(item["priority"]),
        rx.table.cell(
            rx.cond(
                item["is_active"] == "true",
                rx.badge("Enabled", color_scheme="green", variant="soft"),
                rx.badge("Disabled", color_scheme="gray", variant="soft"),
            )
        ),
        rx.table.cell(rx.button(rx.icon("pencil", size=14), "Edit", size="1", variant="soft", color_scheme="cyan", on_click=State.begin_model_edit(item["id"]))),
    )


def _add_provider() -> rx.Component:
    return card(
        "Add a provider",
        rx.hstack(
            rx.vstack(
                rx.text("Quick start", size="2", weight="bold", color="#315d6c"),
                rx.text("Choose a preset to fill in common provider settings.", size="1", color="#4e6872"),
                spacing="1",
                align="start",
            ),
            rx.select(
                list(PROVIDER_PRESETS),
                placeholder="Choose a provider preset",
                on_change=State.apply_preset,
                width=["100%", "320px"],
            ),
            spacing="4",
            wrap="wrap",
            align="center",
            width="100%",
        ),
        rx.grid(
            field("Name", rx.input(value=State.prov_name, on_change=State.edit_prov_name, placeholder="groq", width="100%")),
            field(
                "Type",
                rx.select(PROVIDER_TYPES, value=State.prov_type, on_change=State.edit_prov_type, width="100%"),
            ),
            field(
                "Credential variable",
                rx.input(value=State.prov_cred, on_change=State.edit_prov_cred, placeholder="GROQ_API_KEY", width="100%"),
                hint="The name of a variable in the gateway's .env file, never the key itself.",
            ),
            field(
                "API base (optional)",
                rx.input(
                    value=State.prov_api_base,
                    on_change=State.edit_prov_api_base,
                    placeholder="https://api.groq.com/openai/v1",
                    width="100%",
                ),
                hint="Needed for OpenAI-compatible services such as Groq, Gemini, and Ollama.",
            ),
            columns={"initial": "1", "sm": "2"},
            spacing="4",
            width="100%",
        ),
        rx.button(rx.icon("plus", size=16), "Add provider", on_click=State.create_provider, color_scheme="cyan", size="3"),
        description="Anything OpenAI-compatible uses the openai type plus an API base.",
    )


def _add_model() -> rx.Component:
    return card(
        "Add a model",
        rx.cond(
            State.providers.length() > 0,
            rx.form(
                rx.grid(
                    field(
                        "Provider",
                        rx.select.root(
                            rx.select.trigger(placeholder="Choose a provider", width="100%"),
                            rx.select.content(
                                rx.foreach(
                                    State.providers,
                                    lambda p: rx.select.item(p["name"], value=p["id"]),
                                )
                            ),
                            value=State.model_provider_id,
                            on_change=State.edit_model_provider_id,
                        ),
                    ),
                    field(
                        "Model name",
                        rx.input(name="model_name", placeholder="llama-3.1-8b-instant", required=True, width="100%"),
                        hint="Exactly as the provider expects it.",
                    ),
                    field("Display name", rx.input(name="display_name", placeholder="Llama 3.1 8B", width="100%")),
                    field(
                        "Priority",
                        rx.input(name="priority", placeholder="100", width="100%"),
                        hint="Lower is tried first.",
                    ),
                    rx.button(rx.icon("plus", size=16), "Add model", type="submit"),
                    columns={"initial": "1", "sm": "2", "xl": "4"},
                    spacing="4",
                    align_items="end",
                    width="100%",
                ),
                on_submit=State.create_model,
                reset_on_submit=True,
                width="100%",
            ),
            rx.text("Add a provider above, then add its models here.", size="2", color="#4e6872"),
        ),
        description="Register the same model name under two providers with different priorities to get automatic failover.",
    )


def _edit_forms() -> rx.Component:
    return rx.grid(
        rx.cond(
            State.edit_provider_id != "",
            card(
                "Edit provider",
                field("Name", rx.input(value=State.edit_provider_name, on_change=State.set_edit_provider_name, width="100%")),
                field("Provider type", rx.select(PROVIDER_TYPES, value=State.edit_provider_type, on_change=State.edit_provider_type_value, width="100%")),
                field("Credential environment variable", rx.input(value=State.edit_provider_credential_ref, on_change=State.edit_provider_credential, width="100%")),
                field("API base", rx.input(value=State.edit_provider_api_base, on_change=State.edit_provider_base, width="100%")),
                rx.checkbox("Enabled", checked=State.edit_provider_active, on_change=State.edit_provider_enabled),
                rx.hstack(rx.button("Save provider", on_click=State.save_provider, color_scheme="cyan"), rx.button("Cancel", variant="soft", on_click=State.cancel_provider_edit)),
            ),
        ),
        rx.cond(
            State.edit_model_id != "",
            card(
                "Edit model",
                field("Model name", rx.input(value=State.edit_model_name, on_change=State.edit_model_name_value, width="100%")),
                field("Display name", rx.input(value=State.edit_model_display_name, on_change=State.edit_model_display, width="100%")),
                field("Priority", rx.input(value=State.edit_model_priority, on_change=State.edit_model_priority_value, width="100%")),
                rx.checkbox("Enabled", checked=State.edit_model_active, on_change=State.edit_model_enabled),
                rx.hstack(rx.button("Save model", on_click=State.save_model, color_scheme="cyan"), rx.button("Cancel", variant="soft", on_click=State.cancel_model_edit)),
            ),
        ),
        columns={"initial": "1", "xl": "2"},
        spacing="4",
        width="100%",
    )


def providers_page() -> rx.Component:
    return page(
        "Providers and models",
        "Where requests go, and which models each project can use.",
        requires_project(
            card(
                "Providers",
                data_table(
                    ["Name", "Type", "Credential variable", "Extra config", "Observed circuit", "Enabled", ""],
                    State.providers,
                    _provider_row,
                    "No providers yet. Add one below.",
                ),
            ),
            _add_provider(),
            _edit_forms(),
            card(
                "Models",
                data_table(
                    ["Provider", "Model", "Display name", "Priority", "Enabled", ""],
                    State.models,
                    _model_row,
                    "No models yet. Add one below.",
                ),
            ),
            _add_model(),
        ),
    )
