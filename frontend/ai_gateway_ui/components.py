"""Layout and small building blocks shared by every page."""

import reflex as rx

from .state import State

NAV_ITEMS = [
    ("Dashboard", "/", "layout_dashboard"),
    ("Workspace", "/workspace", "folder"),
    ("Providers and models", "/providers", "server"),
    ("Policies", "/policies", "shield"),
    ("API keys", "/api-keys", "key"),
    ("Playground", "/playground", "message_square"),
    ("Requests", "/requests", "activity"),
]


def _nav_row(label: str, icon: str, background) -> rx.Component:
    return rx.hstack(
        rx.icon(icon, size=17, color=rx.color("accent", 9)),
        rx.text(label, size="2", weight="medium"),
        spacing="3",
        align="center",
        width="100%",
        padding="11px 13px",
        border_radius="12px",
        background=background,
        color="#174257",
        transition="all 160ms ease",
        _hover={"background": "rgba(174, 235, 246, 0.52)", "transform": "translateX(2px)"},
    )


def _nav_item(label: str, href: str, icon: str) -> rx.Component:
    return rx.link(
        rx.cond(
            State.router.page.path == href,
            _nav_row(label, icon, rx.color("accent", 4)),
            _nav_row(label, icon, "transparent"),
        ),
        href=href,
        on_click=State.close_mobile_menu,
        underline="none",
        width="100%",
    )


def sidebar(mobile: bool = False) -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.center(
                rx.icon("layers_3", size=21, color="white"),
                width="42px",
                height="42px",
                border_radius="14px",
                background="linear-gradient(145deg, #39c8dc 0%, #168eb8 58%, #147c9d 100%)",
                box_shadow="inset 0 1px 0 rgba(255,255,255,.55), 0 7px 16px rgba(31,157,188,.24)",
            ),
            rx.vstack(
                rx.heading("AI Gateway", size="4", color="#123d52", font_family="'Manrope', 'DM Sans', sans-serif"),
                rx.text("CONTROL CENTER", size="1", weight="bold", color="#3f6370", letter_spacing="0.11em"),
                spacing="0",
                align="start",
            ),
            align="center",
            spacing="2",
            padding="4px 8px 22px 8px",
        ),
        rx.text("WORKSPACE", size="1", weight="bold", color="#496b76", letter_spacing="0.12em", padding="0 12px 8px"),
        *[_nav_item(*item) for item in NAV_ITEMS],
        rx.spacer(),
        rx.box(
            rx.hstack(
                rx.center(
                    rx.icon("user_round", size=17, color="#167d98"),
                    width="36px",
                    height="36px",
                    border_radius="50%",
                    background="linear-gradient(145deg, #d7f7f7, #a8e6eb)",
                ),
                rx.vstack(
                    rx.text(State.user_email, size="1", weight="medium", color="#315563", max_width="150px", overflow="hidden", text_overflow="ellipsis", white_space="nowrap"),
                    rx.text("Signed in", size="1", color="#4e6b76"),
                    spacing="0",
                    align="start",
                    min_width="0",
                ),
                rx.spacer(),
                rx.icon_button(
                    rx.icon("log_out", size=16),
                    variant="ghost",
                    color_scheme="gray",
                    on_click=State.logout,
                    aria_label="Sign out",
                ),
                width="100%",
                align="center",
                spacing="2",
            ),
            width="100%",
            padding="10px 8px 4px",
            border_top="1px solid rgba(83, 157, 176, 0.18)",
        ),
        width=["100%", "100%", "256px"] if mobile else "256px",
        display=["flex", "flex", "none"] if mobile else ["none", "none", "flex"],
        min_width=["100%", "100%", "256px"] if mobile else "256px",
        height="100vh",
        padding="20px 16px 16px",
        position="sticky",
        top="0",
        border_right="1px solid rgba(83, 157, 176, 0.19)",
        background="rgba(250, 254, 255, 0.82)",
        backdrop_filter="blur(22px)",
        box_shadow="8px 0 35px rgba(26, 111, 138, 0.035)",
        spacing="2",
        align="start",
    )


