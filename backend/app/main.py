from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from .db import Base, engine
from .api.graphql import get_context, schema

app = FastAPI(title="HotelBooking API")

graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_app, prefix="/graphql")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
