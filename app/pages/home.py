"""Home screen: score card, estimated limit, quick actions, business health and recent activity."""
from app import components as ui, service
from app.pages import chart_points, checks_and_result

ACTIONS = (("Check score", "head_score", "score", "primary"),)


def render(conn, user) -> None:
    checks, result = checks_and_result(conn, user)
    hello = f"{ui.greeting()}, {ui.first_name(user)}".rstrip(", ")
    if result is None:
        ui.page_header(user, hello, "Home")
        ui.no_score_card()
        return
    ui.page_header(user, hello, "Home", actions=ACTIONS)
    apps = service.list_applications(conn, user["id"])
    left, right = ui.two_columns("home", "fixed")
    with left:
        ui.score_hero(result, chart_points(checks, result))
    with right:
        ui.limit_card(result)
        ui.quick_actions()
    ui.health_tiles(result["pillars"])
    ui.activity_card(checks, apps)
