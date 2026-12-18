import pytest


def test_root_redirects_to_static_page(client):
    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_static_page_is_served(client):
    # Act
    response = client.get("/static/index.html")

    # Assert
    assert response.status_code == 200
    assert "Mergington High School" in response.text


def test_list_activities(client, activity_data):
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant(client, activity_data):
    # Arrange
    email = "new+student@example.com"

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert activity_data["Chess Club"]["participants"] == [
        "student+test@example.com",
        "other@example.com",
        email,
    ]


@pytest.mark.parametrize(
    ("activity", "email", "status", "detail"),
    [
        ("Chess Club", "student+test@example.com", 400, "Student is already signed up"),
        ("Missing Club", "new@example.com", 404, "Activity not found"),
    ],
)
def test_signup_rejects_invalid_requests(client, activity_data, activity, email, status, detail):
    # Arrange
    original_participants = activity_data["Chess Club"]["participants"].copy()

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert activity_data["Chess Club"]["participants"] == original_participants


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    # Arrange
    original_participants = activity_data["Chess Club"]["participants"].copy()

    # Act
    response = client.request(method, "/activities/Chess%20Club/signup")

    # Assert
    assert response.status_code == 422
    assert any(error["loc"] == ["query", "email"] for error in response.json()["detail"])
    assert activity_data["Chess Club"]["participants"] == original_participants
