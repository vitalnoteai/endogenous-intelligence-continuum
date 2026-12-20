"""Discover reusable operations over measurement histories."""
from . import application, challenge, experiment

SKILLS = [*experiment.SKILLS, *application.SKILLS, *challenge.SKILLS]
