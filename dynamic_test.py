from playwright.sync_api import Page, Browser, expect, TimeoutError
import pytest

DELAY_URL = "http://uitestingplayground.com/loaddelay"

@pytest.fixture(scope="session")
def browser_type_launch_args():
    return {
        "headless": False,
        "slow_mo": 500,
    }

def test_dynamic_id(page: Page):
    page.goto("http://uitestingplayground.com/dynamicid")

    button = page.get_by_role('button', name='Button with Dynamic ID')
    expect(button).to_be_visible()

    page.close()

def test_multi_button(page: Page):
    page.goto("http://uitestingplayground.com/classattr")

    button = page.locator('button.btn-primary')
    # xpath_button = page.locator("//button[ contains(@class, 'btn-primary')]")
    expect(button).to_be_visible()

    page.close()

def test_hidden_layers(page: Page):
    page.goto("http://uitestingplayground.com/hiddenlayers")

    green_btn = page.locator('button#greenButton')
    green_btn.click()
    with pytest.raises(TimeoutError) as error_info:
        green_btn.click()
    page.close()

def test_load_delay(page: Page):
    page.goto("http://uitestingplayground.com")

    delay_btn = page.get_by_role('link', name='Load Delay')
    delay_btn.click()
    assert page.url == DELAY_URL
    after_delay_btn = page.get_by_role('button', name='Button Appearing After Delay')
    after_delay_btn.wait_for(timeout=10_000)
    expect(after_delay_btn).to_be_visible()
    page.close()

def test_ajax_data(page: Page):
    page.goto("http://uitestingplayground.com/ajax")

    ajax_btn = page.get_by_role('button', name='Button Triggering AJAX Request')
    ajax_btn.click()
    data_ajax = page.locator('p.bg-success')
    data_ajax.wait_for()
    expect(data_ajax).to_be_visible()

    page.close()

def test_click_action(page: Page):
    page.goto("http://uitestingplayground.com/click")

    dom_btn = page.get_by_role('button', name='Button That Ignores DOM Click Event')
    dom_btn.click()
    expect(dom_btn).to_have_class('btn btn-success')

    page.close()

def test_text_input(page: Page):
    page.goto("http://uitestingplayground.com/textinput")

    input_field = page.locator('input#newButtonName')
    expect(input_field).to_be_editable()
    input_field.fill("New name for button")
    update_btn = page.locator('button#updatingButton')
    update_btn.click()
    expect(update_btn).to_contain_text("New name for button")

    page.close()

def test_scrollbar(page: Page):
    page.goto("http://uitestingplayground.com/scrollbars")

    hidding_btn = page.locator('button#hidingButton')
    hidding_btn.scroll_into_view_if_needed()
    expect(hidding_btn).to_be_visible()
    page.screenshot(path='test_scroll_btn.jpg')

    page.close()

def test_dynamic_table(page: Page):
    page.goto("http://uitestingplayground.com/dynamictable")

    label = page.locator('p.bg-warning').inner_text()
    CPU_percent = label.split()[-1]

    column_headers = page.get_by_role("columnheader")
    cpu_column = None
    for column in range(column_headers.count()):
        column_header = column_headers.nth(column)
        if column_header.inner_text() == "CPU":
            cpu_column = column
            break
    assert cpu_column is not None

    row_group = page.get_by_role("rowgroup").last
    chrome_row = row_group.get_by_role("row").filter(
        has_text="Chrome"
    )
    chrome_cpu = chrome_row.get_by_role("cell").nth(cpu_column)
    expect(chrome_cpu).to_contain_text(CPU_percent)

    page.close()

def test_verify_text(page: Page):
    page.goto("http://uitestingplayground.com/verifytext")

    text = page.locator('div.bg-primary').get_by_text("Welcome")
    expect(text).to_have_text("Welcome UserName!")

    page.close()

def test_progress_bar(page: Page):
    page.goto("http://uitestingplayground.com/progressbar")

    start_btn = page.get_by_role('button', name='Start')
    stop_btn = page.get_by_role('button', name='Stop')
    progress_bar = page.locator('div#progressBar')

    start_btn.click()
    while True:
        value = int(progress_bar.get_attribute("aria-valuenow"))
        if value >= 75:
            stop_btn.click()
            break
    expect(progress_bar).to_have_text("75%")

    page.close()

def test_visibility_ui(page: Page):
    page.goto("http://uitestingplayground.com/visibility")

    hide_btn = page.get_by_role('button', name='Hide')
    removed_btn = page.get_by_role('button', name='Removed')
    zero_width_btn = page.get_by_role('button', name='Zero Width')
    overlapped_btn = page.get_by_role('button', name='Overlapped')
    opacity_btn = page.get_by_role('button', name='Opacity 0')
    visibility_hidden_btn = page.locator('#invisibleButton')
    display_none_btn = page.locator('#notdisplayedButton')
    offscreen_btn = page.get_by_role('button', name='Offscreen')

    hide_btn.click()
    expect(removed_btn).to_be_hidden()
    expect(zero_width_btn).to_have_css("width", "0px")
    with pytest.raises(TimeoutError):
        overlapped_btn.click(timeout=2000)
    expect(opacity_btn).to_have_css("opacity", "0")
    expect(visibility_hidden_btn).to_have_css("visibility", "hidden")
    expect(display_none_btn).to_have_css("display", "none")
    expect(offscreen_btn).not_to_be_in_viewport()

    page.close()

def test_sample_app(page: Page):
    page.goto("http://uitestingplayground.com/sampleapp")

    input_username = page.get_by_placeholder("User Name")
    input_password = page.locator('input[type="Password"]')
    login_btn = page.get_by_role("button", name='Log In')
    login_status = page.locator("#loginstatus")

    expect(input_username).to_be_editable()
    username = "test_user_name"
    input_username.fill(username)
    input_password.fill("pwd")
    login_btn.click()
    expect(login_status).to_have_text(f"Welcome, {username}!")

    page.close()

def test_mouse_over(page: Page):
    page.goto("http://uitestingplayground.com/mouseover")

    click_me_btn = page.get_by_text("Click me")
    click_count = page.locator("#clickCount")

    link_btn = page.get_by_text("Link Button")
    click_btn_count = page.locator("#clickButtonCount")

    initial_click_count = int(click_count.inner_text())
    initial_click_btn_count = int(click_btn_count.inner_text())

    click_me_btn.hover()
    click_me_btn.dblclick()

    link_btn.hover()
    link_btn.dblclick()

    expect(click_count).to_have_text(str(initial_click_count + 2))
    expect(click_btn_count).to_have_text(str(initial_click_btn_count + 2))

    page.close()

def test_non_breaking_space(page: Page):
    page.goto("http://uitestingplayground.com/nbsp")

    my_btn = page.locator("//button[text()='My\u00a0Button']")
    expect(my_btn).to_be_visible()
    my_btn.click()

    page.close()

def test_overlapped_element(page: Page):
    page.goto("http://uitestingplayground.com/overlapped")

    name_input = page.get_by_placeholder("Name")
    div = name_input.locator("..")
    div.hover()
    page.mouse.wheel(0, 200)

    text = "New name test"
    expect(name_input).to_be_editable()
    name_input.click()
    name_input.type(text)
    page.screenshot(path="scroll_to_name.png")

    expect(name_input).to_have_value(text)

    page.close()