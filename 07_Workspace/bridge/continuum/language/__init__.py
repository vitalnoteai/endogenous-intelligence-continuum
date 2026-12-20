"""Discover reusable operations over measurement histories."""
from . import application, experiment

SKILLS = [*experiment.SKILLS, *application.SKILLS]
