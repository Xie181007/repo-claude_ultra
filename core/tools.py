"""Small, bounded desktop workspace tools for the first execution milestone."""

from __future__ import annotations

import os
import stat
from pathlib import Path


class ToolError(Exception):
    """A safe tool error that can be returned to the local user."""


class WorkspaceTools:
    MAX_READ_BYTES = 1_000_000
    MAX_CREATE_BYTES = 1_000_000
    MAX_LIST_ITEMS = 500

    def __init__(self, root: Path):
        try:
            self.root = root.resolve(strict=True)
        except OSError as exc:
            raise ToolError("Configured workspace does not exist") from exc
        if not self.root.is_dir():
            raise ToolError("Configured workspace must be a directory")

    @classmethod
    def from_environment(cls) -> "WorkspaceTools":
        configured_root = os.environ.get("AGENT_CORE_WORKSPACE", "").strip()
        if not configured_root:
            raise ToolError("Set AGENT_CORE_WORKSPACE to enable workspace tools")
        return cls(Path(configured_root).expanduser())

    @staticmethod
    def _filename(value: str) -> str:
        if (
            not value
            or len(value) > 120
            or value.startswith(".")
            or value in {".", ".."}
            or "/" in value
            or "\\" in value
            or ".." in value
            or any(ord(char) < 32 or ord(char) == 127 for char in value)
        ):
            raise ToolError("Use a simple, non-hidden filename without path components")
        return value

    def _root_fd(self) -> int:
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
        try:
            descriptor = os.open(self.root, flags)
        except OSError as exc:
            raise ToolError("Could not safely open the configured workspace") from exc
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            raise ToolError("Configured workspace is not a directory")
        return descriptor

    def list_files(self) -> list[dict[str, int | str]]:
        root_fd = self._root_fd()
        try:
            entries: list[dict[str, int | str]] = []
            with os.scandir(root_fd) as iterator:
                for entry in iterator:
                    if entry.name.startswith(".") or entry.is_symlink():
                        continue
                    try:
                        if entry.is_file(follow_symlinks=False):
                            entries.append({"filename": entry.name, "size_bytes": entry.stat(follow_symlinks=False).st_size})
                    except OSError:
                        continue
                    if len(entries) >= self.MAX_LIST_ITEMS:
                        break
            return sorted(entries, key=lambda item: str(item["filename"]).casefold())
        finally:
            os.close(root_fd)

    def read_file(self, filename: str) -> dict[str, str | int]:
        safe_name = self._filename(filename)
        root_fd = self._root_fd()
        file_fd = -1
        try:
            flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
            file_fd = os.open(safe_name, flags, dir_fd=root_fd)
            metadata = os.fstat(file_fd)
            if not stat.S_ISREG(metadata.st_mode):
                raise ToolError("Only regular files can be read")
            if metadata.st_size > self.MAX_READ_BYTES:
                raise ToolError("File exceeds the 1 MB read limit")
            with os.fdopen(file_fd, "rb", closefd=True) as stream:
                file_fd = -1
                raw = stream.read(self.MAX_READ_BYTES + 1)
            if len(raw) > self.MAX_READ_BYTES:
                raise ToolError("File exceeds the 1 MB read limit")
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ToolError("Only UTF-8 text files can be read") from exc
            return {"filename": safe_name, "size_bytes": len(raw), "content": content}
        except FileNotFoundError as exc:
            raise ToolError("File not found in the configured workspace") from exc
        except OSError as exc:
            raise ToolError("Could not safely read this workspace file") from exc
        finally:
            if file_fd >= 0:
                os.close(file_fd)
            os.close(root_fd)

    def create_file(self, filename: str, content: str) -> dict[str, str | int]:
        safe_name = self._filename(filename)
        encoded = content.encode("utf-8")
        if len(encoded) > self.MAX_CREATE_BYTES:
            raise ToolError("File content exceeds the 1 MB create limit")
        root_fd = self._root_fd()
        file_fd = -1
        created = False
        try:
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            file_fd = os.open(safe_name, flags, 0o600, dir_fd=root_fd)
            created = True
            with os.fdopen(file_fd, "wb", closefd=True) as stream:
                file_fd = -1
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.fsync(root_fd)
            return {"filename": safe_name, "size_bytes": len(encoded)}
        except FileExistsError as exc:
            raise ToolError("File already exists; overwrite is not supported") from exc
        except OSError as exc:
            if created:
                try:
                    os.unlink(safe_name, dir_fd=root_fd)
                except OSError:
                    pass
            raise ToolError("Could not safely create this workspace file") from exc
        finally:
            if file_fd >= 0:
                os.close(file_fd)
            os.close(root_fd)
