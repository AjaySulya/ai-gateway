import reflex as rx

from ..components import field
from ..state import State

# The order a request really takes through the gateway - a true sequence, so numbering is honest here.
PIPELINE = [
    "Authenticate the project API key",
    "Rate limit",
    "Check policy",
    "Check budget",
    "Validate the request",
    "Scan for injection and personal data",
    "Route to a provider",
    "Retry or fail over",
    "Record usage",
]


def _pipeline_panel() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.center(
                rx.icon("layers_3", size=22, color="#fff"),
                width="46px",
                height="46px",
                border_radius="16px",
                background="linear-gradient(145deg, rgba(255,255,255,.3), rgba(255,255,255,.12))",
                border="1px solid rgba(255,255,255,.42)",
                box_shadow="inset 0 1px 0 rgba(255,255,255,.55), 0 9px 20px rgba(4,65,102,.15)",
            ),
            rx.vstack(
                rx.heading("AI Gateway", size="4", color="white"),
                rx.text("CONTROL CENTER", size="1", weight="bold", color="rgba(242,253,255,.94)", letter_spacing="0.13em"),
                spacing="0",
                align="start",
            ),
            align="center",
            spacing="3",
        ),
        rx.box(height="40px"),
        rx.text("ONE GATEWAY. EVERY MODEL.", size="1", weight="bold", color="#d4fbff", letter_spacing="0.17em"),
        rx.heading("A clearer view of your AI stack.", size="8", color="white", letter_spacing="-0.04em", line_height="1.08", max_width="480px"),
        rx.text(
            "Route requests, shape policy, and keep an eye on usage from one calm place.",
            size="3",
            color="rgba(245,253,255,.96)",
            line_height="1.7",
            max_width="440px",
        ),
        rx.grid(
            *[
                rx.hstack(
                    rx.center(
                        rx.text(str(index + 1).zfill(2), size="1", weight="bold", color="#e5fcff"),
                        width="31px",
                        height="31px",
                        flex_shrink="0",
                        border_radius="11px",
                        background="rgba(255,255,255,.17)",
                        border="1px solid rgba(255,255,255,.22)",
                    ),
                    rx.text(step, size="1", weight="medium", color="white", line_height="1.45"),
                    spacing="3",
                    align="center",
                    min_height="52px",
                    padding="8px 10px",
                    border_radius="15px",
                    background="rgba(255,255,255,.1)",
                    border="1px solid rgba(255,255,255,.15)",
                )
                for index, step in enumerate(PIPELINE)
            ],
            columns={"initial": "1", "sm": "2"},
            spacing="2",
            width="100%",
        ),
        rx.text("SECURE ROUTING  ·  POLICY CONTROL  ·  LIVE VISIBILITY", size="1", weight="bold", color="rgba(242,252,255,.94)", letter_spacing="0.08em", padding_top="6px"),
        spacing="3",
        align="start",
        width="100%",
        max_width="590px",
        position="relative",
        z_index="1",
    )


def _sign_in_form() -> rx.Component:
    return rx.form(
        rx.vstack(
            field("Email", rx.input(name="email", value=State.login_email, on_change=State.edit_login_email, type="email", required=True, width="100%")),
            field("Password", rx.hstack(
                rx.input(name="password", type=rx.cond(State.login_password_visible, "text", "password"), required=True, width="100%"),
                rx.button(rx.cond(State.login_password_visible, "Hide", "Show"), type="button", on_click=State.toggle_login_password, variant="ghost", size="1"),
                width="100%",
            )),
            rx.button(rx.cond(State.auth_submitting, "Signing in…", "Sign in"), type="submit", disabled=State.auth_submitting, width="100%", size="3"),
            spacing="4",
            align="stretch",
            width="100%",
        ),
        on_submit=State.login,
        width="100%",
    )


