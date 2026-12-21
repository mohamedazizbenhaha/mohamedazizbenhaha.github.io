"""Shared by the programme scripts: paths, programme file discovery, the course table, and the shape of
programmes/<slug>.json (see programmes/_example.json)."""
import re
from pathlib import Path
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / 'programmes', ROOT / 'res' / 'programmes'
# course numbers, titles and slugs: the title table of the catalogue handoff (outside this repo)
HANDOFF = Path('W:/trainings-catalog/HANDOFF.md')


class Fact(TypedDict):
    label: str
    value: str


class Chapter(TypedDict):
    id: str
    title: str
    content: str  # a leading "MATH:" becomes the Maths label
    format: str
    hours: float


class Lab(TypedDict, total=False):
    id: str
    type: str
    title: str
    goal: str
    material: str
    steps: str
    result: str


class Labs(TypedDict, total=False):
    goal: str
    items: list[Lab]
    validation: str


class Project(TypedDict, total=False):
    title: str
    brief: str
    stack: str
    deliverable: str


class Phase(TypedDict, total=False):
    name: str
    hours: float
    focus: str
    intro: str
    note: str
    chapters: list[Chapter]
    labs: Labs | None
    math: str | None
    project: Project | None
    optional: bool


class PortfolioRow(TypedDict):
    name: str
    shows: str
    phase: str
    build: str


class Portfolio(TypedDict):
    intro: str
    rows: list[PortfolioRow]


class Programme(TypedDict, total=False):
    slug: str
    file: str  # .docx name in res/programmes/
    lang: str  # "fr" selects the French wording and decimal comma
    title: str
    subtitle: str
    audience_line: str
    certifications: list[str]
    overview: str
    buffer: float
    buffer_fixed: bool
    hours: float
    facts: list[Fact]
    facts_new_page: bool
    phases: list[Phase]
    portfolio: Portfolio | None
    notes: list[str]
    labels: dict  # overrides of LABELS in build_programmes.py


def programme_files(names=()) -> list[Path]:
    """programmes/<name>.json for each name; without names, every programme (files starting with _ or . are not)."""
    if names:
        return [SRC / f'{n}.json' for n in names]
    return sorted(f for f in SRC.glob('*.json') if not f.name.startswith(('.', '_')))


def course_table() -> list[tuple[str, str, str, str]]:
    """(number, English title, French title, slug) per catalogue course, in course order."""
    return re.findall(r'^\| (\d+) \| (.+?) \| (.+?) \| `(.+?)` \|$', HANDOFF.read_text(encoding='utf-8'), re.M)
