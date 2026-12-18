"""Database seeds package."""
from database.seeds.roles import seed_roles


async def seed_all(db) -> None:
    """Run all seed functions."""
    await seed_roles(db)