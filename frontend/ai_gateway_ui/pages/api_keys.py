import reflex as rx

from ..components import active_badge, card, data_table, field, page, requires_project
from ..state import State


def _revoke_dialog(item) -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.trigger(
            rx.button(
                rx.icon("trash_2", size=14),
                "Revoke key",
                size="1",
                variant="soft",
                color_scheme="red",
            )
        ),
        rx.alert_dialog.content(
            rx.alert_dialog.title("Revoke this key?"),
            rx.alert_dialog.description(
                "Anything using it stops working right away. A revoked key can't be turned back on."
            ),
            rx.flex(
                rx.alert_dialog.cancel(rx.button("Keep key", variant="soft", color_scheme="gray")),
                rx.alert_dialog.action(
                    rx.button(
                        "Revoke key",
                        color_scheme="red",
                        on_click=State.revoke_api_key(item["id"]),
                    )
                ),
                spacing="3",
                margin_top="16px",
                justify="end",
            ),
        ),
    )


def _key_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(rx.text(item["name"], weight="medium", color="#315866")),
        rx.table.cell(rx.code(item["key_prefix"], color_scheme="cyan")),
        rx.table.cell(rx.text(item["last_used"], size="2", color="#4e6872")),
        rx.table.cell(active_badge(item["is_active"], "Active", "Revoked")),
        rx.table.cell(
            rx.cond(item["is_active"] == "true", _revoke_dialog(item), rx.fragment())
        ),
    )


def _new_key_banner() -> rx.Component:
    return rx.cond(
        State.new_api_key != "",
        rx.callout.root(
            rx.callout.icon(rx.icon("key")),
            rx.callout.text(
                rx.vstack(
                    rx.text("Copy this key now", weight="bold"),
                    rx.text("It is shown once and can’t be retrieved later. Store it somewhere safe.", size="2"),
                    spacing="1",
                    align="start",
                ),
            ),
            color_scheme="cyan",
            width="100%",
        ),
    )


def _new_key_value() -> rx.Component:
    return rx.cond(
        State.new_api_key != "",
        rx.vstack(
            rx.box(
                rx.code(State.new_api_key, size="3", color_scheme="cyan"),
                width="100%",
                overflow_x="auto",
                padding="16px",
                border="1px solid rgba(73, 160, 182, .18)",
                border_radius="16px",
                background="linear-gradient(145deg, rgba(232,250,251,.92), rgba(246,253,253,.92))",
            ),
            rx.hstack(
                rx.button(
                    rx.icon("copy", size=14),
                    "Copy key",
                    variant="soft",
                    color_scheme="cyan",
                    on_click=rx.set_clipboard(State.new_api_key),
                ),
                rx.button("Done", variant="ghost", color_scheme="gray", on_click=State.dismiss_new_key),
                spacing="2",
                wrap="wrap",
            ),
            spacing="3",
            width="100%",
        ),
    )


def _playground_transfer() -> rx.Component:
    return rx.cond(
        State.new_api_key != "",
        rx.link(
            rx.button(rx.icon("flask_conical", size=15), "Try it in Playground", variant="soft", color_scheme="cyan"),
            href="/playground",
        ),
    )


def api_keys_page() -> rx.Component:
    return page(
        "API keys",
        "Keys your applications use to call /v1/chat/completions for this project.",
        requires_project(
            card(
                "Issue a key",
                rx.form(
                    rx.grid(
                        field("Key name", rx.input(name="name", placeholder="local-dev", required=True, width="100%")),
                        rx.button(rx.icon("plus", size=16), "Issue key", type="submit", color_scheme="cyan", width="100%"),
                        columns={"initial": "1", "sm": "2"},
                        spacing="3",
                        align_items="end",
                        width="100%",
                    ),
                    on_submit=State.issue_api_key,
                    reset_on_submit=True,
                    width="100%",
                ),
                _new_key_banner(),
                _new_key_value(),
                _playground_transfer(),
                description="Project keys authenticate data-plane requests. They are separate from your sign-in credentials.",
            ),
            card(
                "Keys for this project",
                data_table(
                    ["Name", "Starts with", "Last used", "Status", ""],
                    State.api_keys,
                    _key_row,
                    "No keys yet. Issue one above.",
                ),
            ),
        ),
    )
