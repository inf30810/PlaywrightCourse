from playwright.sync_api import *
import pytest

@pytest.fixture
def api_context(playwright: Playwright) -> APIRequestContext:
    api_context = playwright.request.new_context(
        base_url="https://dummyjson.com/",
        extra_http_headers={"Content-Type": "application/json"}
    )
    yield api_context
    api_context.dispose()

def on_api_call(route: Route):
    route.fulfill(
        json={
            "firstName": 'test_first_name',
            "lastName": 'test_last_name'
        }
    )

def test_users_api(page: Page):
    response = page.goto("https://dummyjson.com/users/1")
    user_data = response.json()

    assert "firstName" in user_data
    assert "lastName" in user_data
    assert user_data["firstName"] == "Emily"
    assert user_data["lastName"] == "Johnson"

def test_users_api2(api_context: APIRequestContext):
    response = api_context.get("users/1")
    user_data = response.json()

    assert "firstName" in user_data
    assert "lastName" in user_data
    assert user_data["firstName"] == "Emily"
    assert user_data["lastName"] == "Johnson"

def test_users_search(api_context: APIRequestContext):
    query = "Emily"
    response = api_context.get(f"users/search?q={query}")
    users_data = response.json()
    print("Users found:", users_data['total'])

    for user in users_data['users']:
        assert query in user["firstName"]

def test_users_create(api_context: APIRequestContext):
    payload = {
            "firstName": 'test_first_name',
            "lastName": 'test_last_name',
            "age": 36
        }
    response = api_context.post(
        "users/add",
        data= payload
    )
    user_data = response.json()
    assert response.status == 201
    assert user_data["id"] == 209
    assert user_data["firstName"] == payload["firstName"]

def test_users_update(api_context: APIRequestContext):
    payload = {
            "firstName": 'test_first_name_update',
            "lastName": 'test_last_name_update',
            "age": 36
        }
    response = api_context.put(
        "users/2",
        data= payload
    )
    user_data = response.json()
    assert response.status == 200
    assert user_data["firstName"] == payload["firstName"]

def test_users_delete(api_context: APIRequestContext):
    # perfect end-to-end scenario, but DummyJSON is not allowed to create new user therefore user can't delete recently created user
    # payload = {
    #         "firstName": 'test_first_name_for_delete',
    #         "lastName": 'test_last_name_for_delete',
    #         "age": 36
    #     }
    # response = api_context.post(
    #     "users/add",
    #     data= payload
    # )
    # user_data = response.json()
    # user_id = user_data["id"]
    # delete_response = api_context.delete(f"users/{user_id}")
    # deleted_user = delete_response.json()
    #
    # assert delete_response.status == 200
    # assert deleted_user["isDeleted"] is True

    # another scenario
    user_id = 1
    delete_response = api_context.delete(f"users/{user_id}")
    deleted_user = delete_response.json()

    assert delete_response.status == 200
    assert deleted_user["id"] == user_id
    assert deleted_user["isDeleted"] is True

def test_mock(page: Page):
    USERS_API_URL = "https://dummyjson.com/users"
    page.route(USERS_API_URL, on_api_call)
    response = page.goto(USERS_API_URL)
    print("Got data",response.json())