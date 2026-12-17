import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from .roster import (
    Crew,
    CrewDraft,
    CrewNotFound,
    CrewType,
    Employee,
    EmployeeDraft,
    EmployeeNotFound,
)
from .roster_store import CrewStore, EmployeeStore
from .employee_foundation import employee_number, foundation_status, prepare_skills
from .storage import connect

RosterId = Annotated[int, Field(ge=1, le=9_007_199_254_740_991)]


class CrewInput(BaseModel):
    name: str
    type: CrewType
    active: StrictBool = True


def crew_router(database_path: Path) -> APIRouter:
    router = APIRouter(prefix="/crews")
    store = CrewStore(database_path)

    @router.get("")
    def search(term: str = "") -> list[Crew]:
        try:
            return store.search(term)
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Could not load crews. Try Search again."
            ) from error

    def save(request: CrewInput, crew_id: int | None = None) -> Crew:
        try:
            return store.save(CrewDraft(**request.model_dump()), crew_id)
        except CrewNotFound as error:
            raise HTTPException(404, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Could not save the crew. Check disk access, then try again."
            ) from error

    @router.post("", status_code=201)
    def create(request: CrewInput) -> Crew:
        return save(request)

    @router.put("/{crew_id}")
    def update(crew_id: RosterId, request: CrewInput) -> Crew:
        return save(request, crew_id)

    return router


class EmployeeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    home_crew_id: (
        Annotated[int, Field(strict=True, ge=1, le=9_007_199_254_740_991)] | None
    )
    skill_level: Annotated[int, Field(strict=True)]
    foreman_eligible: StrictBool = False
    active: StrictBool = True


class EmployeePreviewInput(EmployeeInput):
    name: Annotated[str, Field(max_length=100)]
    employee_id: (
        Annotated[int, Field(strict=True, ge=1, le=9_007_199_254_740_991)] | None
    ) = None
    employee_number: Annotated[str, Field(max_length=128)] | None = None
    tag_ids: list[Annotated[int, Field(strict=True, ge=1)]] = Field(
        default_factory=list, max_length=50
    )
    new_tag_names: list[Annotated[str, Field(max_length=128)]] = Field(
        default_factory=list, max_length=50
    )


class EmployeeValidationRoute(APIRoute):
    def get_route_handler(self):
        original = super().get_route_handler()

        async def handle(request):
            try:
                return await original(request)
            except RequestValidationError as error:
                try:
                    return JSONResponse(
                        status_code=422,
                        content={"detail": jsonable_encoder(error.errors())},
                    )
                except UnicodeEncodeError:
                    return JSONResponse(
                        status_code=422,
                        content={
                            "detail": "Employee input must contain valid Unicode."
                        },
                    )

        return handle


def employee_router(database_path: Path) -> APIRouter:
    router = APIRouter(prefix="/employees", route_class=EmployeeValidationRoute)
    store = EmployeeStore(database_path)

    @router.get("/foundation")
    def foundation() -> dict:
        try:
            with closing(connect(database_path, read_only=True)) as connection:
                connection.execute("SELECT Id FROM Employees LIMIT 1").fetchone()
            return foundation_status()
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Employee storage could not be read. Reload before saving."
            ) from error

    @router.post("/foundation/preview")
    def preview(request: EmployeePreviewInput) -> dict:
        try:
            # Business validation only; no receipt or persistence is claimed.
            draft = EmployeeDraft(
                **request.model_dump(include=set(EmployeeInput.model_fields))
            )
            number, number_key = employee_number(request.employee_number)
            skills = prepare_skills(
                tuple(request.tag_ids), tuple(request.new_tag_names), ()
            )
            with closing(connect(database_path, read_only=True)) as connection:
                connection.execute("BEGIN")
                if (
                    draft.home_crew_id is not None
                    and connection.execute(
                        "SELECT Id FROM Crews WHERE Id = ?", (draft.home_crew_id,)
                    ).fetchone()
                    is None
                ):
                    raise ValueError("Select an existing home crew or Unassigned.")
                names = connection.execute(
                    "SELECT Id, Name FROM Employees LIMIT 10001"
                ).fetchall()
                if len(names) > 10000:
                    raise ValueError(
                        "Employee preview exceeds its review budget. No data was saved."
                    )
            extended = number is not None or bool(
                skills["tag_ids"] or skills["new_tags"]
            )
            return {
                **foundation_status(),
                "readonly": True,
                "saved": False,
                "legacy_save_allowed": draft.home_crew_id is not None and not extended,
                "employee_number": number,
                "employee_number_key": number_key,
                "skills": skills,
                "possible_duplicates": [
                    {"id": i, "name": name}
                    for i, name in names
                    if i != request.employee_id
                    and name.strip().casefold() == draft.name.casefold()
                ][:20],
            }
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Employee preview could not be read. Nothing was saved."
            ) from error

    @router.get("")
    def search(term: str = "") -> list[Employee]:
        try:
            return store.search(term)
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Could not load employees. Try Search again."
            ) from error

    def save(request: EmployeeInput, employee_id: int | None = None) -> Employee:
        try:
            return store.save(EmployeeDraft(**request.model_dump()), employee_id)
        except EmployeeNotFound as error:
            raise HTTPException(404, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        except sqlite3.Error as error:
            raise HTTPException(
                503, "Could not save the employee. Check disk access, then try again."
            ) from error

    @router.post("", status_code=201)
    def create(request: EmployeeInput) -> Employee:
        return save(request)

    @router.put("/{employee_id}")
    def update(employee_id: RosterId, request: EmployeeInput) -> Employee:
        return save(request, employee_id)

    return router
