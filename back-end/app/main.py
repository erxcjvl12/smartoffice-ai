"""
SmartOffice AI 鍚庣鍏ュ彛
- FastAPI 0.115+ 寮傛鏈嶅姟
- 缁熶竴寮傚父澶勭悊
- CORS / 闄愭祦 / Swagger
"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# 閬垮厤鏈娇鐢ㄨ鍛婏紙淇濈暀 slowapi 榛樿 handler 渚涘弬鑰冿級
_ = _rate_limit_exceeded_handler

from app.api.v1 import api_router
from app.core.config import settings
from app.core.exceptions import BizException
from app.schemas.common import APIResponse, ErrorPayload
from app.utils.rate_limit import limiter


# ===================== 鏃ュ織 =====================
Path("logs").mkdir(exist_ok=True)
logger.remove()
logger.add(
    sys.stdout,
    level=settings.LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - "
    "<level>{message}</level>",
)
logger.add(
    settings.LOG_FILE,
    level=settings.LOG_LEVEL,
    rotation="100 MB",
    retention="30 days",
    encoding="utf-8",
)


# ===================== 鐢熷懡鍛ㄦ湡 =====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """搴旂敤鍚姩/鍏抽棴閽╁瓙"""
    logger.info(f"{settings.APP_NAME} starting... ENV={settings.APP_ENV}")
    logger.info(f"Database: {settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DATABASE}")
    yield
    logger.info("Application shutdown")


# ===================== FastAPI 搴旂敤 =====================
app = FastAPI(
    title=f"{settings.APP_NAME} API",
    description="""
# SmartOffice AI 鍚庣 API 鏂囨。

## 鏍稿績妯″潡
- **璁よ瘉妯″潡**锛歚/api/v1/auth` 鈥?娉ㄥ唽銆佺櫥褰曘€佸埛鏂?
- **鐢ㄦ埛妯″潡**锛歚/api/v1/users` 鈥?璧勬枡銆佷慨鏀?

## 閫氱敤绾﹀畾
- 鍩虹璺緞锛歚/api/v1`
- 璁よ瘉鏂瑰紡锛歚Authorization: Bearer <access_token>`
- 鍝嶅簲鏍煎紡锛歚{code, message, data, timestamp}`
""",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ===================== 涓棿浠?=====================
# 娉ㄦ剰锛歋tarlette 涓棿浠舵寜"鍚庤繘鍏堝嚭"椤哄簭鎵ц锛堝嵆鏈€鍚?add 鐨勬渶澶栧眰锛?
# 蹇呴』璁?CORS 鍦ㄦ渶澶栧眰锛屽惁鍒欓妫€ OPTIONS 浼氳闄愭祦涓棿浠舵嫤鎴繑鍥?400锛?
# 娴忚鍣?CORS 妫€鏌ュけ璐?鈫?涓嶄細鍙戠湡瀹炶姹?鈫?axios 鎶?"Network Error"

# 1) 闄愭祦锛堝厛娣诲姞 鈫?鍦?CORS 鍐呴儴锛?
async def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """闄愭祦寮傚父 鈫?缁熶竴 JSON 鍝嶅簲锛堜笌涓氬姟寮傚父淇濇寔涓€鑷达級"""
    logger.warning(f"[{request.url.path}] 瑙﹀彂闄愭祦: {exc.detail}")
    return JSONResponse(
        status_code=429,
        content=APIResponse[None](
            code=429,
            message=f"Too many requests ({exc.detail})",
            data=None,
        ).model_dump(),
    )


app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
app.add_middleware(SlowAPIMiddleware)

# 2) CORS锛堟渶鍚庢坊鍔?鈫?鍦ㄦ渶澶栧眰锛屽厛浜庢墍鏈変腑闂翠欢澶勭悊 OPTIONS 棰勬锛?
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)


# ===================== 寮傚父澶勭悊 =====================

@app.exception_handler(BizException)
async def biz_exception_handler(request: Request, exc: BizException):
    """涓氬姟寮傚父 鈫?缁熶竴 JSON 鍝嶅簲"""
    logger.warning(f"[{request.url.path}] {exc.error_code}: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content=APIResponse[None](
            code=exc.code,
            message=exc.message,
            data=None,
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Pydantic 鍙傛暟鏍￠獙澶辫触 鈫?422"""
    errors = [
        ErrorPayload(
            field=".".join(str(x) for x in e["loc"][1:]) if len(e["loc"]) > 1 else str(e["loc"][0]),
            reason=e["msg"],
        ).model_dump()
        for e in exc.errors()
    ]
    logger.warning(f"[{request.url.path}] validation error: {errors}")
    return JSONResponse(
        status_code=422,
        content=APIResponse[None](
            code=422,
            message="璇锋眰鍙傛暟鏍￠獙澶辫触",
            data=None,
        ).model_dump() | {"errors": errors},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """鏈崟鑾峰紓甯?鈫?500"""
    logger.exception(f"[{request.url.path}] 鏈鐞嗗紓甯革細{exc}")
    return JSONResponse(
        status_code=500,
        content=APIResponse[None](
            code=500,
            message="Internal server error",
            data=None,
        ).model_dump(),
    )


# ===================== 璺敱 =====================
app.include_router(api_router)
# ===== DeepSeek AI Chat =====
from app.api.v1.chat import router as chat_router
app.include_router(chat_router, prefix="/api/v1")


# ===================== 鍋ュ悍妫€鏌?=====================
@app.get("/", tags=["root"])
async def root() -> APIResponse[dict]:
    return APIResponse(
        message=f"Welcome to {settings.APP_NAME} API",
        data={
            "name": settings.APP_NAME,
            "version": "1.0.0",
            "env": settings.APP_ENV,
            "docs": "/docs",
        },
    )


@app.get("/health", tags=["health"])
async def health() -> APIResponse[dict]:
    """鍋ュ悍妫€鏌ワ細鍙厤鍚?K8s livenessProbe"""
    return APIResponse(message="ok", data={"status": "healthy"})


# ===================== 鍚姩 =====================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
