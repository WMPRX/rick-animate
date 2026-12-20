"""Use EGL on Linux workers and the native backend on desktop machines."""
import os
import sys
import moderngl


def create_context():
    backend = os.getenv("ANIMATION_GL_BACKEND")
    if backend:
        return moderngl.create_standalone_context(require=330, backend=backend)
    if sys.platform.startswith("linux"):
        try:
            return moderngl.create_standalone_context(require=330, backend="egl")
        except Exception:
            if not os.getenv("DISPLAY"):
                raise
    return moderngl.create_standalone_context(require=330)
