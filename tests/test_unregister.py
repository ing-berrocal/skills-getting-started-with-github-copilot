import unittest
from unittest.mock import patch

import httpx

from src.app import activities, app


class UnregisterTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.activities_patch = patch.dict(
            activities,
            {"Chess Club": {"participants": ["student+test@example.com", "other@example.com"]}},
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        )
        self.addAsyncCleanup(self.client.aclose)

    async def test_unregister_removes_only_selected_student(self):
        response = await self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student+test@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            (await self.client.get("/activities")).json()["Chess Club"]["participants"],
            ["other@example.com"],
        )

    async def test_unregister_missing_student_or_activity(self):
        for activity, email in (
            ("Chess Club", "missing@example.com"),
            ("Missing Club", "student+test@example.com"),
        ):
            with self.subTest(activity=activity):
                response = await self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(len(activities["Chess Club"]["participants"]), 2)

    async def test_unregister_removes_legacy_duplicate_signups(self):
        activities["Chess Club"]["participants"].append("student+test@example.com")
        response = await self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student+test@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
