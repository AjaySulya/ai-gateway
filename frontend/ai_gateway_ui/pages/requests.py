import reflex as rx

from ..components import card, field, page
from ..state import State


def _request_row(item):
    return rx.table.row(
        rx.table.cell(rx.text(item["created_at"], size="2", color="#465f6a", white_space="nowrap")),
        rx.table.cell(
            rx.badge(
                item["status"],
                color_scheme=rx.cond(item["status"] == "success", "green", "red"),
                variant="soft",
            )
        ),
        rx.table.cell(rx.code(item["model_name"], color_scheme="cyan")),
        rx.table.cell(rx.text(item["provider_name"], color="#315866")),
        rx.table.cell(rx.text(item["latency_ms"], color="#465f6a")),
        rx.table.cell(rx.text(item["input_tokens"], color="#465f6a")),
        rx.table.cell(rx.text(item["output_tokens"], color="#465f6a")),
        rx.table.cell(rx.text(item["cost_usd"], color="#315866", weight="medium")),
        rx.table.cell(rx.text(item["error_code"], size="1", color="#8d4848")),
        on_click=State.load_request_detail(item["request_id"]),
        cursor="pointer",
        _hover={"background": "rgba(225, 247, 249, 0.55)"},
    )


def requests_page() -> rx.Component:
    return page(
        "Requests",
        "Recent recorded calls for the selected project. Prompts, responses, and credentials are never listed.",
        card(
            "Request history",
            rx.hstack(
                rx.vstack(
                    rx.text("Find requests", size="2", weight="bold", color="#315866"),
                    rx.text("Filter by outcome or a time window.", size="1", color="#4e6872"),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("refresh_cw", size=15),
                    "Refresh",
                    on_click=State.load_recent_requests,
                    variant="soft",
                    color_scheme="cyan",
                    disabled=State.recent_loading,
                ),
                rx.cond(State.recent_loading, rx.spinner(size="2", color_scheme="cyan")),
                spacing="3",
                align="center",
                width="100%",
            ),
            rx.form(
                rx.grid(
                    field(
                        "Status",
                        rx.select(
                            ["all", "success", "error"],
                            value=State.recent_status_filter,
                            on_change=State.set_recent_status_filter,
                            width="100%",
                        ),
                    ),
                    field(
                        "Since (UTC)",
                        rx.input(
                            name="since",
                            type="datetime-local",
                            value=State.recent_since,
                            on_change=State.set_recent_since,
                            width="100%",
                        ),
                    ),
                    field(
                        "Until (UTC)",
                        rx.input(
                            name="until",
                            type="datetime-local",
                            value=State.recent_until,
                            on_change=State.set_recent_until,
                            width="100%",
                        ),
                    ),
                    rx.button(
                        rx.icon("list_filter", size=15),
                        "Apply filters",
                        type="submit",
                        variant="soft",
                        color_scheme="cyan",
                        width="100%",
                    ),
                    columns={"initial": "1", "sm": "2", "xl": "4"},
                    spacing="3",
                    align_items="end",
                    width="100%",
                ),
                on_submit=State.set_recent_time_range,
                width="100%",
            ),
            rx.hstack(
                rx.icon("mouse_pointer_2", size=14, color="#526d78"),
                rx.text("Select a row to inspect its safe metadata.", size="1", color="#4e6872"),
                spacing="2",
                align="center",
            ),
            rx.cond(
                State.recent_error != "",
                rx.callout(State.recent_error, icon="info", color_scheme="red", width="100%"),
                rx.cond(
                    State.recent_total == 0,
                    rx.center(
                        rx.vstack(
                            rx.center(
                                rx.icon("activity", size=23, color="#258ea5"),
                                width="54px",
                                height="54px",
                                border_radius="19px",
                                background="linear-gradient(145deg, #d9f5f7, #f2fbfc)",
                            ),
                            rx.cond(
                                State.recent_has_filters,
                                rx.text("No requests match these filters", size="3", weight="bold", color="#315866"),
                                rx.text("No requests recorded yet", size="3", weight="bold", color="#315866"),
                            ),
                            rx.text("Try another status or time range, or refresh after sending a request.", size="2", color="#4e6872", text_align="center"),
                            spacing="3",
                            align="center",
                        ),
                        min_height="240px",
                        width="100%",
                        border="1px dashed rgba(76, 161, 183, .24)",
                        border_radius="18px",
                        background="rgba(247, 253, 253, .72)",
                    ),
                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    *[
                                        rx.table.column_header_cell(
                                            label,
                                            color="#45616d",
                                            font_size="11px",
                                            font_weight="bold",
                                            letter_spacing="0.07em",
                                            text_transform="uppercase",
                                            white_space="nowrap",
                                            padding="12px 14px",
                                        )
                                        for label in ["Time", "Status", "Model", "Provider", "Latency ms", "Input tokens", "Output tokens", "Cost USD", "Error"]
                                    ]
                                ),
                                background="rgba(230, 247, 249, 0.72)",
                            ),
                            rx.table.body(rx.foreach(State.recent_requests, _request_row)),
                            variant="surface",
                            size="2",
                            width="100%",
                            border="1px solid rgba(85, 169, 189, 0.15)",
                            border_radius="15px",
                            overflow="hidden",
                        ),
                        width="100%",
                        overflow_x="auto",
                    ),
                ),
            ),
            rx.hstack(
                rx.hstack(
                    rx.icon("rows_3", size=15, color="#496b76"),
                    rx.text(State.recent_range_start, "–", State.recent_range_end, " of ", State.recent_total, " requests", size="2", color="#3f5d68"),
                    spacing="2",
                    align="center",
                ),
                rx.spacer(),
                rx.button(rx.icon("chevron_left", size=15), "Previous", on_click=State.previous_recent_page, disabled=State.recent_offset == 0, variant="soft", color_scheme="cyan"),
                rx.button("Next", rx.icon("chevron_right", size=15), on_click=State.next_recent_page, disabled=State.recent_offset + 25 >= State.recent_total, variant="soft", color_scheme="cyan"),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            description="Project-scoped history. Prompts, responses, and credentials are excluded.",
        ),
        rx.cond(
            State.recent_detail != "",
            card(
                "Selected request details",
                rx.hstack(
                    rx.icon("shield_check", size=16, color="#258ea5"),
                    rx.text("Safe metadata only", size="1", weight="medium", color="#4c6772"),
                    spacing="2",
                    align="center",
                ),
                rx.box(
                    rx.code_block(State.recent_detail, language="json", width="100%"),
                    width="100%",
                    overflow_x="auto",
                    border_radius="14px",
                ),
            ),
        ),
        show_context=True,
    )
