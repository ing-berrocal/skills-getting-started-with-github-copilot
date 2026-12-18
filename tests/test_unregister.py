import pytest


def test_unregister_removes_only_selected_student(client, activity_data):
    # Arrange
    email = "student+test@example.com"

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
    assert activities_response.json()["Chess Club"]["participants"] == [
        "other@example.com"
    ]


@pytest.mark.parametrize(
    ("activity", "email", "detail"),
    [
        ("Chess Club", "missing@example.com", "Student is not signed up"),
        ("Missing Club", "student+test@example.com", "Activity not found"),
    ],
)
def test_unregister_rejects_missing_student_or_activity(
    client, activity_data, activity, email, detail
):
    # Arrange
    original_participants = activity_data["Chess Club"]["participants"].copy()

    # Act
    response = client.delete(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": detail}
    assert activity_data["Chess Club"]["participants"] == original_participants


def test_unregister_removes_legacy_duplicate_signups(client, activity_data):
    # Arrange
    email = "student+test@example.com"
    activity_data["Chess Club"]["participants"].append(email)

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
