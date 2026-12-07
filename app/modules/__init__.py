"""Feature modules. Each exposes a Router named `r`; main.py mounts them all.

To add a feature: create a module with `r = Router()`, write handlers, and add it here.
"""
from . import assessments, auth, catalog, courses, files, lessons, paths, progress

ALL = [auth, catalog, courses, lessons, assessments, progress, files, paths]
