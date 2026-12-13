from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.normalization.url import normalize_url, InvalidURLError
from app.sites.models import User, Site, UserSite


def add_site(db: Session, user_id: UUID, url: str) -> Site:
    normalized = normalize_url(url)

    if len(normalized.encode("utf-8")) > 2048:
        raise InvalidURLError("Слишком длинный адрес")

    db.execute(
        insert(User)
        .values(id=user_id)
        .on_conflict_do_nothing(index_elements=[User.id])
    )

    db.execute(
        insert(Site)
        .values(url=normalized)
        .on_conflict_do_nothing(index_elements=[Site.url])
    )

    site = db.execute(
        select(Site).where(Site.url == normalized)
    ).scalar_one()

    db.execute(
        insert(UserSite)
        .values(user_id=user_id, site_id=site.id)
        .on_conflict_do_nothing(
            index_elements=[UserSite.user_id, UserSite.site_id]
        )
    )

    db.commit()

    return site


def get_sites(db: Session, user_id: UUID) -> list[Site]:
    statement = (
        select(Site)
        .join(UserSite, UserSite.site_id == Site.id)
        .where(UserSite.user_id == user_id)
        .order_by(Site.id)
    )

    return list(db.scalars(statement).all())
