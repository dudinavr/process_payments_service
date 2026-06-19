from fastapi import FastAPI

from app.api.payments.router import payment_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Payments Service",
        version="1.0.0",
    )

    app.include_router(payment_router)

    return app


app = create_app()
