from fastapi import APIRouter

from app.api.v1.endpoints import admin, analysis, auth, billing, chat, datasets, exports

api_router = APIRouter()


@api_router.get("/")
def api_index() -> dict[str, str]:
	return {
		"message": "DataSense API v1",
		"docs": "/docs",
	}


api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(datasets.router, prefix="/datasets", tags=["datasets"])
api_router.include_router(analysis.router, prefix="/datasets", tags=["analysis"])
api_router.include_router(chat.router, prefix="/datasets", tags=["chat"])
api_router.include_router(exports.router, prefix="/datasets", tags=["exports"])
api_router.include_router(billing.router, prefix="/billing", tags=["billing"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