def _setup_form() -> rx.Component:
    return rx.form(
        rx.vstack(
            rx.text(
                "Creates the first admin account. This only works while no users exist.",
                size="2",
                color="#4e6872",
            ),
            field("Your name", rx.input(name="full_name", required=True, width="100%")),
            field("Email", rx.input(name="email", value=State.login_email, on_change=State.edit_login_email, type="email", required=True, width="100%")),
            field("Password", rx.hstack(
                rx.input(name="password", type=rx.cond(State.login_password_visible, "text", "password"), required=True, width="100%"),
                rx.button(rx.cond(State.login_password_visible, "Hide", "Show"), type="button", on_click=State.toggle_login_password, variant="ghost", size="1"),
                width="100%",
            )),
            rx.button(rx.cond(State.auth_submitting, "Creating account…", "Create admin and sign in"), type="submit", disabled=State.auth_submitting, width="100%", size="3"),
            spacing="4",
            align="stretch",
            width="100%",
        ),
        on_submit=State.bootstrap_admin,
        width="100%",
    )


def login_page() -> rx.Component:
    return rx.flex(
        rx.flex(
            rx.box(
                position="absolute",
                width="380px",
                height="380px",
                top="-120px",
                right="-100px",
                border_radius="50%",
                background="radial-gradient(circle at 35% 35%, rgba(197,255,255,.48), rgba(90,222,240,.12) 44%, rgba(90,222,240,0) 72%)",
                box_shadow="0 0 0 52px rgba(203,250,255,.06), 0 0 0 104px rgba(203,250,255,.04)",
            ),
            rx.box(
                position="absolute",
                width="170px",
                height="170px",
                bottom="-46px",
                left="-35px",
                border_radius="50%",
                background="radial-gradient(circle at 38% 30%, rgba(213,255,255,.42), rgba(82,211,236,.05) 70%)",
                box_shadow="0 0 0 30px rgba(203,250,255,.045)",
            ),
            rx.center(
                _pipeline_panel(),
                width="100%",
                max_width="790px",
                padding=["34px 24px", "52px 42px", "56px 64px"],
            ),
            display=["none", "none", "flex"],
            flex="1.08",
            min_height="100vh",
            align_items="center",
            justify_content="center",
            position="relative",
            overflow="hidden",
            background="radial-gradient(ellipse at 24% 18%, rgba(101,225,239,.58), transparent 34%), radial-gradient(ellipse at 88% 88%, rgba(51,167,205,.65), transparent 38%), linear-gradient(145deg, #147b9e 0%, #0d7898 42%, #145b87 100%)",
            box_shadow="inset -1px 0 0 rgba(255,255,255,.34)",
        ),
        rx.center(
            rx.vstack(
                rx.center(
                    rx.icon("layers_3", size=20, color="white"),
                    width="44px",
                    height="44px",
                    border_radius="15px",
                    background="linear-gradient(145deg, #40c8dc, #1485a9)",
                    box_shadow="inset 0 1px 0 rgba(255,255,255,.52), 0 8px 18px rgba(24,143,173,.2)",
                ),
                rx.vstack(
                    rx.heading("Welcome back", size="7", color="#123d52", letter_spacing="-0.035em"),
                    rx.text("Sign in to your gateway workspace.", size="2", color="#4d6872"),
                    spacing="1",
                    align="start",
                ),
                rx.cond(State.auth_error != "", rx.callout(State.auth_error, icon="info", color_scheme="red", width="100%")),
                rx.tabs.root(
                    rx.tabs.list(
                        rx.tabs.trigger("Sign in", value="signin"),
                        rx.tabs.trigger("First-time setup", value="setup"),
                    ),
                    rx.tabs.content(rx.box(_sign_in_form(), padding_top="16px"), value="signin"),
                    rx.tabs.content(rx.box(_setup_form(), padding_top="16px"), value="setup"),
                    default_value="signin",
                    width="100%",
                ),
                spacing="5",
                align="start",
                width="100%",
                max_width="440px",
                padding="32px",
                border="1px solid rgba(255,255,255,.88)",
                border_radius="28px",
                background="rgba(255,255,255,.86)",
                backdrop_filter="blur(22px)",
                box_shadow="0 28px 78px rgba(24,101,127,.15), inset 0 1px 0 #fff",
            ),
            flex="1",
            min_height="100vh",
            padding=["24px 18px", "36px", "54px"],
            background="radial-gradient(ellipse at 82% 12%, rgba(160,235,242,.24), transparent 30%), radial-gradient(ellipse at 0% 90%, rgba(188,233,245,.28), transparent 34%), linear-gradient(150deg, #f1fbfc, #f8fcfd 58%, #eff9fb)",
        ),
        width="100%",
        min_height="100vh",
        background="#f2fafc",
    )
