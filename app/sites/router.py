from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi import Request, Response
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis import get_redis
from app.normalization.url import InvalidURLError
from app.monitoring.statuses import read_status
from app.sites.schemas import SiteCreate, SiteCreated, SiteResponse
from app.sites.service import add_site, get_sites


router = APIRouter(
    prefix="/api/sites",
    tags=["Sites"],
)


def get_user_id(request: Request, response: Response) -> UUID:
    cookie = request.cookies.get("user_id")

    if cookie:
        try:
            return UUID(cookie)
        except ValueError:
            pass

    user_id = uuid4()

    response.set_cookie(
        key="user_id",
        value=str(user_id),
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30,
    )

    return user_id


@router.post("", response_model=SiteCreated)
def create_site(
    data: SiteCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    response.headers["Cache-Control"] = "no-store"
    user_id = get_user_id(request, response)

    try:
        site = add_site(db, user_id, data.url)
    except InvalidURLError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    return SiteCreated(
        id=site.id,
        url=site.url,
    )


@router.get("", response_model=list[SiteResponse])
def list_sites(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    response.headers["Cache-Control"] = "no-store"
    user_id = get_user_id(request, response)
    sites = get_sites(db, user_id)

    result = []

    for site in sites:
        try:
            status, checked_at = read_status(redis, site.id)
        except RedisError as error:
            raise HTTPException(
                status_code=503,
                detail="Хранилище статусов недоступно",
            ) from error

        result.append(
            SiteResponse(
                id=site.id,
                url=site.url,
                status=status,
                checked_at=checked_at,
            )
        )

    return result
