import reflex as rx

from ..components import agent_select, card, data_table, field, page, requires_project
from ..state import POLICY_SCOPES, State


def _policy_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["name"]),
        rx.table.cell(rx.code(item["rules"])),
        rx.table.cell(
            rx.cond(
                item["enabled"] == "true",
                rx.badge("Enabled", color_scheme="green", variant="soft"),
                rx.badge("Disabled", color_scheme="gray", variant="soft"),
            )
        ),
        rx.table.cell(
            rx.button(
                rx.icon("trash_2", size=14),
                "Delete",
                size="1",
                variant="soft",
                color_scheme="red",
                on_click=State.delete_policy(item["id"]),
            )
        ),
    )


def _scope_picker() -> rx.Component:
    return card(
        "Where policies apply",
        rx.hstack(
            rx.center(rx.icon("building_2", size=14), width="28px", height="28px", border_radius="10px", background="#dff7f7", color="#198ba0"),
            rx.badge("Organization", color_scheme="cyan", variant="soft"),
            rx.icon("chevron_right", size=13, color="#597984"),
            rx.badge("Team", color_scheme="cyan", variant="soft"),
            rx.icon("chevron_right", size=13, color="#597984"),
            rx.badge("Project", color_scheme="cyan", variant="soft"),
            rx.icon("chevron_right", size=13, color="#597984"),
            rx.badge("Agent", color_scheme="cyan", variant="soft"),
            spacing="2",
            wrap="wrap",
            align="center",
        ),
        rx.hstack(
            field(
                "Level",
                rx.select(
                    POLICY_SCOPES,
                    value=State.policy_scope,
                    on_change=State.change_policy_scope,
                    width=["100%", "240px"],
                ),
            ),
            rx.cond(
                State.policy_scope == "agent",
                field("Agent", agent_select()),
            ),
            spacing="4",
            wrap="wrap",
            align="end",
            width="100%",
        ),
        rx.hstack(
            rx.icon("map_pin", size=15, color="#1d91a8"),
            rx.text("Showing and creating policies for", size="2", color="#4c6772"),
            rx.code(State.policy_scope_label, color_scheme="cyan"),
            spacing="2",
            wrap="wrap",
            align="center",
            padding="10px 12px",
            border_radius="13px",
            background="rgba(226, 248, 250, 0.72)",
            width="100%",
        ),
        description="Organization and team policies come from the selectors at the top of the page.",
    )


def _create_policy() -> rx.Component:
    return card(
        "Create a policy",
        rx.form(
            rx.vstack(
                field("Policy name", rx.input(name="name", placeholder="chatbot-limits", required=True, width="100%")),
                rx.text("MODEL ACCESS", size="1", weight="bold", color="#4e6872", letter_spacing="0.12em", padding_top="4px"),
                rx.grid(
                    field(
                        "Allowed models",
                        rx.input(name="allowed_models", placeholder="llama-3.1-8b-instant, gpt-4o", width="100%"),
                        hint="Comma separated. Anything not listed is blocked.",
                    ),
                    field(
                        "Denied models",
                        rx.input(name="denied_models", placeholder="gpt-3.5-turbo", width="100%"),
                        hint="Comma separated. Always blocked.",
                    ),
                    columns={"initial": "1", "md": "2"},
                    spacing="3",
                    width="100%",
                ),
                rx.text("BUDGET AND RATE", size="1", weight="bold", color="#4e6872", letter_spacing="0.12em", padding_top="4px"),
                rx.grid(
                    field(
                        "Budget (USD)",
                        rx.input(name="budget_limit_usd", placeholder="25", width="100%"),
                        hint="Total spend at this level.",
                    ),
                    field(
                        "Requests per minute",
                        rx.input(name="rate_limit_rpm", placeholder="60", width="100%"),
                    ),
                    columns={"initial": "1", "sm": "2"},
                    spacing="3",
                    width="100%",
                ),
                rx.text("CONTENT GUARDRAILS", size="1", weight="bold", color="#4e6872", letter_spacing="0.12em", padding_top="4px"),
                rx.grid(
                    rx.hstack(
                        rx.switch(name="block_prompt_injection", color_scheme="cyan"),
                        rx.vstack(
                            rx.text("Block prompt injection", size="2", weight="medium", color="#315866"),
                            rx.text("Reject requests that match injection patterns.", size="1", color="#4e6872"),
                            spacing="1",
                            align="start",
                        ),
                        spacing="3",
                        align="center",
                        padding="14px",
                        border="1px solid rgba(89, 170, 188, .15)",
                        border_radius="16px",
                        background="rgba(235, 250, 251, .68)",
                    ),
                    rx.hstack(
                        rx.switch(name="redact_pii", color_scheme="cyan"),
                        rx.vstack(
                            rx.text("Redact personal data", size="2", weight="medium", color="#315866"),
                            rx.text("Mask emails, phone numbers, and card-like numbers.", size="1", color="#4e6872"),
                            spacing="1",
                            align="start",
                        ),
                        spacing="3",
                        align="center",
                        padding="14px",
                        border="1px solid rgba(89, 170, 188, .15)",
                        border_radius="16px",
                        background="rgba(235, 250, 251, .68)",
                    ),
                    columns={"initial": "1", "lg": "2"},
                    spacing="3",
                    width="100%",
                ),
                rx.button(rx.icon("plus", size=16), "Create policy", type="submit", color_scheme="cyan", size="3"),
                spacing="4",
                align="start",
            ),
            on_submit=State.create_policy,
            reset_on_submit=True,
            width="100%",
        ),
        description="Leave a rule blank to skip it. A lower level can tighten what a parent set but never loosen it.",
    )


def policies_page() -> rx.Component:
    return page(
        "Policies",
        "Rules for models, spend, request rate, and content.",
        requires_project(
            _scope_picker(),
            card(
                "Policies at this level",
                data_table(
                    ["Name", "Rules", "Status", ""],
                    State.policies,
                    _policy_row,
                    "No policies at this level yet. Create one below.",
                ),
                description="See the merged result across all levels on the Dashboard.",
            ),
            _create_policy(),
        ),
    )