def _selector(items, value, on_change, placeholder: str, label: str) -> rx.Component:
    return rx.vstack(
        rx.text(label, size="1", weight="medium", color="#486674"),
        rx.select.root(
            rx.select.trigger(placeholder=placeholder, width="220px"),
            rx.select.content(
                rx.foreach(items, lambda item: rx.select.item(item["name"], value=item["id"]))
            ),
            value=value,
            on_change=on_change,
        ),
        spacing="1",
        align="start",
    )


def context_bar() -> rx.Component:
    return rx.hstack(
        _selector(State.orgs, State.selected_org_id, State.select_org, "No organization", "Organization"),
        _selector(State.teams, State.selected_team_id, State.select_team, "No team", "Team"),
        _selector(State.projects, State.selected_project_id, State.select_project, "No project", "Project"),
        spacing="3",
        wrap="wrap",
        width="100%",
        padding="14px 16px",
        border="1px solid rgba(78, 166, 190, 0.18)",
        border_radius="18px",
        background="rgba(255, 255, 255, 0.72)",
        backdrop_filter="blur(12px)",
        box_shadow="0 8px 24px rgba(40, 122, 147, 0.04)",
    )


def agent_select() -> rx.Component:
    return rx.select.root(
        rx.select.trigger(width="220px"),
        rx.select.content(
            rx.select.item("No agent", value="none"),
            rx.foreach(State.agents, lambda agent: rx.select.item(agent["name"], value=agent["id"])),
        ),
        value=State.selected_agent_id,
        on_change=State.select_agent,
    )


def page(title: str, subtitle: str, *children, show_context: bool = True) -> rx.Component:
    header = [
        rx.hstack(
            rx.button(rx.icon("menu", size=18), "Menu", variant="soft", color_scheme="cyan", on_click=State.toggle_mobile_menu),
            rx.heading("AI Gateway", size="4", color="#123d52", font_family="'Manrope', 'DM Sans', sans-serif"),
            display=["flex", "flex", "none"],
            align="center",
            spacing="3",
            width="100%",
        ),
        rx.cond(State.mobile_menu_open, rx.box(sidebar(mobile=True), display=["block", "block", "none"], position="fixed", inset="0", z_index="20", background="rgba(18, 61, 82, 0.18)", backdrop_filter="blur(5px)", on_click=State.close_mobile_menu)),
        rx.vstack(
            rx.hstack(
                rx.text("GATEWAY CONSOLE", size="1", weight="bold", color="#176d7c", letter_spacing="0.13em"),
                rx.icon("chevron_right", size=13, color="#597984"),
                rx.text(title, size="1", weight="medium", color="#506b76"),
                align="center",
                spacing="1",
            ),
            rx.heading(title, size="8", color="#123d52", letter_spacing="-0.035em", font_family="'Manrope', 'DM Sans', sans-serif"),
            rx.text(subtitle, size="3", color="#4c6772", max_width="760px", line_height="1.65"),
            spacing="1",
            align="start",
        )
    ]
    if show_context:
        header.append(context_bar())
    header.extend(
        [
            rx.cond(State.page_loading, rx.progress(value=40, width="100%", color_scheme="cyan")),
            rx.cond(
                State.page_error != "",
                rx.hstack(
                    rx.callout(State.page_error, icon="info", color_scheme="amber", width="100%"),
                    rx.button("Retry", on_click=State.retry_current_page, variant="soft", color_scheme="cyan"),
                    align="center",
                    width="100%",
                ),
            ),
        ]
    )
    return rx.cond(
        State.logged_in,
        rx.hstack(
            sidebar(),
            rx.box(
                rx.vstack(
                    *header,
                    *children,
                    spacing="6",
                    align="start",
                    width="100%",
                    max_width="1240px",
                ),
                padding=["20px 16px 40px", "28px 30px 48px", "38px 48px 56px"],
                flex="1",
                min_width="0",
                min_height="100vh",
                background="radial-gradient(ellipse at 78% 0%, rgba(113, 226, 236, 0.22), transparent 33%), radial-gradient(ellipse at 7% 23%, rgba(172, 231, 247, 0.26), transparent 32%), linear-gradient(155deg, #f1fbfd 0%, #f7fcfd 38%, #f3f9fb 100%)",
            ),
            spacing="0",
            align="start",
            width="100%",
            min_height="100vh",
            background="#f3f9fb",
        ),
        rx.center(
            rx.vstack(rx.spinner(color_scheme="cyan"), rx.text("Checking your session...", color="#4c6772"), align="center"),
            height="100vh",
            width="100%",
            background="radial-gradient(ellipse at 50% 0%, rgba(113, 226, 236, 0.25), transparent 55%), #f3f9fb",
        ),
    )


