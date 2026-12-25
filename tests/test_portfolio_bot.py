from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config import _parse_admin_ids, load_config
from database import Database
from services.texts import dashboard_text, platform_label, project_card, short_project_row, welcome_text
from services.validators import normalize_url, normalize_version


class ConfigTests(unittest.TestCase):
    def test_parse_admin_ids_supports_comma_and_semicolon(self) -> None:
        self.assertEqual(_parse_admin_ids("101, 202;303"), {101, 202, 303})

    def test_parse_admin_ids_rejects_non_numeric(self) -> None:
        with self.assertRaises(ValueError):
            _parse_admin_ids("101,abc")

    def test_load_config_validates_required_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = str(Path(tmpdir) / "nested" / "portfolio.db")
            env = {
                "BOT_TOKEN": "123456:TEST_TOKEN_VALUE",
                "ADMIN_IDS": "111,222",
                "DB_PATH": db_file,
            }
            with patch.dict(os.environ, env, clear=True):
                cfg = load_config()
                self.assertEqual(cfg.bot_token, "123456:TEST_TOKEN_VALUE")
                self.assertEqual(cfg.admin_ids, {111, 222})
                self.assertEqual(cfg.db_path, db_file)
                self.assertTrue(Path(db_file).parent.is_dir())

    def test_load_config_rejects_placeholder_token(self) -> None:
        env = {"BOT_TOKEN": "PASTE_YOUR_BOT_TOKEN_HERE", "ADMIN_IDS": "111"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ValueError):
                load_config()


class ValidatorTests(unittest.TestCase):
    def test_normalize_url(self) -> None:
        self.assertEqual(normalize_url("github.com/user/repo"), "https://github.com/user/repo")
        self.assertEqual(normalize_url("https://demo.example.com/app"), "https://demo.example.com/app")
        self.assertIsNone(normalize_url("-"))
        self.assertIsNone(normalize_url("yo'q"))
        self.assertIsNone(normalize_url("not a url"))

    def test_normalize_version(self) -> None:
        self.assertEqual(normalize_version("1.2.3"), "v1.2.3")
        self.assertEqual(normalize_version("v2.0.0"), "v2.0.0")
        self.assertEqual(normalize_version("   "), "v1.0.0")


class TextFormatterTests(unittest.TestCase):
    def test_project_card_and_short_row_escape_html(self) -> None:
        project = {
            "id": 7,
            "name": "C++ & <Bot>",
            "category": "Telegram Bot",
            "status": "Tayyor",
            "version": "v1.0.0",
            "description": "Fast <async> bot & tools",
            "apk_file_id": None,
            "video_file_id": None,
            "github_url": "https://github.com/example/repo",
            "demo_url": None,
            "note": "Check <tags> & logs",
            "created_at": "2026-12-25 07:00:00",
            "images_count": 2,
        }
        card = project_card(project)
        self.assertIn("C++ &amp; &lt;Bot&gt;", card)
        self.assertIn("Fast &lt;async&gt; bot &amp; tools", card)
        self.assertIn("Check &lt;tags&gt; &amp; logs", card)
        self.assertIn("Telegram Bot", card)
        self.assertEqual(platform_label(project), "Telegram Bot")

        row = short_project_row(project)
        self.assertIn("C++ &amp; &lt;Bot&gt;", row)
        self.assertNotIn("<Bot>", row)

    def test_welcome_and_dashboard_texts(self) -> None:
        self.assertIn("Portfolio", welcome_text())
        dash = dashboard_text({"projects": 3, "apks": 1, "images": 5, "videos": 2})
        self.assertIn("<b>3</b>", dash)
        self.assertIn("<b>5</b>", dash)


class DatabaseTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmpdir.name) / "test_portfolio.db")
        self.db = Database(self.db_path)
        await self.db.init()

    async def asyncTearDown(self) -> None:
        self._tmpdir.cleanup()

    async def test_crud_filters_search_and_cascade_delete(self) -> None:
        pid1 = await self.db.add_project(
            {
                "name": "EduSwap Mobile",
                "category": "Flutter",
                "description": "Skill exchange mobile application",
                "apk_file_id": "apk_id_1",
                "apk_file_name": "eduswap.apk",
                "video_file_id": "vid_id_1",
                "github_url": "https://github.com/example/eduswap",
                "demo_url": "https://eduswap.example.com",
                "version": "v1.2.0",
                "status": "Tayyor",
                "note": "Release build",
                "images": [
                    {"file_id": "img_1", "file_unique_id": "u1"},
                    {"file_id": "img_2", "file_unique_id": "u2"},
                ],
            }
        )
        pid2 = await self.db.add_project(
            {
                "name": "Portfolio Bot",
                "category": "Telegram Bot",
                "description": "Personal Telegram archive bot",
                "version": "v1.0.0",
                "status": "Demo",
            }
        )

        # Retrieve and verify counts
        p1 = await self.db.get_project(pid1)
        self.assertIsNotNone(p1)
        self.assertEqual(p1["images_count"], 2)
        self.assertEqual(len(await self.db.get_images(pid1)), 2)

        # Stats
        stats = await self.db.stats()
        self.assertEqual(stats, {"projects": 2, "apks": 1, "videos": 1, "images": 2})

        # Filters & search
        self.assertEqual(await self.db.count_projects(category="Flutter"), 1)
        self.assertEqual(await self.db.count_projects(status="Demo"), 1)
        self.assertEqual(await self.db.count_projects(search="archive"), 1)
        self.assertEqual(await self.db.count_projects(with_images=True), 1)
        self.assertEqual(await self.db.count_projects(with_apk=True), 1)
        self.assertEqual(await self.db.count_projects(with_video=True), 1)

        # Update & add image
        updated = await self.db.update_project(pid2, status="Tayyor", version="v1.1.0")
        self.assertTrue(updated)
        await self.db.add_image(pid2, "img_3", "u3")
        p2 = await self.db.get_project(pid2)
        self.assertEqual(p2["status"], "Tayyor")
        self.assertEqual(p2["images_count"], 1)

        # Cascade delete removes project_images as well
        deleted = await self.db.delete_project(pid1)
        self.assertTrue(deleted)
        self.assertIsNone(await self.db.get_project(pid1))
        self.assertEqual(await self.db.get_images(pid1), [])
        stats_after = await self.db.stats()
        self.assertEqual(stats_after, {"projects": 1, "apks": 0, "videos": 0, "images": 1})


class HealthServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_health_server_returns_200_ok(self) -> None:
        import asyncio

        from services.health import start_health_server

        server = await start_health_server(port=0, host="127.0.0.1")
        try:
            port = server.sockets[0].getsockname()[1]
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(b"GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n")
            await writer.drain()
            raw = await reader.read(1024)
            writer.close()
            await writer.wait_closed()
            self.assertIn(b"HTTP/1.1 200 OK", raw)
            self.assertTrue(raw.endswith(b"OK\n"))
        finally:
            server.close()
            await server.wait_closed()


if __name__ == "__main__":
    unittest.main()
