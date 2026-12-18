"""The adoption manifest schema and loader."""

import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

MANIFEST_RELATIVE_PATH = Path(".ailura") / "standards" / "adoption.toml"


class Artifact(BaseModel):
    name: str = Field(min_length=1)
    path: Path
    destination: Path
    mode: Literal["managed", "reconciled"]
    opt_in: bool = False
    exclude: tuple[str, ...] = ()

    @model_validator(mode="before")
    @classmethod
    def default_destination(cls, data):
        # `destination` defaults to `path`; fill it before validation so both
        # go through the same relative-path check.
        if isinstance(data, dict) and not data.get("destination"):
            return {**data, "destination": data.get("path")}
        return data

    @field_validator("path", "destination")
    @classmethod
    def relative_path(cls, value: Path) -> Path:
        if value == Path(".") or value.is_absolute() or ".." in value.parts:
            raise ValueError(f"must be relative and stay inside the repository, got {value!r}")
        return value

    @field_validator("exclude")
    @classmethod
    def non_empty_patterns(cls, patterns: tuple[str, ...]) -> tuple[str, ...]:
        if not all(patterns):
            raise ValueError("exclude must be a list of non-empty strings")
        return patterns


class Manifest(BaseModel):
    artifact: list[Artifact] = Field(min_length=1)


class ManifestError(Exception):
    pass


def load_manifest(source: Path) -> list[Artifact]:
    manifest_path = source / MANIFEST_RELATIVE_PATH
    try:
        with open(manifest_path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError as error:
        raise ManifestError(f"manifest not found: {manifest_path}") from error
    except tomllib.TOMLDecodeError as error:
        raise ManifestError(f"{manifest_path}: {error}") from error

    try:
        artifacts = Manifest.model_validate(data).artifact
    except ValidationError as error:
        raise ManifestError(f"{manifest_path}: {error}") from error

    # Names are how `--opt-in` selects an artifact, so a duplicate is ambiguous.
    names = [artifact.name for artifact in artifacts]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ManifestError(f"{manifest_path}: duplicate artifact names: {duplicates}")
    return artifacts
