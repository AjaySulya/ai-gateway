import reflex as rx

from ..components import agent_select, card, field, page, requires_project
from ..state import PLAYGROUND_EXAMPLES, State


def _registered_models() -> rx.Component:
    return rx.cond(
        State.model_names.length() > 0,
        rx.hstack(
            rx.text("Registered models", size="1", weight="bold", color="#4e6872"),
            rx.foreach(
                State.model_names,
                lambda name: rx.badge(
                    name,
                    variant="soft",
                    color_scheme="cyan",
                    cursor="pointer",
                    on_click=State.edit_pg_model(name),
                ),
            ),
            spacing="2",
            wrap="wrap",
            align="center",
        ),
    )


def _request_card() -> rx.Component:
    return card(
        "Request",
        rx.grid(
            field(
                "Project API key",
                rx.input(
                    value=State.pg_api_key,
                    on_change=State.edit_pg_api_key,
                    type="password",
                    placeholder="sk-proj-...",
                    width="100%",
                ),
                hint="The gateway derives project access from the key. Pasted keys aren’t checked against the selection above.",
            ),
            field("Agent (optional)", agent_select()),
            columns={"initial": "1", "lg": "2"},
            spacing="4",
            width="100%",
        ),
        rx.cond(
            State.pg_project_key_note != "",
            rx.hstack(
                rx.icon("info", size=14, color="#278ba2"),
                rx.text(State.pg_project_key_note, size="1", color="#3f5d68"),
                spacing="2",
                align="center",
                padding="9px 12px",
                border_radius="12px",
                background="rgba(226, 248, 250, .72)",
            ),
        ),
        field(
            "Model",
            rx.input(
                value=State.pg_model,
                on_change=State.edit_pg_model,
                placeholder="llama-3.1-8b-instant",
                width="100%",
            ),
            hint="Type any name. An unregistered or disallowed model shows how the gateway refuses it.",
        ),
        _registered_models(),
        field(
            "System prompt (optional)",
            rx.text_area(value=State.pg_system, on_change=State.edit_pg_system, rows="3", width="100%", resize="vertical"),
        ),
        field(
            "Message",
            rx.text_area(value=State.pg_message, on_change=State.edit_pg_message, rows="6", width="100%", resize="vertical"),
        ),
        rx.hstack(
            rx.text("Start with an example", size="1", weight="bold", color="#4e6872"),
            *[
                rx.button(
                    label,
                    size="1",
                    variant="soft",
                    color_scheme="cyan",
                    on_click=State.use_example(label),
                )
                for label in PLAYGROUND_EXAMPLES
            ],
            spacing="2",
            wrap="wrap",
            align="center",
        ),
        rx.hstack(
            rx.button(
                rx.cond(State.pg_busy, rx.spinner(size="2"), rx.icon("send", size=16)),
                "Send request",
                on_click=State.send_chat,
                disabled=State.pg_busy,
                color_scheme="cyan",
                size="3",
            ),
            rx.button(
                rx.icon("copy", size=15),
                "Copy cURL",
                variant="soft",
                color_scheme="gray",
                on_click=rx.set_clipboard(State.pg_curl),
                disabled=State.pg_curl == "",
            ),
            spacing="3",
            wrap="wrap",
        ),
        rx.cond(
            State.pg_busy,
            rx.hstack(rx.spinner(size="2", color_scheme="cyan"), rx.text("Sending request…", size="2", color="#4c6772"), spacing="2", align="center"),
        ),
    )


def _response_card() -> rx.Component:
    return card(
        "Response",
        rx.hstack(
            rx.badge(State.pg_status_text, color_scheme=State.pg_status_color, size="2", variant="soft"),
            rx.hstack(rx.icon("timer", size=14, color="#526d78"), rx.text(State.pg_latency_ms, " ms", size="2", color="#465f6a"), spacing="1", align="center"),
            rx.cond(
                State.pg_tokens != "",
                rx.hstack(rx.icon("zap", size=14, color="#8d6819"), rx.text(State.pg_tokens, " tokens", size="2", color="#465f6a"), spacing="1", align="center"),
            ),
            rx.cond(
                State.pg_retry_after != "",
                rx.badge("Retry after ", State.pg_retry_after, " s", color_scheme="amber", variant="soft"),
            ),
            spacing="3",
            align="center",
            wrap="wrap",
        ),
        rx.cond(
            State.pg_error_detail != "",
            rx.callout(State.pg_error_detail, icon="info", color_scheme="red", width="100%"),
        ),
        rx.cond(
            State.pg_reply != "",
            rx.box(
                rx.markdown(State.pg_reply),
                padding="18px",
                border="1px solid rgba(84, 166, 186, .14)",
                border_radius="18px",
                background="linear-gradient(145deg, rgba(240,251,252,.86), rgba(255,255,255,.96))",
                width="100%",
            ),
        ),
        rx.accordion.root(
            rx.accordion.item(
                header="Raw JSON",
                content=rx.code_block(State.pg_raw, language="json", width="100%"),
                value="raw-json",
            ),
            type="single",
            collapsible=True,
            width="100%",
        ),
    )


def _response_placeholder() -> rx.Component:
    return card(
        "Response",
        rx.center(
            rx.vstack(
                rx.center(
                    rx.icon("audio_lines", size=24, color="#238fa6"),
                    width="58px",
                    height="58px",
                    border_radius="20px",
                    background="linear-gradient(145deg, rgba(212,247,249,.95), rgba(242,252,252,.95))",
                    box_shadow="inset 0 1px 0 white, 0 8px 20px rgba(45, 144, 165, .08)",
                ),
                rx.text("Your response will appear here", size="3", weight="bold", color="#315866"),
                rx.text("Send a request to inspect the reply, latency, token usage, and raw JSON.", size="2", color="#4e6872", text_align="center", max_width="280px", line_height="1.6"),
                spacing="3",
                align="center",
            ),
            min_height="290px",
            width="100%",
            border="1px dashed rgba(76, 161, 183, .28)",
            border_radius="18px",
            background="radial-gradient(ellipse at 50% 0%, rgba(205,243,247,.45), transparent 62%), rgba(248,253,253,.74)",
        ),
    )


def playground_page() -> rx.Component:
    return page(
        "Playground",
        "Send a real request through the gateway and see exactly what comes back.",
        requires_project(
            rx.grid(
                _request_card(),
                rx.cond(State.pg_has_result, _response_card(), _response_placeholder()),
                columns={"initial": "1", "xl": "2"},
                spacing="5",
                width="100%",
            ),
        ),
    )
