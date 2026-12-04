import reflex as rx

from ..components import card, data_table, page, requires_project
from ..state import State


def _figure(label: str, value, icon: str, tone: str) -> rx.Component:
    return rx.hstack(
        rx.center(
            rx.icon(icon, size=18, color=tone),
            width="40px",
            height="40px",
            flex_shrink="0",
            border_radius="14px",
            background="rgba(255,255,255,0.76)",
            box_shadow="inset 0 1px 0 rgba(255,255,255,.9)",
        ),
        rx.vstack(
            rx.text(label, size="1", weight="medium", color="#4e6872"),
            rx.heading(value, size="5", weight="bold", color="#16485d", letter_spacing="-0.025em"),
            spacing="0",
            align="start",
            min_width="0",
        ),
        spacing="3",
        align="center",
        width="100%",
        min_width="0",
        padding="14px",
        border="1px solid rgba(255,255,255,0.9)",
        border_radius="18px",
        background="linear-gradient(145deg, rgba(255,255,255,.82), rgba(225,247,250,.56))",
        box_shadow="0 7px 18px rgba(28, 112, 138, 0.045)",
    )


def _limit_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["scope"]),
        rx.table.cell(item["limit_rpm"]),
        rx.table.cell(item["current_count"]),
    )


def _health_row(item) -> rx.Component:
    return rx.table.row(
        rx.table.cell(item["name"]),
        rx.table.cell(rx.code(item["provider_type"])),
        rx.table.cell(
            rx.cond(
                item["circuit"] == "open",
                rx.badge("Circuit open", color_scheme="red", variant="soft"),
                rx.cond(item["circuit"] == "unknown", rx.badge("Unknown", color_scheme="gray", variant="soft"), rx.badge("Circuit closed", color_scheme="green", variant="soft")),
            )
        ),
        rx.table.cell(item["failures"]),
    )


def dashboard_page() -> rx.Component:
    return page(
        "Dashboard",
        "Usage, policy, and provider health for the selected project.",
        requires_project(
            rx.button(
                rx.icon("refresh_cw", size=16),
                "Refresh",
                variant="soft",
                on_click=State.reload_data,
            ),
            card(
                "Usage at a glance",
                rx.cond(
                    State.page_loading & (State.usage_available == False),
                    rx.grid(*[rx.skeleton(height="74px", width="100%", border_radius="18px") for _ in range(6)], columns={"initial": "1", "sm": "2", "lg": "3"}, spacing="3", width="100%"),
                    rx.grid(
                        _figure("Requests", State.usage_total_text, "activity", "#1495b2"),
                        _figure("Succeeded", State.usage_success_text, "circle_check", "#35a982"),
                        _figure("Failed", State.usage_error_text, "circle_x", "#dc7b73"),
                        _figure("Cost (USD)", State.usage_cost_text, "coins", "#d69b32"),
                        _figure("Input tokens", State.usage_input_text, "arrow_down_to_line", "#4d8dcc"),
                        _figure("Output tokens", State.usage_output_text, "arrow_up_from_line", "#786dca"),
                        columns={"initial": "1", "sm": "2", "lg": "3"},
                        spacing="3",
                        width="100%",
                    ),
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Success rate", size="2", color="#4e6872"),
                        rx.spacer(),
                        rx.text(State.success_rate_text, size="2", weight="bold", color="#167f92"),
                        width="100%",
                    ),
                    rx.progress(value=State.success_rate, max=100, width="100%", color_scheme="cyan", radius="full"),
                    spacing="2",
                    width="100%",
                    padding_top="4px",
                ),
                description="An all-time view of this project's traffic. Cost counts models with available pricing; streaming requests don't record cost.",
            ),
            rx.grid(
                card(
                    "Provider health",
                    data_table(
                        ["Provider", "Type", "Status", "Recent failures"],
                        State.providers,
                        _health_row,
                        "No providers yet. Add one on the Providers and models page.",
                    ),
                    description="Circuit state reflects recent routing behavior; it isn't a live provider probe.",
                ),
                card(
                    "Rate limits right now",
                    data_table(
                        ["Level", "Limit per minute", "Used this minute"],
                        State.rate_limits,
                        _limit_row,
                        "No rate limits set. Add one on the Policies page.",
                    ),
                    description="Current usage against the limits inherited by this project.",
                ),
                columns={"initial": "1", "lg": "2"},
                spacing="5",
                width="100%",
                ),
            card(
                "Effective policy",
                rx.accordion.root(
                    rx.accordion.item(
                        header="View inherited effective policy",
                        content=rx.code_block(State.effective_policy_json, language="json", width="100%"),
                        value="effective-policy",
                    ),
                    type="single",
                    collapsible=True,
                    width="100%",
                ),
                description="Policies from organization, team, project, and agent merged. A lower level can only tighten what a parent set.",
            ),
        ),
    )
