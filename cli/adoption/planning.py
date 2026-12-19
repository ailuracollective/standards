"""Turn the manifest into the file copies an adoption performs."""

import fnmatch
from pathlib import Path

from pydantic import BaseModel

from .manifest import Artifact, ManifestError


class FileCopy(BaseModel):
    artifact: Artifact
    source: Path
    destination: Path


def plan(artifacts: list[Artifact], source: Path) -> list[FileCopy]:
    copies = []
    destinations = {}
    for artifact in artifacts:
        root = source / artifact.path
        if not root.exists():
            raise ManifestError(f"{artifact.name}: {artifact.path} does not exist in {source}")
        if root.is_dir():
            # Exclusions match paths relative to the artifact root, so a pattern
            # works the same wherever the artifact is copied.
            files = [
                path
                for path in sorted(root.rglob("*"))
                if path.is_file()
                and not any(fnmatch.fnmatch(path.relative_to(root).as_posix(), pattern) for pattern in artifact.exclude)
            ]
            if not files:
                raise ManifestError(f"{artifact.name}: {artifact.path} has no files after exclusions")
            sources = [(path, artifact.destination / path.relative_to(root)) for path in files]
        else:
            sources = [(root, artifact.destination)]

        for source_file, destination in sources:
            key = destination.as_posix()
            # Two artifacts writing the same file would make the last copy win
            # silently.
            if key in destinations:
                raise ManifestError(f"{artifact.name}: destination {key} is also written by {destinations[key]}")
            destinations[key] = artifact.name
            copies.append(FileCopy(artifact=artifact, source=source_file, destination=destination))
    return copies


# An opt-in artifact that cannot work alone pulls its companion in.
REQUIRES = {
    "ci-workflow": "prepare-workflow",
}


def select_artifacts(artifacts: list[Artifact], requested: list[str]) -> list[Artifact]:
    opt_in_names = {artifact.name for artifact in artifacts if artifact.opt_in}
    if not requested:
        return [artifact for artifact in artifacts if not artifact.opt_in]

    selected = set()
    for value in requested:
        for name in value.split(","):
            name = name.strip()
            if not name:
                continue
            if name == "all":
                selected.update(opt_in_names)
            elif name not in opt_in_names:
                raise ManifestError(f"unknown opt-in artifact {name!r}; choose from {sorted(opt_in_names)} or 'all'")
            else:
                selected.add(name)

    pending = list(selected)
    while pending:
        name = pending.pop()
        required = REQUIRES.get(name)
        # An older source may not carry the companion: it does not require it.
        if required and required not in selected and required in opt_in_names:
            selected.add(required)
            pending.append(required)

    return [artifact for artifact in artifacts if not artifact.opt_in or artifact.name in selected]