def requires_project(*children) -> rx.Component:
    return rx.cond(
        State.has_project,
        rx.vstack(*children, spacing="5", align="start", width="100%"),
        rx.callout(
            "Choose a project above to continue. To create one, go to Workspace.",
            icon="info",
            width="100%",
        ),
    )


def card(title: str, *children, description: str = "") -> rx.Component:
    header = [rx.heading(title, size="4", color="#17485d", font_family="'Manrope', 'DM Sans', sans-serif")]
    if description:
        header.append(rx.text(description, size="2", color="#4c6772"))
    return rx.card(
        rx.vstack(
            rx.vstack(*header, spacing="1", align="start"),
            *children,
            spacing="4",
            align="start",
            width="100%",
        ),
        width="100%",
        size="3",
        variant="surface",
        border="1px solid rgba(85, 169, 189, 0.19)",
        border_radius="22px",
        background="rgba(255, 255, 255, 0.83)",
        backdrop_filter="blur(16px)",
        box_shadow="0 12px 36px rgba(26, 111, 138, 0.065), inset 0 1px 0 rgba(255,255,255,0.92)",
    )


def field(label: str, control: rx.Component, hint: str = "") -> rx.Component:
    parts = [rx.text(label, size="2", weight="medium", color="#244b5a"), control]
    if hint:
        parts.append(rx.text(hint, size="1", color="#4e6872", line_height="1.45"))
    return rx.vstack(*parts, spacing="1", align="start")


def data_table(headers: list[str], rows, row_fn, empty_text: str) -> rx.Component:
    table = rx.cond(
        rows.length() > 0,
        rx.table.root(
            rx.table.header(
                rx.table.row(
                    *[
                        rx.table.column_header_cell(
                            h,
                            color="#45616d",
                            font_size="11px",
                            font_weight="bold",
                            letter_spacing="0.07em",
                            text_transform="uppercase",
                            white_space="nowrap",
                            padding="12px 14px",
                        )
                        for h in headers
                    ]
                ),
                background="rgba(230, 247, 249, 0.72)",
            ),
            rx.table.body(rx.foreach(rows, row_fn)),
            variant="surface",
            size="2",
            width="100%",
            border="1px solid rgba(85, 169, 189, 0.15)",
            border_radius="15px",
            overflow="hidden",
        ),
        rx.text(empty_text, size="2", color="#4e6872"),
    )
    return rx.box(table, width="100%", overflow_x="auto")


def prerender_fallback() -> rx.Component:
    """Small static shell while the interactive Reflex app hydrates."""
    return rx.center(
        rx.vstack(rx.spinner(color_scheme="cyan"), rx.text("Loading AI Gateway Console…", color="#3d5965"), align="center"),
        min_height="100vh",
        background="#f8fafc",
    )


def active_badge(flag, on_label: str = "Active", off_label: str = "Inactive") -> rx.Component:
    return rx.cond(
        flag == "true",
        rx.badge(on_label, color_scheme="green", variant="soft"),
        rx.badge(off_label, color_scheme="gray", variant="soft"),
    )
