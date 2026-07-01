from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    """Verifica que la API está operativa."""
    return {"status": "ok"}
