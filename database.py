from __future__ import annotations

from typing import Any

import aiosqlite


class Database:
    def __init__(self, path: str) -> None:
        self.path = path

    async def init(self) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    apk_file_id TEXT,
                    apk_file_name TEXT,
                    video_file_id TEXT,
                    github_url TEXT,
                    demo_url TEXT,
                    version TEXT NOT NULL DEFAULT 'v1.0.0',
                    status TEXT NOT NULL DEFAULT 'Demo',
                    note TEXT,
                    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS project_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_id INTEGER NOT NULL,
                    file_id TEXT NOT NULL,
                    file_unique_id TEXT,
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
                )
                """
            )
            await db.execute("CREATE INDEX IF NOT EXISTS idx_projects_name ON projects(name)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_projects_category ON projects(category)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status)")
            await db.commit()

    async def add_project(self, data: dict[str, Any]) -> int:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            cursor = await db.execute(
                """
                INSERT INTO projects (
                    name, category, description, apk_file_id, apk_file_name, video_file_id,
                    github_url, demo_url, version, status, note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["name"],
                    data["category"],
                    data["description"],
                    data.get("apk_file_id"),
                    data.get("apk_file_name"),
                    data.get("video_file_id"),
                    data.get("github_url"),
                    data.get("demo_url"),
                    data.get("version") or "v1.0.0",
                    data.get("status") or "Demo",
                    data.get("note"),
                ),
            )
            project_id = int(cursor.lastrowid)
            for index, img in enumerate(data.get("images", []), start=1):
                await db.execute(
                    """
                    INSERT INTO project_images (project_id, file_id, file_unique_id, sort_order)
                    VALUES (?, ?, ?, ?)
                    """,
                    (project_id, img["file_id"], img.get("file_unique_id"), index),
                )
            await db.commit()
            return project_id

    async def get_project(self, project_id: int) -> dict[str, Any] | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT p.*,
                       COUNT(i.id) AS images_count
                FROM projects p
                LEFT JOIN project_images i ON i.project_id = p.id
                WHERE p.id = ?
                GROUP BY p.id
                """,
                (project_id,),
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def list_projects(
        self,
        *,
        page: int = 0,
        limit: int = 5,
        category: str | None = None,
        status: str | None = None,
        search: str | None = None,
        with_images: bool | None = None,
        with_video: bool | None = None,
        with_apk: bool | None = None,
    ) -> list[dict[str, Any]]:
        offset = max(page, 0) * limit
        where: list[str] = []
        params: list[Any] = []

        if category:
            where.append("p.category = ?")
            params.append(category)
        if status:
            where.append("p.status = ?")
            params.append(status)
        if search:
            where.append("(p.name LIKE ? OR p.description LIKE ? OR p.category LIKE ?)")
            needle = f"%{search}%"
            params.extend([needle, needle, needle])
        if with_video is True:
            where.append("p.video_file_id IS NOT NULL")
        if with_apk is True:
            where.append("p.apk_file_id IS NOT NULL")

        having = "HAVING images_count > 0" if with_images is True else ""
        where_sql = "WHERE " + " AND ".join(where) if where else ""

        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                f"""
                SELECT p.*,
                       COUNT(i.id) AS images_count
                FROM projects p
                LEFT JOIN project_images i ON i.project_id = p.id
                {where_sql}
                GROUP BY p.id
                {having}
                ORDER BY p.id DESC
                LIMIT ? OFFSET ?
                """,
                (*params, limit, offset),
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def count_projects(
        self,
        *,
        category: str | None = None,
        status: str | None = None,
        search: str | None = None,
        with_images: bool | None = None,
        with_video: bool | None = None,
        with_apk: bool | None = None,
    ) -> int:
        where: list[str] = []
        params: list[Any] = []

        if category:
            where.append("p.category = ?")
            params.append(category)
        if status:
            where.append("p.status = ?")
            params.append(status)
        if search:
            where.append("(p.name LIKE ? OR p.description LIKE ? OR p.category LIKE ?)")
            needle = f"%{search}%"
            params.extend([needle, needle, needle])
        if with_video is True:
            where.append("p.video_file_id IS NOT NULL")
        if with_apk is True:
            where.append("p.apk_file_id IS NOT NULL")

        having = "HAVING images_count > 0" if with_images is True else ""
        where_sql = "WHERE " + " AND ".join(where) if where else ""

        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                f"""
                SELECT COUNT(*) FROM (
                    SELECT p.id, COUNT(i.id) AS images_count
                    FROM projects p
                    LEFT JOIN project_images i ON i.project_id = p.id
                    {where_sql}
                    GROUP BY p.id
                    {having}
                )
                """,
                params,
            )
            row = await cursor.fetchone()
            return int(row[0]) if row else 0

    async def get_images(self, project_id: int) -> list[dict[str, Any]]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM project_images
                WHERE project_id = ?
                ORDER BY sort_order ASC, id ASC
                """,
                (project_id,),
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def delete_project(self, project_id: int) -> bool:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            cursor = await db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            await db.commit()
            return cursor.rowcount > 0

    async def update_project(self, project_id: int, **fields: Any) -> bool:
        allowed = {
            "name",
            "category",
            "description",
            "apk_file_id",
            "apk_file_name",
            "video_file_id",
            "github_url",
            "demo_url",
            "version",
            "status",
            "note",
        }
        clean = {key: value for key, value in fields.items() if key in allowed}
        if not clean:
            return False

        clean["updated_at"] = None
        assignments = []
        params = []
        for key, value in clean.items():
            if key == "updated_at":
                assignments.append("updated_at = datetime('now', 'localtime')")
            else:
                assignments.append(f"{key} = ?")
                params.append(value)
        params.append(project_id)

        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                f"UPDATE projects SET {', '.join(assignments)} WHERE id = ?",
                params,
            )
            await db.commit()
            return cursor.rowcount > 0

    async def clear_images(self, project_id: int) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("DELETE FROM project_images WHERE project_id = ?", (project_id,))
            await db.commit()

    async def add_image(self, project_id: int, file_id: str, file_unique_id: str | None = None) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute("PRAGMA foreign_keys = ON")
            cursor = await db.execute(
                "SELECT COALESCE(MAX(sort_order), 0) + 1 FROM project_images WHERE project_id = ?",
                (project_id,),
            )
            sort_order = (await cursor.fetchone())[0]
            await db.execute(
                """
                INSERT INTO project_images (project_id, file_id, file_unique_id, sort_order)
                VALUES (?, ?, ?, ?)
                """,
                (project_id, file_id, file_unique_id, sort_order),
            )
            await db.commit()

    async def stats(self) -> dict[str, int]:
        async with aiosqlite.connect(self.path) as db:
            total = (await (await db.execute("SELECT COUNT(*) FROM projects")).fetchone())[0]
            apks = (await (await db.execute("SELECT COUNT(*) FROM projects WHERE apk_file_id IS NOT NULL")).fetchone())[0]
            videos = (await (await db.execute("SELECT COUNT(*) FROM projects WHERE video_file_id IS NOT NULL")).fetchone())[0]
            images = (await (await db.execute("SELECT COUNT(*) FROM project_images")).fetchone())[0]
            return {
                "projects": int(total),
                "apks": int(apks),
                "videos": int(videos),
                "images": int(images),
            }
