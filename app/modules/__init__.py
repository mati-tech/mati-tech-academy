"""Feature modules. Each exposes a Router named `r`; main.py mounts them all.

To add a feature: create a module with `r = Router()`, write handlers, and add it here.
"""
from . import assessments, auth, courses, files, lessons, progress

ALL = [auth, courses, lessons, assessments, progress, files]
