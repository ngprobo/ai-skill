from __future__ import annotations

PIDKG_ROOT = None  # set by caller: path to skill dir

# ===== __init__.py =====
"""pidkg: build process knowledge graphs from P&ID extractions."""
__version__ = '0.1.0'
EXTRACTION_SCHEMA_VERSION = '1.0'
GRAPH_SCHEMA_VERSION = '1.0'

# ===== ontology.py =====
"""Controlled vocabularies for the P&ID knowledge graph.

Vocabularies are deliberately permissive: an unknown ``kind`` is accepted and
reported by QA rather than rejected, because real drawings always contain
something the vocabulary did not anticipate.

``EQUIPMENT_DEXPI`` and ``COMPONENT_DEXPI`` map each kind to the closest
concrete DEXPI 2.0.1 class. The DEXPI exporter uses these tables, and a test
checks every name against the vendored DEXPI model. Kinds with no fitting
class use the extension classes below, which the export declares in its own
file. This is not a certified DEXPI export.

The ``dexpi_class`` stored on graph nodes comes from ``GRAPH_EQUIPMENT_CLASS``
and ``GRAPH_COMPONENT_CLASS`` instead. Those keep the informative values the
graph has always had, so existing graph consumers see no change.
"""
UNCLASSIFIED_EQUIPMENT = 'UnclassifiedEquipment'
UNCLASSIFIED_COMPONENT = 'UnclassifiedPipingComponent'
NODE_TYPES = ('Plant', 'Sheet', 'Equipment', 'PipeSegment', 'Component', 'Instrument', 'ControlLoop', 'OffPageConnector', 'Boundary')
EDGE_TYPES = ('FLOWS_TO', 'FEEDS', 'MEASURES', 'SIGNAL_TO', 'ACTUATES', 'MEMBER_OF', 'CASCADES_TO', 'TRIPS', 'PART_OF')
FLOW_EDGE_TYPES = ('FLOWS_TO',)
EQUIPMENT_DEXPI = {'tank': 'Tank', 'vessel': 'Vessel', 'pressure_vessel': 'PressureVessel', 'pump': 'Pump', 'centrifugal_pump': 'CentrifugalPump', 'positive_displacement_pump': 'ReciprocatingPump', 'metering_pump': 'ReciprocatingPump', 'slurry_pump': 'CentrifugalPump', 'sump_pump': 'CentrifugalPump', 'compressor': 'Compressor', 'blower': 'Blower', 'fan': 'Fan', 'heat_exchanger': 'HeatExchanger', 'cooler': 'HeatExchanger', 'heater': 'HeatExchanger', 'boiler': 'Boiler', 'furnace': 'Furnace', 'column': 'ProcessColumn', 'reactor': 'Vessel', 'agitated_tank': 'Tank', 'agitator': 'Agitator', 'mixer': 'Mixer', 'static_mixer': 'StaticMixer', 'filter': 'Filter', 'filter_press': 'Filter', 'membrane_filter': 'Filter', 'strainer_unit': 'Filter', 'screen': 'Sieve', 'cyclone': 'MechanicalSeparator', 'hydrocyclone': 'MechanicalSeparator', 'separator': 'Separator', 'clarifier': 'Separator', 'thickener': 'Separator', 'flotation_cell': 'Separator', 'centrifuge': 'Centrifuge', 'dryer': 'Dryer', 'mill': 'Mill', 'crusher': 'Crusher', 'conveyor': 'Conveyor', 'feeder': 'Feeder', 'hopper': 'Silo', 'bin': 'Silo', 'silo': 'Silo', 'sump': 'Tank', 'pond': 'Tank', 'box': 'Tank', 'electrowinning_cell': 'Vessel', 'kiln': 'Furnace', 'scrubber': 'ScrubbingSeparator', 'ion_exchange': 'ProcessColumn', 'uv_unit': UNCLASSIFIED_EQUIPMENT, 'sampler': UNCLASSIFIED_EQUIPMENT, 'package_unit': UNCLASSIFIED_EQUIPMENT, 'motor': 'Motor', 'other': UNCLASSIFIED_EQUIPMENT}
EQUIPMENT_KINDS = tuple(EQUIPMENT_DEXPI)
COMPONENT_DEXPI = {'manual_valve': 'OperatedValve', 'gate_valve': 'GateValve', 'globe_valve': 'GlobeValve', 'ball_valve': 'BallValve', 'butterfly_valve': 'ButterflyValve', 'plug_valve': 'PlugValve', 'knife_gate_valve': 'GateValve', 'diaphragm_valve': 'OperatedValve', 'pinch_valve': 'OperatedValve', 'needle_valve': 'NeedleValve', 'three_way_valve': 'OperatedValve', 'check_valve': 'CheckValve', 'backflow_preventer': 'CheckValve', 'control_valve': 'OperatedValve', 'on_off_valve': 'OperatedValve', 'solenoid_valve': 'OperatedValve', 'motor_operated_valve': 'OperatedValve', 'pressure_regulator': 'OperatedValve', 'relief_valve': 'SafetyValveOrFitting', 'rupture_disc': 'RuptureDisc', 'vacuum_breaker': 'SafetyValveOrFitting', 'strainer': 'Strainer', 'filter': UNCLASSIFIED_COMPONENT, 'reducer': 'PipeReducer', 'blind': 'BlindFlange', 'spectacle_blind': 'LineBlind', 'flexible_hose': 'Hose', 'expansion_joint': 'Compensator', 'sight_glass': 'SightGlass', 'steam_trap': 'SteamTrap', 'flame_arrestor': 'FlameArrestor', 'sample_point': UNCLASSIFIED_COMPONENT, 'drain': UNCLASSIFIED_COMPONENT, 'vent': UNCLASSIFIED_COMPONENT, 'quick_connect': UNCLASSIFIED_COMPONENT, 'tee': 'PipeTee', 'other': UNCLASSIFIED_COMPONENT}
COMPONENT_KINDS = tuple(COMPONENT_DEXPI)
GRAPH_EQUIPMENT_FALLBACK = 'Equipment'
GRAPH_COMPONENT_FALLBACK = 'PipingComponent'
GRAPH_PIPE_SEGMENT_CLASS = 'PipingNetworkSegment'
GRAPH_EQUIPMENT_CLASS = {**EQUIPMENT_DEXPI, 'column': 'Column', 'cyclone': 'CycloneSeparator', 'hydrocyclone': 'CycloneSeparator', 'scrubber': 'Column', 'ion_exchange': 'Column', 'uv_unit': GRAPH_EQUIPMENT_FALLBACK, 'sampler': GRAPH_EQUIPMENT_FALLBACK, 'package_unit': GRAPH_EQUIPMENT_FALLBACK, 'motor': 'ElectricMotor', 'other': GRAPH_EQUIPMENT_FALLBACK}
GRAPH_COMPONENT_CLASS = {**COMPONENT_DEXPI, 'diaphragm_valve': 'DiaphragmValve', 'filter': 'Filter', 'blind': 'Blind', 'spectacle_blind': 'SpectacleBlind', 'sample_point': GRAPH_COMPONENT_FALLBACK, 'drain': GRAPH_COMPONENT_FALLBACK, 'vent': GRAPH_COMPONENT_FALLBACK, 'quick_connect': GRAPH_COMPONENT_FALLBACK, 'other': GRAPH_COMPONENT_FALLBACK}
ACTUATED_COMPONENT_KINDS = {'control_valve', 'on_off_valve', 'solenoid_valve', 'motor_operated_valve', 'three_way_valve'}
INSTRUMENT_LOCATIONS = ('field', 'local_panel', 'main_panel', 'behind_panel', 'dcs', 'plc', 'scada', 'sis', 'computer', 'unknown')
SIGNAL_TYPES = ('electrical', 'pneumatic', 'software', 'hydraulic', 'capillary', 'wireless', 'mechanical', 'unknown')
STATUSES = ('new', 'existing', 'future', 'demolish', 'unknown')
ISA_MEASURED = {'A': 'analysis', 'B': 'burner/flame', 'C': 'conductivity', 'D': 'density', 'E': 'voltage', 'F': 'flow', 'G': 'gauging/position', 'H': 'hand', 'I': 'current', 'J': 'power', 'K': 'time', 'L': 'level', 'M': 'moisture', 'N': 'user-defined', 'O': 'user-defined', 'P': 'pressure', 'Q': 'quantity', 'R': 'radiation', 'S': 'speed/frequency', 'T': 'temperature', 'U': 'multivariable', 'V': 'vibration', 'W': 'weight/force', 'X': 'unclassified', 'Y': 'event/state', 'Z': 'position'}
ISA_VARIABLE_MODIFIERS = {'D': 'differential', 'F': 'ratio', 'J': 'scan', 'K': 'rate of change', 'Q': 'integrate/totalize'}
ISA_FUNCTIONS = {'A': 'alarm', 'B': "user's choice", 'C': 'control', 'D': 'differential', 'E': 'primary element', 'G': 'glass/gauge', 'H': 'high', 'I': 'indicate', 'K': 'control station', 'L': 'light/low', 'M': 'middle', 'N': "user's choice", 'O': 'orifice/restriction', 'P': 'test point', 'Q': 'totalize', 'R': 'record', 'S': 'switch', 'T': 'transmit', 'U': 'multifunction', 'V': 'valve/damper', 'W': 'well', 'X': 'unclassified', 'Y': 'relay/compute/convert', 'Z': 'driver/actuator'}

# ===== isa.py =====
"""Tag normalization and ISA-5.1 instrument tag parsing."""
import re
from dataclasses import dataclass, field
from typing import Optional
_DASHES = dict.fromkeys(map(ord, '‐‑‒–—−'), '-')
_COMPACT = re.compile('^([A-Z]{1,6})(\\d{1,6}[A-Z]{0,2})$')

def normalize_tag(raw: Optional[str]) -> Optional[str]:
    """Normalize a printed tag so the same item read twice compares equal.

    ``"fit 0502"``, ``"FIT-0502"``, ``"FIT_0502"`` and ``"FIT0502"`` all become
    ``"FIT-0502"``. Area prefixes and suffixes are preserved
    (``"660 TK 004"`` -> ``"660-TK-004"``).
    """
    if raw is None:
        return None
    s = str(raw).translate(_DASHES).strip().strip('"\'').upper()
    if not s:
        return None
    s = re.sub('[\\s_/]*-[\\s_/]*', '-', s)
    s = re.sub('[\\s_]+', '-', s)
    s = re.sub('-{2,}', '-', s).strip('-')
    m = _COMPACT.match(s)
    if m:
        s = f'{m.group(1)}-{m.group(2)}'
    return s

def normalize_label(raw: Optional[str]) -> str:
    """Normalize free text (boundary names, off-page labels) for matching."""
    s = (raw or '').translate(_DASHES).upper()
    s = re.sub('[^A-Z0-9#\\-\\. ]+', ' ', s)
    return re.sub('\\s+', ' ', s).strip()
_ISA_TAG = re.compile('^(?:(?P<prefix>[0-9][0-9A-Z]*)-)?(?P<letters>[A-Z]{1,6})-(?P<number>[A-Z]?\\d{1,5})(?P<suffix>[A-Z]{0,2})(?:-(?P<ext>[A-Z0-9]{1,4}))?$')
_RELIEF = {'PSV', 'PRV', 'PSE', 'TSV', 'TSE', 'VRV', 'PVRV', 'PVSV'}
ROLE_ORDER = ('relief_device', 'hand_switch', 'final_element', 'relay', 'controller', 'transmitter', 'switch', 'element', 'gauge', 'indicator', 'recorder', 'totalizer', 'alarm', 'other')

@dataclass
class IsaTag:
    tag: str
    prefix: Optional[str]
    letters: str
    number: str
    suffix: str
    variable_code: str
    variable: str
    modifiers: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)
    role: str = 'other'

    @property
    def loop_key(self) -> str:
        base = f'{self.variable_code[0]}-{self.number}'
        return f'{self.prefix}-{base}' if self.prefix else base

def parse_isa_tag(tag: Optional[str]) -> Optional[IsaTag]:
    """Parse an ISA-5.1 style instrument tag. Returns None if it does not fit."""
    t = normalize_tag(tag)
    if not t:
        return None
    m = _ISA_TAG.match(t)
    if not m:
        return None
    letters = m.group('letters')
    first, rest = (letters[0], letters[1:])
    if first not in ISA_MEASURED:
        return None
    variable_code = first
    modifiers: list[str] = []
    state = None
    if first in 'XYZ' and len(rest) >= 2 and (rest[-1] in 'OC') and (rest[-2] in 'IS'):
        state = 'open' if rest[-1] == 'O' else 'closed'
        rest = rest[:-1]
    if letters in _RELIEF:
        functions = ['safety', 'valve']
        role = 'relief_device'
        variable_code = first
    else:
        if rest and rest[0] in ISA_VARIABLE_MODIFIERS and (len(rest) > 1):
            variable_code = first + rest[0]
            modifiers.append(ISA_VARIABLE_MODIFIERS[rest[0]])
            rest = rest[1:]
        functions = [ISA_FUNCTIONS.get(ch, ch) for ch in rest]
        if state:
            functions.append(state)
        role = _role(rest)
        if first == 'H' and role in ('switch', 'controller', 'indicator', 'other'):
            role = 'hand_switch'
    variable = ISA_MEASURED[first]
    if modifiers:
        variable = f'{modifiers[0]} {variable}'
    return IsaTag(tag=t, prefix=m.group('prefix'), letters=letters, number=m.group('number'), suffix=m.group('suffix') or '', variable_code=variable_code, variable=variable, modifiers=modifiers, functions=functions, role=role)

def _role(fn: str) -> str:
    if fn.endswith('V') or fn.endswith('Z'):
        return 'final_element'
    if 'Y' in fn:
        return 'relay'
    if 'C' in fn or fn.endswith('K'):
        return 'controller'
    if 'T' in fn:
        return 'transmitter'
    if 'S' in fn:
        return 'switch'
    if 'E' in fn:
        return 'element'
    if 'G' in fn:
        return 'gauge'
    if 'I' in fn:
        return 'indicator'
    if 'R' in fn:
        return 'recorder'
    if 'Q' in fn:
        return 'totalizer'
    if 'A' in fn:
        return 'alarm'
    return 'other'
SENSING_ROLES = {'transmitter', 'switch', 'element', 'gauge'}
TAG_CANDIDATE = re.compile('\\b(?:\\d{2,4}[- ]?)?[A-Z]{1,5}[- ]?\\d{2,5}[A-Z]?\\b')

# ===== models.py =====
"""Pydantic models for page extractions and the knowledge graph.

Two schemas live here:

* ``PageExtraction`` is what Claude writes for every P&ID sheet after reading
  it visually (``extract/page_NN.json``). It mirrors how an engineer reads a
  drawing: items on the sheet, the pipe runs between them, and the signal
  lines between instruments.
* ``KnowledgeGraph`` is the canonical output (``graph.json``) produced by
  ``build_kg.py``. It is a typed property graph in node-link form.

JSON Schemas for both are generated into ``references/schema/`` by
``python scripts/build_kg.py --write-schemas``.
"""
from typing import Any, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
BBox = list[float]

class _Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', populate_by_name=True)

def _check_bbox(v: Optional[BBox]) -> Optional[BBox]:
    if v is None:
        return v
    if len(v) != 4:
        raise ValueError('bbox must be [x0, y0, x1, y1]')
    if any((c < -0.01 or c > 1.01 for c in v)):
        raise ValueError('bbox must be normalized to 0..1 of the page')
    x0, y0, x1, y1 = v
    return [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]

class ProcessRef(_Strict):
    """A point in the process: an item, or a position on a pipe run.

    Use ``item`` for equipment, components and in-line instruments. Use
    ``line`` (plus optional ``after``) for a tap or tee on a pipe run, where
    ``after`` is the path item immediately upstream of the tap.
    """
    item: Optional[str] = None
    line: Optional[str] = None
    after: Optional[str] = None

    @model_validator(mode='after')
    def _one_target(self) -> 'ProcessRef':
        if bool(self.item) == bool(self.line):
            raise ValueError("ProcessRef needs exactly one of 'item' or 'line'")
        if self.after and (not self.line):
            raise ValueError("'after' is only valid together with 'line'")
        return self
Endpoint = Union[str, ProcessRef]

class _Item(_Strict):
    id: str = Field(description='Unique within the page. Use the tag when the item has one.')
    tag: Optional[str] = Field(None, description="Tag exactly as printed, e.g. 'FIT-0502'.")
    name: Optional[str] = Field(None, description='Descriptive text printed with the item.')
    status: Optional[Literal['new', 'existing', 'future', 'demolish', 'unknown']] = None
    confidence: float = Field(0.9, ge=0.0, le=1.0)
    bbox: Optional[BBox] = None
    notes: Optional[str] = None
    attributes: dict[str, Any] = Field(default_factory=dict)

    @field_validator('bbox')
    @classmethod
    def _bbox_ok(cls, v: Optional[BBox]) -> Optional[BBox]:
        return _check_bbox(v)

class Equipment(_Item):
    kind: str = Field(description="Vocabulary in references/ontology.md, e.g. 'tank', 'centrifugal_pump'.")
    part_of: Optional[str] = Field(None, description='Id of the equipment this is mounted on (agitator on a tank, drive on a pump).')

class Component(_Item):
    kind: str = Field(description="Vocabulary in references/ontology.md, e.g. 'gate_valve', 'control_valve'.")
    actuator: Optional[Literal['manual', 'pneumatic', 'electric', 'hydraulic', 'solenoid', 'self', 'none']] = None
    fail_position: Optional[Literal['FO', 'FC', 'FL', 'FI']] = None
    normal_position: Optional[Literal['open', 'closed']] = None
    size: Optional[str] = None
    loop: Optional[str] = Field(None, description='Override the ISA loop this item belongs to.')

class Instrument(_Item):
    tag: Optional[str] = Field(None, description="Printed tag. Leave empty for untagged gauges and give 'function'.")
    function: Optional[str] = Field(None, description="ISA letters for an untagged instrument, e.g. 'PI' for a bare pressure gauge.")
    location: str = Field('unknown', description='field | local_panel | main_panel | behind_panel | dcs | plc | scada | sis | computer | unknown')
    measures: Optional[ProcessRef] = Field(None, description='Where the instrument senses the process.')
    loop: Optional[str] = Field(None, description='Override the ISA loop this instrument belongs to.')

    @model_validator(mode='after')
    def _tag_or_function(self) -> 'Instrument':
        if not self.tag and (not self.function):
            raise ValueError("an instrument needs a 'tag', or a 'function' (e.g. 'PI') if untagged")
        return self

class Line(_Strict):
    id: str = Field(description="Unique within the page, e.g. 'L1'.")
    line_number: Optional[str] = None
    size: Optional[str] = None
    service: Optional[str] = Field(None, description='Fluid/service code or description.')
    from_: Endpoint = Field(alias='from')
    to: Endpoint
    path: list[str] = Field(default_factory=list, description='Ids of in-line items in flow order.')
    flow_direction: Literal['shown', 'inferred'] = 'shown'
    status: Optional[Literal['new', 'existing', 'future', 'demolish', 'unknown']] = None
    confidence: float = Field(0.85, ge=0.0, le=1.0)
    notes: Optional[str] = None

class Signal(_Strict):
    from_: str = Field(alias='from')
    to: str
    type: str = Field('unknown', description='electrical | pneumatic | software | hydraulic | capillary | wireless | mechanical | unknown')
    purpose: Literal['control', 'measurement', 'trip', 'alarm', 'status', 'unknown'] = 'unknown'
    confidence: float = Field(0.85, ge=0.0, le=1.0)
    notes: Optional[str] = None

class OffPageConnector(_Item):
    direction: Literal['in', 'out']
    other_drawing: Optional[str] = Field(None, description='Drawing number the flow continues on/comes from.')
    other_item: Optional[str] = Field(None, description="Item named at the far end, e.g. '660-TK-004'.")
    line_number: Optional[str] = None

class Boundary(_Item):
    direction: Literal['source', 'sink', 'area'] = Field(description="source/sink for streams entering or leaving; 'area' for a room or zone that area instruments (gas detectors, room temperature) measure")

class SheetInfo(_Strict):
    drawing_number: Optional[str] = None
    title: Optional[str] = None
    revision: Optional[str] = None
    drawing_type: Literal['pid', 'pfd', 'other'] = 'pid'
    issue_status: Optional[str] = Field(None, description="As printed: 'as-built', 'issued for construction', 'draft', 'superseded'...")
    rotation: Optional[int] = None
    legend_notes: list[str] = Field(default_factory=list)

class PageExtraction(_Strict):
    schema_version: str = EXTRACTION_SCHEMA_VERSION
    page: int = Field(ge=1, description='1-based page number in the input PDF.')
    sheet: SheetInfo = Field(default_factory=SheetInfo)
    equipment: list[Equipment] = Field(default_factory=list)
    components: list[Component] = Field(default_factory=list)
    instruments: list[Instrument] = Field(default_factory=list)
    lines: list[Line] = Field(default_factory=list)
    signals: list[Signal] = Field(default_factory=list)
    off_page_connectors: list[OffPageConnector] = Field(default_factory=list)
    boundaries: list[Boundary] = Field(default_factory=list)
    tiles_reviewed: list[str] = Field(default_factory=list)
    unreadable: list[str] = Field(default_factory=list, description='Things seen but not legible.')

    @model_validator(mode='after')
    def _unique_ids(self) -> 'PageExtraction':
        seen: dict[str, str] = {}
        groups = {'equipment': self.equipment, 'components': self.components, 'instruments': self.instruments, 'off_page_connectors': self.off_page_connectors, 'boundaries': self.boundaries, 'lines': self.lines}
        for group, items in groups.items():
            for it in items:
                if it.id in seen:
                    raise ValueError(f"duplicate id '{it.id}' in {group} and {seen[it.id]}")
                seen[it.id] = group
        return self

class Provenance(_Strict):
    sheet: str
    page: int
    bbox: Optional[BBox] = None
    source: str = 'vision'
    local_id: Optional[str] = None

class Node(_Strict):
    id: str
    type: str
    label: str
    tag: Optional[str] = None
    kind: Optional[str] = None
    name: Optional[str] = None
    status: Optional[str] = None
    dexpi_class: Optional[str] = None
    sheets: list[str] = Field(default_factory=list)
    confidence: float = 1.0
    attributes: dict[str, Any] = Field(default_factory=dict)
    provenance: list[Provenance] = Field(default_factory=list)

class Edge(_Strict):
    id: str
    source: str
    target: str
    type: str
    confidence: float = 1.0
    derived: bool = False
    attributes: dict[str, Any] = Field(default_factory=dict)
    sheet: Optional[str] = None

class PlantInfo(_Strict):
    id: str
    name: str
    source_file: Optional[str] = None
    sheets: list[str] = Field(default_factory=list)

class KnowledgeGraph(_Strict):
    schema_version: str = GRAPH_SCHEMA_VERSION
    generator: str
    generated_at: str
    plant: PlantInfo
    nodes: list[Node]
    edges: list[Edge]
    stats: dict[str, Any] = Field(default_factory=dict)
    issues: list[dict[str, Any]] = Field(default_factory=list)

# ===== build.py =====
"""Assemble page extractions into one knowledge graph for one plant."""
import datetime as _dt
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, Optional
from pydantic import ValidationError
TERMINAL_TYPES = {'Equipment', 'Boundary'}

class BuildError(Exception):
    """Raised when extraction files cannot be loaded."""

def load_extractions(extract_dir: Path) -> list[PageExtraction]:
    files = sorted(Path(extract_dir).glob('page_*.json'))
    if not files:
        raise BuildError(f'no page_*.json files in {extract_dir}')
    pages: list[PageExtraction] = []
    errors: list[str] = []
    for f in files:
        try:
            data = json.loads(f.read_text(encoding='utf-8'))
            pages.append(PageExtraction.model_validate(data))
        except json.JSONDecodeError as e:
            errors.append(f'{f.name}: invalid JSON: {e}')
        except ValidationError as e:
            for err in e.errors():
                loc = '.'.join((str(p) for p in err['loc']))
                errors.append(f"{f.name}: {loc}: {err['msg']}")
    if errors:
        raise BuildError('extraction files failed validation:\n  ' + '\n  '.join(errors))
    pages.sort(key=lambda p: p.page)
    return pages

class GraphBuilder:

    def __init__(self, plant_id: str, plant_name: str, source_file: Optional[str]=None):
        self.plant = PlantInfo(id=plant_id, name=plant_name, source_file=source_file)
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []
        self._edge_keys: set[tuple] = set()
        self.issues: list[dict[str, Any]] = []
        self._local: dict[int, dict[str, str]] = defaultdict(dict)
        self._by_tag: dict[str, str] = {}
        self._segments: dict[tuple[int, str], list[str]] = {}
        self._line_paths: dict[tuple[int, str], list[str]] = {}
        self._sheet_of_page: dict[int, str] = {}
        self._page_ids: dict[int, dict[str, str]] = defaultdict(dict)
        self.scopes: dict[tuple[int, str], str] = {}
        self._drawing_of_sheet: dict[str, Optional[str]] = {}

    def issue(self, severity: str, code: str, message: str, *, sheet: Optional[str]=None, page: Optional[int]=None, node: Optional[str]=None, bbox: Optional[list[float]]=None) -> None:
        self.issues.append({k: v for k, v in dict(severity=severity, code=code, message=message, sheet=sheet, page=page, node=node, bbox=bbox).items() if v is not None})

    def _upsert(self, node: Node) -> str:
        existing = self.nodes.get(node.id)
        if existing is None:
            self.nodes[node.id] = node
            return node.id
        if existing.type != node.type:
            pair = {existing.type, node.type}
            if pair == {'Component', 'Instrument'}:
                keep, other = (existing, node) if existing.type == 'Component' else (node, existing)
                keep.attributes = {**other.attributes, **keep.attributes}
                keep.sheets = _merge_list(existing.sheets, node.sheets)
                keep.provenance = existing.provenance + node.provenance
                self.nodes[node.id] = keep
                return node.id
            self.issue('warning', 'type_conflict', f"'{node.id}' read as {existing.type} and as {node.type}; kept {existing.type}", node=node.id)
        if existing.name and node.name and (existing.type == node.type) and (normalize_label(existing.name) != normalize_label(node.name)) and (not _similar(existing.name, node.name)):
            self.issue('warning', 'name_conflict', f"'{node.id}' is described as '{existing.name}' on {existing.sheets[0]} and as '{node.name}' on {node.sheets[0]}", node=node.id, sheet=node.sheets[0])
            existing.attributes.setdefault('other_names', [])
            if node.name not in existing.attributes['other_names']:
                existing.attributes['other_names'].append(node.name)
        existing.sheets = _merge_list(existing.sheets, node.sheets)
        existing.provenance.extend(node.provenance)
        existing.confidence = max(existing.confidence, node.confidence)
        for field in ('name', 'kind', 'status', 'tag', 'dexpi_class'):
            if getattr(existing, field) in (None, '', 'other', 'unknown') and getattr(node, field):
                setattr(existing, field, getattr(node, field))
        for k, v in node.attributes.items():
            if k not in existing.attributes or existing.attributes[k] in (None, '', 'unknown'):
                existing.attributes[k] = v
        return node.id

    def _edge(self, source: str, target: str, etype: str, *, confidence: float=1.0, derived: bool=False, sheet: Optional[str]=None, **attrs: Any) -> Optional[Edge]:
        if source == target:
            return None
        key = (source, target, etype, attrs.get('role'))
        if key in self._edge_keys:
            return None
        self._edge_keys.add(key)
        e = Edge(id=f'E{len(self.edges) + 1:05d}', source=source, target=target, type=etype, confidence=round(confidence, 3), derived=derived, sheet=sheet, attributes={k: v for k, v in attrs.items() if v not in (None, [], '')})
        self.edges.append(e)
        return e

    def _register(self, page: int, local_id: str, tag: Optional[str], gid: str) -> None:
        self._local[page][local_id] = gid
        nt = normalize_tag(tag)
        if nt:
            self._local[page].setdefault(nt, gid)
        nl = normalize_tag(local_id)
        if nl:
            self._local[page].setdefault(nl, gid)

    def resolve(self, page: int, ref: str) -> Optional[str]:
        """Resolve an item reference on a page: local id, then tag, then plant-wide tag."""
        if ref in self._local[page]:
            return self._local[page][ref]
        nt = normalize_tag(ref)
        if nt and nt in self._local[page]:
            return self._local[page][nt]
        if nt and nt in self._by_tag:
            return self._by_tag[nt]
        if nt and nt in self.nodes:
            return nt
        return None

    def add_items(self, ext: PageExtraction) -> None:
        page = ext.page
        dn = ext.sheet.drawing_number
        sheet_id = f'SHEET:{normalize_tag(dn)}' if dn else f'SHEET:P{page:02d}'
        if sheet_id in self.nodes:
            sheet_id = f'{sheet_id}#P{page:02d}'
        self._sheet_of_page[page] = sheet_id
        self._drawing_of_sheet[sheet_id] = dn
        self.plant.sheets.append(sheet_id)
        self._upsert(Node(id=sheet_id, type='Sheet', label=dn or f'Page {page}', name=ext.sheet.title, sheets=[sheet_id], attributes=dict(page=page, drawing_number=dn, title=ext.sheet.title, revision=ext.sheet.revision, drawing_type=ext.sheet.drawing_type, issue_status=ext.sheet.issue_status, notes=ext.sheet.legend_notes, tiles_reviewed=ext.tiles_reviewed, unreadable=ext.unreadable)))

        def prov(item) -> list[Provenance]:
            return [Provenance(sheet=sheet_id, page=page, bbox=item.bbox, local_id=item.id)]
        for eq in ext.equipment:
            tag = normalize_tag(eq.tag)
            scope = self.scopes.get((page, tag)) if tag else None
            base = f'{tag}@{scope}' if scope else tag or f'P{page:02d}.{eq.id}'
            gid = self._unique(page, base, eq.id, sheet_id, eq.bbox)
            kind = _slug(eq.kind)
            if kind not in EQUIPMENT_DEXPI:
                self.issue('info', 'unknown_kind', f"equipment kind '{eq.kind}' not in vocabulary", sheet=sheet_id, page=page, node=gid, bbox=eq.bbox)
            self._upsert(Node(id=gid, type='Equipment', label=tag or eq.name or kind, tag=tag, kind=kind, name=eq.name, status=eq.status, dexpi_class=GRAPH_EQUIPMENT_CLASS.get(kind, GRAPH_EQUIPMENT_FALLBACK), sheets=[sheet_id], confidence=eq.confidence, attributes=_clean(eq.attributes), provenance=prov(eq)))
            self._register(page, eq.id, eq.tag, gid)
            if tag and (not scope):
                self._by_tag[tag] = gid
        for c in ext.components:
            tag = normalize_tag(c.tag)
            gid = self._unique(page, tag or f'P{page:02d}.{c.id}', c.id, sheet_id, c.bbox)
            kind = _slug(c.kind)
            if kind not in COMPONENT_DEXPI:
                self.issue('info', 'unknown_kind', f"component kind '{c.kind}' not in vocabulary", sheet=sheet_id, page=page, node=gid, bbox=c.bbox)
            attrs = _clean(dict(c.attributes, actuator=c.actuator, fail_position=c.fail_position, normal_position=c.normal_position, size=c.size, loop=normalize_tag(c.loop)))
            isa = parse_isa_tag(tag) if tag else None
            scope = self.scopes.get((page, tag)) if tag else None
            if scope:
                gid = self._unique(page, f'{tag}@{scope}', c.id, sheet_id, c.bbox)
            actuated = kind in ACTUATED_COMPONENT_KINDS or c.actuator not in (None, 'manual', 'none', 'self')
            if isa and (not _isa_valve_tag(isa)):
                isa = None
            if isa and (actuated or kind == 'relief_valve'):
                key = normalize_tag(c.loop) or isa.loop_key
                attrs.update(isa_letters=isa.letters, variable=isa.variable, role=isa.role, loop_key=f'{key}@{scope}' if scope else key)
            elif c.loop:
                attrs.update(loop_key=normalize_tag(c.loop), role='final_element')
            self._upsert(Node(id=gid, type='Component', label=tag or (c.name if kind == 'other' and c.name else _pretty(kind)), tag=tag, kind=kind, name=c.name, status=c.status, dexpi_class=GRAPH_COMPONENT_CLASS.get(kind, GRAPH_COMPONENT_FALLBACK), sheets=[sheet_id], confidence=c.confidence, attributes=attrs, provenance=prov(c)))
            self._register(page, c.id, c.tag, gid)
            if tag and (not scope):
                self._by_tag[tag] = gid
        for ins in ext.instruments:
            if not ins.tag:
                gid = self._add_instrument(f'{ins.function}-0', page, sheet_id, node_id=f'P{page:02d}.{ins.id}', location=ins.location, name=ins.name, status=ins.status, confidence=ins.confidence, loop=ins.loop, attributes=ins.attributes, provenance=prov(ins), scoped=True, untagged=True)
                self._register(page, ins.id, None, gid)
                continue
            ntag = normalize_tag(ins.tag)
            scope = self.scopes.get((page, ntag))
            base = f'{ntag}@{scope}' if scope else ntag
            gid = self._unique(page, base, ins.id, sheet_id, ins.bbox)
            loop = ins.loop
            dup = gid[len(base):]
            if scope or dup:
                isa = parse_isa_tag(ntag)
                key = normalize_tag(loop) or (isa.loop_key if isa else None)
                loop = f"{key}{('@' + scope if scope else '')}{dup}" if key else None
            gid = self._add_instrument(ins.tag, page, sheet_id, node_id=gid, location=ins.location, name=ins.name, status=ins.status, confidence=ins.confidence, loop=loop, attributes=ins.attributes, provenance=prov(ins), scoped=bool(scope))
            self._register(page, ins.id, ins.tag, gid)
        for eq in ext.equipment:
            if eq.part_of:
                child, parent = (self.resolve(page, eq.id), self.resolve(page, eq.part_of))
                if parent:
                    self._edge(child, parent, 'PART_OF', confidence=eq.confidence, sheet=sheet_id)
                    self.nodes[child].attributes['part_of'] = parent
                else:
                    self.issue('error', 'unresolved_reference', f"equipment {eq.id} 'part_of': '{eq.part_of}' is not defined", sheet=sheet_id, page=page)
        for o in ext.off_page_connectors:
            gid = f'P{page:02d}.{o.id}'
            self._upsert(Node(id=gid, type='OffPageConnector', label=o.name or o.other_item or o.id, tag=normalize_tag(o.tag), name=o.name, status=o.status, sheets=[sheet_id], confidence=o.confidence, provenance=prov(o), attributes=_clean(dict(o.attributes, direction=o.direction, other_drawing=o.other_drawing, other_item=o.other_item, line_number=o.line_number))))
            self._register(page, o.id, None, gid)
        for b in ext.boundaries:
            label = b.name or b.tag or b.id
            gid = f'BOUNDARY:{normalize_label(label)}'
            self._upsert(Node(id=gid, type='Boundary', label=label, name=b.name, status=b.status, sheets=[sheet_id], confidence=b.confidence, provenance=prov(b), attributes=_clean(dict(b.attributes, direction=b.direction))))
            self._register(page, b.id, None, gid)

    def _unique(self, page: int, gid: str, local_id: str, sheet_id: str, bbox) -> str:
        """Keep two different items that carry the same tag on one sheet apart."""
        seen = self._page_ids[page]
        base, n = (gid, 1)
        while gid in seen and seen[gid] != local_id:
            n += 1
            gid = f'{base}#{n}'
        if n > 1:
            self.issue('warning', 'duplicate_tag', f"tag '{base}' is used by more than one item on this sheet; the copy '{local_id}' was kept separate as '{gid}'", sheet=sheet_id, page=page, node=gid, bbox=bbox)
        seen[gid] = local_id
        return gid

    def _add_instrument(self, tag: str, page: int, sheet_id: str, *, node_id: Optional[str]=None, location: str='unknown', name: Optional[str]=None, status: Optional[str]=None, confidence: float=0.9, loop: Optional[str]=None, attributes: Optional[dict]=None, provenance: Optional[list[Provenance]]=None, scoped: bool=False, untagged: bool=False) -> str:
        ntag = normalize_tag(tag)
        node_id = node_id or ntag
        isa = parse_isa_tag(ntag)
        attrs: dict[str, Any] = dict(attributes or {})
        attrs['location'] = location
        if isa:
            attrs.update(isa_letters=isa.letters, variable=isa.variable, functions=isa.functions, role=isa.role, loop_key=normalize_tag(loop) or (None if untagged else isa.loop_key))
        else:
            attrs.update(role='other', loop_key=normalize_tag(loop))
            self.issue('info', 'non_isa_tag', f"instrument tag '{tag}' does not parse as ISA-5.1", sheet=sheet_id, page=page, node=ntag)
        if untagged:
            attrs['untagged'] = True
            ntag = None
        label = f'{isa.letters} (untagged)' if untagged and isa else node_id
        self._upsert(Node(id=node_id, type='Instrument', label=label, tag=ntag, kind=attrs.get('role'), name=name, status=status, dexpi_class='ProcessInstrumentationFunction', sheets=[sheet_id], confidence=confidence, attributes=_clean(attrs), provenance=provenance or []))
        if not scoped:
            self._by_tag.setdefault(ntag, node_id)
        return node_id

    def add_connectivity(self, ext: PageExtraction) -> None:
        page = ext.page
        sheet_id = self._sheet_of_page[page]
        view = 'pfd' if ext.sheet.drawing_type == 'pfd' else None
        for line in ext.lines:
            key = (page, line.id)
            path_ids: list[str] = []
            for ref in line.path:
                gid = self.resolve(page, ref)
                if gid is None:
                    self.issue('error', 'unresolved_reference', f"line {line.id}: path item '{ref}' is not defined on this page", sheet=sheet_id, page=page)
                    continue
                path_ids.append(gid)
            segs = []
            n = len(path_ids) + 1
            for k in range(1, n + 1):
                sid = f'P{page:02d}.{line.id}.{k}'
                label = line.line_number or f'{line.id}'
                self._upsert(Node(id=sid, type='PipeSegment', label=f'{label} [{k}/{n}]' if n > 1 else label, tag=normalize_tag(line.line_number), status=line.status, sheets=[sheet_id], confidence=line.confidence, dexpi_class=GRAPH_PIPE_SEGMENT_CLASS, attributes=_clean(dict(line_id=line.id, line_number=line.line_number, size=line.size, service=line.service, segment=k, segments=n)), provenance=[Provenance(sheet=sheet_id, page=page, local_id=line.id)]))
                segs.append(sid)
            self._segments[key] = segs
            self._line_paths[key] = path_ids
            for i, item in enumerate(path_ids):
                fd = line.flow_direction
                self._edge(segs[i], item, 'FLOWS_TO', confidence=line.confidence, sheet=sheet_id, flow_direction=fd, line_number=line.line_number, drawing_type=view)
                self._edge(item, segs[i + 1], 'FLOWS_TO', confidence=line.confidence, sheet=sheet_id, flow_direction=fd, line_number=line.line_number, drawing_type=view)
                node = self.nodes[item]
                if node.type == 'Instrument':
                    node.attributes['inline'] = True
        for line in ext.lines:
            segs = self._segments[page, line.id]
            src = self._resolve_endpoint(page, line.from_, sheet_id, f"line {line.id} 'from'")
            dst = self._resolve_endpoint(page, line.to, sheet_id, f"line {line.id} 'to'")
            fd = line.flow_direction
            if src:
                self._edge(src, segs[0], 'FLOWS_TO', confidence=line.confidence, sheet=sheet_id, flow_direction=fd, line_number=line.line_number, drawing_type=view)
            if dst:
                self._edge(segs[-1], dst, 'FLOWS_TO', confidence=line.confidence, sheet=sheet_id, flow_direction=fd, line_number=line.line_number, drawing_type=view)
        for ins in ext.instruments:
            gid = self.resolve(page, ins.id)
            if ins.measures is not None:
                target = self._resolve_endpoint(page, ins.measures, sheet_id, f"instrument {ins.tag} 'measures'")
                if target:
                    self._edge(gid, target, 'MEASURES', confidence=ins.confidence, sheet=sheet_id)
            elif self.nodes[gid].attributes.get('inline'):
                upstream = [e.source for e in self.edges if e.type == 'FLOWS_TO' and e.target == gid and (self.nodes[e.source].type == 'PipeSegment')]
                for u in upstream[:1]:
                    self._edge(gid, u, 'MEASURES', confidence=ins.confidence, sheet=sheet_id, inline=True)
        for sig in ext.signals:
            a = self._resolve_signal_end(page, sig.from_, sheet_id)
            b = self._resolve_signal_end(page, sig.to, sheet_id)
            if a and b:
                self._edge(a, b, 'SIGNAL_TO', confidence=sig.confidence, sheet=sheet_id, signal_type=sig.type, purpose=sig.purpose)

    def _resolve_endpoint(self, page: int, ep: Any, sheet_id: str, what: str) -> Optional[str]:
        if isinstance(ep, str):
            ep = ProcessRef(item=ep)
        if ep.item:
            gid = self.resolve(page, ep.item)
            if gid is None:
                self.issue('error', 'unresolved_reference', f"{what}: '{ep.item}' is not defined", sheet=sheet_id, page=page)
            return gid
        key = (page, ep.line)
        if key not in self._segments:
            self.issue('error', 'unresolved_reference', f"{what}: line '{ep.line}' is not defined", sheet=sheet_id, page=page)
            return None
        segs, path = (self._segments[key], self._line_paths[key])
        if not ep.after:
            return segs[0]
        after = self.resolve(page, ep.after)
        if after in path:
            return segs[path.index(after) + 1]
        self.issue('warning', 'tap_position', f"{what}: '{ep.after}' is not on line '{ep.line}'; attached to the first segment", sheet=sheet_id, page=page)
        return segs[0]

    def _resolve_signal_end(self, page: int, ref: str, sheet_id: str) -> Optional[str]:
        gid = self.resolve(page, ref)
        if gid:
            return gid
        if parse_isa_tag(ref):
            gid = self._add_instrument(ref, page, sheet_id, confidence=0.5, provenance=[Provenance(sheet=sheet_id, page=page)])
            self._register(page, ref, ref, gid)
            self.issue('info', 'implicit_instrument', f"'{ref}' appears only as a signal endpoint; created as an instrument", sheet=sheet_id, page=page, node=gid)
            return gid
        self.issue('error', 'unresolved_reference', f"signal endpoint '{ref}' is not defined", sheet=sheet_id, page=page)
        return None

    def link_off_page(self) -> None:
        """Pair outgoing and incoming off-page connectors across sheets, one to one.

        Every candidate pair is scored and pairs are accepted best-first. A
        drawing number that contradicts the other sheet rules a pair out, so a
        flag pointing at a drawing that was not supplied stays unmatched rather
        than being forced onto the nearest lookalike.
        """
        opcs = [n for n in self.nodes.values() if n.type == 'OffPageConnector']
        outs = [n for n in opcs if n.attributes.get('direction') == 'out']
        ins = [n for n in opcs if n.attributes.get('direction') == 'in']
        pairs = sorted(((self._opc_score(o, i), o.id, i.id) for o in outs for i in ins if i.sheets[0] != o.sheets[0]), reverse=True)
        used: set[str] = set()
        for score, oid, iid in pairs:
            if score < 3 or oid in used or iid in used:
                continue
            used.update((oid, iid))
            o, i = (self.nodes[oid], self.nodes[iid])
            o_dn, i_dn = (self._drawing_of_sheet.get(o.sheets[0]), self._drawing_of_sheet.get(i.sheets[0]))
            if o.attributes.get('other_drawing') and (not _same_drawing(o.attributes['other_drawing'], i_dn)) or (i.attributes.get('other_drawing') and (not _same_drawing(i.attributes['other_drawing'], o_dn))):
                self.issue('warning', 'off_page_reference_mismatch', f"'{o.label}' ({o_dn}) and '{i.label}' ({i_dn}) were paired by line number {o.attributes.get('line_number')}, but their flags name other drawings ({o.attributes.get('other_drawing')} / {i.attributes.get('other_drawing')})", sheet=o.sheets[0], node=oid, bbox=_first_bbox(o))
            self._edge(oid, iid, 'FLOWS_TO', confidence=min(o.confidence, 0.9), off_page=True, match_score=round(score, 2))
            o.attributes['linked_to'] = iid
            self.nodes[iid].attributes['linked_from'] = oid
        for n in outs + ins:
            if n.id in used or self._link_opc_by_item(n):
                continue
            way = 'to' if n.attributes.get('direction') == 'out' else 'from'
            self.issue('warning', 'unmatched_off_page', f"off-page connector '{n.label}' ({way} {n.attributes.get('other_drawing')}) has no matching connector or item", sheet=n.sheets[0], node=n.id, bbox=_first_bbox(n))

    def _opc_score(self, out: Node, inn: Node) -> float:
        out_dn = self._drawing_of_sheet.get(out.sheets[0])
        in_dn = self._drawing_of_sheet.get(inn.sheets[0])
        out_to, in_from = (out.attributes.get('other_drawing'), inn.attributes.get('other_drawing'))
        lo, li = (out.attributes.get('line_number'), inn.attributes.get('line_number'))
        same_line = bool(lo and li and (normalize_tag(lo) == normalize_tag(li)))
        contradiction = out_to and in_dn and (not _same_drawing(out_to, in_dn)) or (in_from and out_dn and (not _same_drawing(in_from, out_dn)))
        if contradiction and (not same_line):
            return float('-inf')
        score = -1.0 if contradiction else 0.0
        if out_to and _same_drawing(out_to, in_dn):
            score += 3
        if in_from and _same_drawing(in_from, out_dn):
            score += 3
        if lo and li:
            score += 4 if same_line else -1
        score += 2 * _jaccard(_tokens(out.label, out.attributes.get('other_item')), _tokens(inn.label, inn.attributes.get('other_item')))
        return score

    def _link_opc_by_item(self, opc: Node) -> bool:
        target = normalize_tag(opc.attributes.get('other_item'))
        gid = self._by_tag.get(target) if target else None
        if not gid or self.nodes[gid].type not in ('Equipment', 'Component', 'Instrument'):
            return False
        if opc.attributes.get('direction') == 'out':
            self._edge(opc.id, gid, 'FLOWS_TO', confidence=0.7, derived=True, off_page=True, linked_by='other_item')
        else:
            self._edge(gid, opc.id, 'FLOWS_TO', confidence=0.7, derived=True, off_page=True, linked_by='other_item')
        opc.attributes['linked_item'] = gid
        return True

    def inherit_measurements(self) -> None:
        """Locate transmitters that read a primary element (FIT reading FE).

        An instrument with no process location of its own takes the location of
        an element that signals to it, or failing that, of an element/sensor in
        the same ISA loop that is located (bubbles drawn touching, no line).
        """
        located: dict[str, str] = {}
        for nid, n in self.nodes.items():
            if n.type == 'Instrument' and n.attributes.get('inline'):
                located[nid] = nid
        for e in self.edges:
            if e.type == 'MEASURES':
                located.setdefault(e.source, e.target)
        sig_in: dict[str, list[str]] = defaultdict(list)
        for e in self.edges:
            if e.type == 'SIGNAL_TO':
                sig_in[e.target].append(e.source)
        by_loop: dict[str, list[str]] = defaultdict(list)
        for nid, n in self.nodes.items():
            if n.type == 'Instrument' and n.attributes.get('loop_key'):
                by_loop[n.attributes['loop_key']].append(nid)
        for nid, n in list(self.nodes.items()):
            if n.type != 'Instrument' or nid in located:
                continue
            if n.attributes.get('role') not in ('transmitter', 'switch', 'gauge', 'indicator', 'recorder', 'totalizer', 'element'):
                continue
            if n.attributes.get('role') != 'transmitter' and n.attributes.get('location') not in ('field', 'unknown', 'local_panel'):
                continue
            source = next((s for s in sig_in.get(nid, []) if s in located and self.nodes[s].type == 'Instrument' and (self.nodes[s].attributes.get('location') in ('field', 'unknown'))), None)
            how = 'signal from primary element'
            if source is None:
                source = next((m for m in by_loop.get(n.attributes.get('loop_key'), []) if m != nid and m in located and (self.nodes[m].attributes.get('role') == 'element')), None)
                how = 'same loop as primary element'
            if source is not None:
                self._edge(nid, located[source], 'MEASURES', derived=True, confidence=min(n.confidence, self.nodes[source].confidence), via=source, inferred_from=how)

    def derive_feeds(self) -> None:
        """Collapse pipes/fittings into equipment-to-equipment FEEDS edges.

        When a drawing set mixes a PFD with P&IDs, equipment-level flow comes
        from the P&IDs. PFD connections are added only where the P&IDs do not
        already connect the two items, with untagged PFD-only equipment (e.g.
        unnumbered pumps) treated as pass-through, and are marked view='pfd'.
        """
        flows = [e for e in self.edges if e.type == 'FLOWS_TO']
        has_pid = any((n.attributes.get('drawing_type') != 'pfd' for n in self.nodes.values() if n.type == 'Sheet'))
        pfd_sheets = {n.id for n in self.nodes.values() if n.type == 'Sheet' and n.attributes.get('drawing_type') == 'pfd'}
        if not has_pid or not pfd_sheets:
            self._feeds_from(flows, lambda n: n.type in TERMINAL_TYPES)
            return
        detail = [e for e in flows if e.attributes.get('drawing_type') != 'pfd']
        self._feeds_from(detail, lambda n: n.type in TERMINAL_TYPES)
        reach: dict[str, set[str]] = defaultdict(set)
        adj: dict[str, list[str]] = defaultdict(list)
        for e in self.edges:
            if e.type == 'FEEDS':
                adj[e.source].append(e.target)

        def reachable(a: str) -> set[str]:
            if a not in reach:
                seen, stack = (set(), list(adj[a]))
                while stack:
                    x = stack.pop()
                    if x not in seen:
                        seen.add(x)
                        stack.extend(adj[x])
                reach[a] = seen
            return reach[a]

        def pfd_terminal(n: Node) -> bool:
            pfd_only_untagged = n.type == 'Equipment' and (not n.tag) and (set(n.sheets) <= pfd_sheets)
            return n.type in TERMINAL_TYPES and (not pfd_only_untagged)
        pfd = [e for e in flows if e.attributes.get('drawing_type') == 'pfd']
        self._feeds_from(pfd, pfd_terminal, view='pfd', keep=lambda a, b: b not in reachable(a))

    def _feeds_from(self, flows: list[Edge], is_terminal, view: Optional[str]=None, keep=lambda a, b: True) -> None:
        out_adj: dict[str, list[str]] = defaultdict(list)
        for e in flows:
            out_adj[e.source].append(e.target)
        for start in [n.id for n in self.nodes.values() if is_terminal(n)]:
            seen = {start}
            stack: list[tuple[str, list[str]]] = [(t, [t]) for t in out_adj[start]]
            while stack:
                node_id, via = stack.pop()
                if node_id in seen:
                    continue
                seen.add(node_id)
                node = self.nodes[node_id]
                if is_terminal(node):
                    if keep(start, node_id):
                        lines = _merge_list([], [self.nodes[v].attributes.get('line_number') for v in via[:-1] if self.nodes[v].type == 'PipeSegment'])
                        comps = [self.nodes[v].label for v in via[:-1] if self.nodes[v].type in ('Component', 'Instrument', 'Equipment')]
                        off_page = any((self.nodes[v].type == 'OffPageConnector' for v in via))
                        self._edge(start, node_id, 'FEEDS', derived=True, via_lines=[l for l in lines if l], via_items=comps, off_page=off_page or None, view=view)
                    continue
                for t in out_adj[node_id]:
                    stack.append((t, via + [t]))

    def finalize(self) -> KnowledgeGraph:
        plant_node = Node(id=f'PLANT:{self.plant.id}', type='Plant', label=self.plant.name, name=self.plant.name, attributes=_clean({'source_file': self.plant.source_file}))
        self._upsert(plant_node)
        for sid in self.plant.sheets:
            self._edge(sid, plant_node.id, 'PART_OF')
        stats = _stats(self.nodes.values(), self.edges, self.issues)
        return KnowledgeGraph(generator=f'pid-to-kg {__version__}', generated_at=_dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(), plant=self.plant, nodes=list(self.nodes.values()), edges=self.edges, stats=stats, issues=self.issues)

def build_graph(pages: Iterable[PageExtraction], plant_id: str, plant_name: str, source_file: Optional[str]=None) -> KnowledgeGraph:
    pages = list(pages)
    b = GraphBuilder(plant_id, plant_name, source_file)
    b.scopes = tag_scopes(pages)
    for (page, tag), scope in sorted(b.scopes.items()):
        b.issue('info', 'tag_reused', f"'{tag}' identifies different items on different sheets; kept as '{tag}@{scope}'", page=page, node=f'{tag}@{scope}')
    for p in sorted(pages, key=lambda p: (p.sheet.drawing_type == 'pfd', p.page)):
        b.add_items(p)
    for p in pages:
        b.add_connectivity(p)
    b.link_off_page()
    b.inherit_measurements()
    derive_loops(b)
    b.derive_feeds()
    return b.finalize()

def tag_scopes(pages: list[PageExtraction]) -> dict[tuple[int, str], str]:
    """Find instrument tags that are reused for different instruments on different sheets.

    ISA tags should be unique plant-wide, and an instrument drawn on two sheets
    must merge into one node. Some drawing sets, however, restart numbering
    per unit. Instruments are compared by loop group: if the same loop group
    senses disjoint process locations on two sheets (different equipment or
    different pipe runs), every tag of that group on those sheets is scoped to
    its sheet. Returns {(page, normalized tag): sheet suffix}.
    """
    signature: dict[str, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
    members: dict[str, dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    suffix: dict[int, str] = {}
    for p in pages:
        suffix[p.page] = normalize_tag(p.sheet.drawing_number) or f'P{p.page:02d}'
        tags = {i.id: normalize_tag(i.tag) for grp in (p.equipment, p.components, p.instruments) for i in grp if i.tag}
        lines = {l.id: l for l in p.lines}

        def ends(line) -> set[str]:
            out = set()
            for ep in (line.from_, line.to):
                if isinstance(ep, str) and ep in tags:
                    out.add(tags[ep])
            return out

        def where(local_id: str, ref) -> set[str]:
            found: set[str] = set()
            if ref is not None and ref.item:
                found.add(tags.get(ref.item) or normalize_tag(ref.item))
            elif ref is not None and ref.line in lines:
                found |= ends(lines[ref.line])
            for l in p.lines:
                if local_id in l.path:
                    found |= ends(l)
            found.discard(None)
            return found
        for ins in p.instruments:
            if not ins.tag:
                continue
            t = normalize_tag(ins.tag)
            isa = parse_isa_tag(t)
            key = normalize_tag(ins.loop) or (isa.loop_key if isa else t)
            members[key][p.page].append(t)
            signature[key][p.page] |= where(ins.id, ins.measures)
        for c in p.components:
            t = normalize_tag(c.tag)
            isa = parse_isa_tag(t) if t else None
            actuated = _slug(c.kind) in ACTUATED_COMPONENT_KINDS or c.actuator not in (None, 'manual', 'none', 'self')
            if isa and actuated:
                key = normalize_tag(c.loop) or isa.loop_key
                members[key][p.page].append(t)
                signature[key][p.page] |= where(c.id, None)
    eq_sig: dict[str, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
    refs: dict[int, set[str]] = defaultdict(set)
    for p in pages:
        if p.sheet.drawing_type == 'pfd':
            continue
        terminal: dict[str, str] = {}
        for grp in (p.equipment, p.boundaries):
            for i in grp:
                terminal[i.id] = normalize_tag(i.tag) or normalize_label(i.name or i.id)
        for o in p.off_page_connectors:
            terminal[o.id] = normalize_tag(o.other_item) or normalize_label(o.name or o.id)
            if o.other_drawing:
                refs[p.page].add(normalize_tag(o.other_drawing))
        adj: dict[str, set[str]] = defaultdict(set)
        for l in p.lines:
            ends = []
            for ep in (l.from_, l.to):
                if isinstance(ep, str):
                    ends.append(ep)
                elif ep.item:
                    ends.append(ep.item)
                else:
                    ends.append('line:' + ep.line)
            chain = [ends[0]] + list(l.path) + [ends[1]]
            for a, b in zip(chain, chain[1:]):
                adj[a].add(b)
                adj[b].add(a)
            for x in chain:
                adj['line:' + l.id].add(x)
                adj[x].add('line:' + l.id)
        for e in p.equipment:
            tag = normalize_tag(e.tag)
            if not tag:
                continue
            seen, stack = ({e.id}, list(adj[e.id]))
            while stack:
                x = stack.pop()
                if x in seen:
                    continue
                seen.add(x)
                if x in terminal:
                    eq_sig[tag][p.page].add(terminal[x])
                    continue
                stack.extend(adj[x])
    eq_tags: dict[int, set[str]] = defaultdict(set)
    for p in pages:
        eq_tags[p.page] = {normalize_tag(e.tag) for e in p.equipment if e.tag}
    scopes: dict[tuple[int, str], str] = {}
    for tag, per_page in eq_sig.items():
        located = [pg for pg, s in per_page.items() if s]
        for a in located:
            for b in located:
                shared = eq_tags[a] & eq_tags[b]
                if a >= b or not (per_page[a] - shared).isdisjoint(per_page[b] - shared):
                    continue
                if suffix[b] in refs[a] or suffix[a] in refs[b]:
                    continue
                scopes[a, tag] = suffix[a]
                scopes[b, tag] = suffix[b]
    for key, per_page in signature.items():
        located = [pg for pg, s in per_page.items() if s]
        clash = {pg for a in located for b in located if a != b and per_page[a].isdisjoint(per_page[b]) for pg in (a, b)}
        for pg in clash:
            for t in members[key][pg]:
                scopes[pg, t] = suffix[pg]
    return scopes

def _slug(s: str) -> str:
    return re.sub('[^a-z0-9]+', '_', (s or 'other').lower()).strip('_') or 'other'

def _pretty(kind: str) -> str:
    return kind.replace('_', ' ')

def _clean(d: dict) -> dict:
    return {k: v for k, v in d.items() if v not in (None, '', [], {})}

def _merge_list(a: list, b: Iterable) -> list:
    out = list(a)
    for x in b:
        if x not in out:
            out.append(x)
    return out

def _first_bbox(n: Node) -> Optional[list[float]]:
    return next((p.bbox for p in n.provenance if p.bbox), None)

def _same_drawing(a: Optional[str], b: Optional[str]) -> bool:
    if not a or not b:
        return False
    na, nb = (normalize_tag(a), normalize_tag(b))
    if na == nb or na.endswith(nb) or nb.endswith(na):
        return True
    return na.startswith(nb + '-') or nb.startswith(na + '-')

def _tokens(*parts: Optional[str]) -> set[str]:
    words: set[str] = set()
    for p in parts:
        words.update((w for w in normalize_label(p).split() if len(w) > 1 and w not in {'TO', 'FROM', 'DWG', 'THE', 'AND'}))
    return words
_ISA_VALVE_FUNCTIONS = {'V', 'CV', 'SV', 'Y', 'Z', 'SE', 'SO', 'SC', 'Q'}

def _isa_valve_tag(isa) -> bool:
    """FV, LCV, PSV, XV, HV... rather than a valve-type code such as KGV or BAV."""
    if isa.role == 'relief_device':
        return True
    rest = isa.letters[len(isa.variable_code):]
    return rest in _ISA_VALVE_FUNCTIONS or rest.endswith('CV')

def _similar(a: str, b: str) -> bool:
    """Descriptions that share most of their words ('SUMP' vs 'WTP SUMP')."""
    ta, tb = (_tokens(a), _tokens(b))
    return bool(ta and tb) and (ta <= tb or tb <= ta or _jaccard(ta, tb) >= 0.5)

def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0

def _stats(nodes: Iterable[Node], edges: list[Edge], issues: list[dict]) -> dict[str, Any]:
    nodes = list(nodes)
    by_type: dict[str, int] = defaultdict(int)
    for n in nodes:
        by_type[n.type] += 1
    e_type: dict[str, int] = defaultdict(int)
    for e in edges:
        e_type[e.type] += 1
    loops: dict[str, int] = defaultdict(int)
    for n in nodes:
        if n.type == 'ControlLoop':
            loops[n.kind or 'unknown'] += 1
    sev: dict[str, int] = defaultdict(int)
    for i in issues:
        sev[i['severity']] += 1
    return {'nodes': len(nodes), 'edges': len(edges), 'nodes_by_type': dict(sorted(by_type.items())), 'edges_by_type': dict(sorted(e_type.items())), 'loops_by_type': dict(sorted(loops.items())), 'issues_by_severity': dict(sev)}

# ===== loops.py =====
"""Control-loop inference.

Loops are inferred in two steps:

1. **Tag grouping (ISA-5.1).** Instruments and actuated components sharing a
   measured-variable letter and loop number (FT-101, FIC-101, FV-101) form a
   loop ``F-101``. An explicit ``loop`` on an item overrides this.
2. **Signal tracing.** Signal lines refine the groups: a controller's output
   is followed (through relays such as I/P converters) to the final element it
   moves, even when the numbers differ; controller-to-controller signals
   become cascades; and sensors wired into a controller from another loop
   number are added as inputs.
"""
from collections import defaultdict
from typing import TYPE_CHECKING, Optional
if TYPE_CHECKING:
    pass
SENSOR_ROLES = {'transmitter', 'element', 'switch', 'gauge', 'indicator', 'recorder', 'totalizer', 'alarm'}
READOUT_ROLES = {'indicator', 'recorder', 'totalizer', 'alarm'}
PANEL_LOCATIONS = {'main_panel', 'behind_panel', 'dcs', 'plc', 'scada', 'sis', 'computer'}

def _member_role(n: Node) -> str:
    """Role within a loop: panel indicators and alarms are read-outs, not sensors."""
    r = _role__loops(n)
    if r in READOUT_ROLES and n.attributes.get('location') in PANEL_LOCATIONS:
        return 'readout'
    return r

def loop_variable(key: str) -> Optional[str]:
    """Measured variable named by a loop key such as 'F-101', '660-F-0502' or 'S-1@M702'."""
    core = key.split('@')[0].split('#')[0]
    parts = core.split('-')
    code = parts[-2] if len(parts) >= 2 else ''
    if not code or code[0] not in ISA_MEASURED:
        return None
    var = ISA_MEASURED[code[0]]
    if len(code) > 1 and code[1] in ISA_VARIABLE_MODIFIERS:
        var = f'{ISA_VARIABLE_MODIFIERS[code[1]]} {var}'
    return var

def _role__loops(n: Node) -> str:
    if n.type == 'Component':
        if n.kind == 'relief_valve' or n.attributes.get('role') == 'relief_device':
            return 'relief_device'
        return 'final_element'
    if n.type == 'Equipment':
        return 'final_element'
    return n.attributes.get('role', 'other')

def _is_final(n: Node) -> bool:
    if n.type == 'Component':
        return n.kind in ACTUATED_COMPONENT_KINDS or n.attributes.get('role') == 'final_element' or n.attributes.get('actuator') not in (None, 'manual', 'none', 'self')
    if n.type == 'Equipment':
        return True
    return n.attributes.get('role') == 'final_element'

def derive_loops(b: 'GraphBuilder') -> None:
    nodes = b.nodes
    sig_out: dict[str, list[str]] = defaultdict(list)
    sig_in: dict[str, list[str]] = defaultdict(list)
    sig_purpose: dict[tuple[str, str], str] = {}
    for e in b.edges:
        if e.type == 'SIGNAL_TO':
            sig_out[e.source].append(e.target)
            sig_in[e.target].append(e.source)
            sig_purpose[e.source, e.target] = e.attributes.get('purpose', 'unknown')
    groups: dict[str, dict[str, str]] = defaultdict(dict)
    for n in nodes.values():
        key = n.attributes.get('loop_key')
        if key and n.type in ('Instrument', 'Component'):
            groups[key][n.id] = _member_role(n)
    cascades: set[tuple[str, str]] = set()
    loop_of = {nid: key for key, members in groups.items() for nid in members}
    for key, members in list(groups.items()):
        for cid in [m for m, r in members.items() if r == 'controller']:
            for target, via in _trace_outputs(cid, sig_out, nodes):
                tn = nodes[target]
                if tn.type == 'Instrument' and tn.attributes.get('role') == 'controller':
                    other = loop_of.get(target)
                    if other and other != key:
                        cascades.add((key, other))
                    continue
                if _is_final(tn):
                    members.setdefault(target, 'final_element')
                    for r in via:
                        members.setdefault(r, 'relay')
                    b._edge(cid, target, 'ACTUATES', derived=True, via=[nodes[r].label for r in via] or None)
            for src in sig_in.get(cid, []):
                sn = nodes[src]
                if sn.type == 'Instrument' and sn.attributes.get('role') in SENSOR_ROLES:
                    members.setdefault(src, 'sensor_input')
        for sid in [m for m, r in members.items() if r in ('switch', 'hand_switch', 'transmitter', 'alarm', 'other')]:
            for target, via in _trace_outputs(sid, sig_out, nodes):
                if _is_final(nodes[target]) and target not in members:
                    members[target] = 'final_element'
                    b._edge(sid, target, 'ACTUATES', derived=True, via=[nodes[r].label for r in via] or None)
    loop_ids: dict[str, str] = {}
    for key, members in sorted(groups.items()):
        roles = set(members.values())
        if len(members) < 2 and 'controller' not in roles:
            continue
        lid = f'LOOP:{key}'
        loop_ids[key] = lid
        loop_type = _loop_type(members, nodes, sig_purpose)
        variable = loop_variable(key) or next((nodes[m].attributes.get('variable') for m in members if nodes[m].attributes.get('variable')), None)
        sheets: list[str] = []
        for m in members:
            for s in nodes[m].sheets:
                if s not in sheets:
                    sheets.append(s)
        sensors = [m for m, r in members.items() if r in SENSOR_ROLES or r == 'sensor_input']
        controllers = [m for m, r in members.items() if r == 'controller']
        finals = [m for m, r in members.items() if r == 'final_element']
        measured_at = _measured_points(sensors, b)
        manipulated_at = _manipulated_points(finals, b)
        node = Node(id=lid, type='ControlLoop', label=key, kind=loop_type, sheets=sheets, confidence=min((nodes[m].confidence for m in members)), dexpi_class='InstrumentationLoopFunction', attributes={k: v for k, v in dict(variable=variable, loop_type=loop_type, sensors=sensors, controllers=controllers, final_elements=finals, relays=[m for m, r in members.items() if r == 'relay'], readouts=[m for m, r in members.items() if r == 'readout'], measured_at=measured_at, manipulated_at=manipulated_at).items() if v})
        node.attributes['description'] = _describe(node, b)
        b._upsert(node)
        for m, role in members.items():
            b._edge(m, lid, 'MEMBER_OF', derived=True, role=role)
        if loop_type == 'interlock':
            for s in sensors:
                for f in finals:
                    b._edge(s, f, 'TRIPS', derived=True, loop=lid)
    for master, slave in sorted(cascades):
        if master in loop_ids and slave in loop_ids:
            b._edge(loop_ids[master], loop_ids[slave], 'CASCADES_TO', derived=True)
            b.nodes[loop_ids[master]].attributes.setdefault('cascade_slaves', []).append(loop_ids[slave])
            b.nodes[loop_ids[slave]].attributes['cascade_master'] = loop_ids[master]
    for lid in loop_ids.values():
        ln = b.nodes[lid]
        if ln.attributes.get('cascade_slaves') or ln.attributes.get('cascade_master'):
            ln.attributes['description'] = _describe(ln, b)
    for key, lid in loop_ids.items():
        ln = b.nodes[lid]
        a = ln.attributes
        if ln.kind == 'control':
            if not a.get('final_elements') and (not a.get('cascade_slaves')):
                b.issue('warning', 'loop_no_final_element', f'control loop {key} has a controller but no final element', node=lid)
            if not a.get('sensors'):
                b.issue('info', 'loop_no_sensor', f'control loop {key} has a controller but no sensor', node=lid)
        for c in a.get('controllers', []):
            if not sig_in.get(c) and (not sig_out.get(c)):
                b.issue('info', 'loop_no_signals', f'controller {c} has no signal lines; loop {key} built from tag numbers only', node=c)

def _trace_outputs(start: str, sig_out: dict[str, list[str]], nodes: dict[str, Node], max_depth: int=4) -> list[tuple[str, list[str]]]:
    """Follow signals from ``start`` through relays; return (endpoint, relays) pairs."""
    results: list[tuple[str, list[str]]] = []
    stack = [(t, []) for t in sig_out.get(start, [])]
    seen = {start}
    while stack:
        nid, via = stack.pop()
        if nid in seen or len(via) > max_depth:
            continue
        seen.add(nid)
        n = nodes[nid]
        if n.type == 'Instrument' and n.attributes.get('role') in ('relay', 'other') and sig_out.get(nid):
            for t in sig_out[nid]:
                stack.append((t, via + [nid]))
            continue
        results.append((nid, via))
    return results

def _loop_type(members: dict[str, str], nodes: dict[str, Node], sig_purpose: dict[tuple[str, str], str]) -> str:
    roles = set(members.values())
    if any((p == 'trip' for (a, _), p in sig_purpose.items() if a in members)):
        return 'interlock'
    if 'controller' in roles:
        return 'control'
    variables = {nodes[m].attributes.get('variable') for m in members}
    if 'final_element' in roles:
        if 'hand' in variables or 'hand_switch' in roles:
            return 'manual'
        process_switch = any((r in ('switch', 'alarm') and nodes[m].attributes.get('variable') not in ('event/state', 'unclassified', 'position', 'hand') for m, r in members.items()))
        if process_switch:
            return 'interlock'
        if roles & {'transmitter', 'element', 'sensor_input'}:
            return 'control'
        return 'on_off'
    return 'monitoring'

def sensed_points(nid: str, nodes: dict[str, Node], edges: list) -> list[str]:
    """Where an instrument senses the process, as human-readable labels."""
    if nodes[nid].attributes.get('inline'):
        return [point_label(nid, nodes, edges)]
    return [point_label(e.target, nodes, edges) for e in edges if e.type == 'MEASURES' and e.source == nid]

def _measured_points(sensors: list[str], b: 'GraphBuilder') -> list[str]:
    out: list[str] = []
    for s in sensors:
        for lbl in sensed_points(s, b.nodes, b.edges):
            if lbl not in out:
                out.append(lbl)
    return out

def _manipulated_points(finals: list[str], b: 'GraphBuilder') -> list[str]:
    out: list[str] = []
    for f in finals:
        n = b.nodes[f]
        if n.type == 'Equipment':
            continue
        lines = {b.nodes[e.source].attributes.get('line_number') for e in b.edges if e.type == 'FLOWS_TO' and e.target == f and (b.nodes[e.source].type == 'PipeSegment')}
        lines.discard(None)
        if lines:
            out.append(f"{n.label} on {', '.join(sorted(lines))}")
    return out

def point_label(nid: str, nodes: dict[str, Node], edges: list) -> str:
    """Human-readable process location.

    An item gives its label; a pipe segment or an in-line instrument gives
    ``line (nearest upstream item -> nearest downstream item)``.
    """
    n = nodes[nid]
    inline = n.type == 'Instrument' and n.attributes.get('inline')
    if n.type != 'PipeSegment' and (not inline):
        return n.label
    up = _nearest(nid, nodes, edges, upstream=True)
    down = _nearest(nid, nodes, edges, upstream=False)
    line = n.attributes.get('line_number')
    if not line:
        line = next((nodes[e.source].attributes.get('line_number') for e in edges if e.type == 'FLOWS_TO' and e.target == nid and (nodes[e.source].type == 'PipeSegment')), None)
    where = f"{line or 'line'} ({up or '?'} -> {down or '?'})"
    return f'in-line on {where}' if inline else where

def _nearest(start: str, nodes: dict[str, Node], edges: list, upstream: bool, limit: int=50) -> Optional[str]:
    """Nearest equipment/component/boundary label upstream or downstream of a segment."""
    adj: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e.type == 'FLOWS_TO':
            if upstream:
                adj[e.target].append(e.source)
            else:
                adj[e.source].append(e.target)
    frontier, seen = ([start], {start})
    for _ in range(limit):
        nxt = []
        for nid in frontier:
            for other in adj[nid]:
                if other in seen:
                    continue
                seen.add(other)
                if nodes[other].type in ('Equipment', 'Boundary', 'Component', 'Instrument', 'OffPageConnector'):
                    return nodes[other].label
                nxt.append(other)
        if not nxt:
            return None
        frontier = nxt
    return None

def _describe(loop: Node, b: 'GraphBuilder') -> str:
    a = loop.attributes
    lbl = lambda ids: ', '.join((b.nodes[i].label for i in ids))
    var = a.get('variable') or 'process'
    parts = [f"{loop.kind.replace('_', ' ').capitalize()} loop {loop.label} ({var})."]
    if a.get('sensors'):
        where = f" ({'; '.join(a['measured_at'])})" if a.get('measured_at') else ''
        parts.append(f"Sensed by {lbl(a['sensors'])}{where}.")
    if a.get('controllers'):
        locs = {b.nodes[c].attributes.get('location', 'unknown') for c in a['controllers']}
        parts.append(f"Controlled by {lbl(a['controllers'])} ({', '.join(sorted(locs))}).")
    if a.get('final_elements'):
        placed = {m.split(' on ')[0]: m for m in a.get('manipulated_at', [])}
        acts = [placed.get(b.nodes[f].label, b.nodes[f].label) for f in a['final_elements']]
        parts.append(f"Acts on {'; '.join(acts)}.")
    if a.get('cascade_slaves'):
        parts.append(f"Cascade master: sets the setpoint of {lbl(a['cascade_slaves'])}.")
    if a.get('cascade_master'):
        parts.append(f"Cascade slave of {b.nodes[a['cascade_master']].label}.")
    return ' '.join(parts)

# ===== qa.py =====
"""Quality checks on a built graph, and the QA report Claude uses for its second pass."""
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Optional
LOW_CONFIDENCE = 0.6
_MONTHS = re.compile('^(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[A-Z]*-\\d')

def run_qa(kg: KnowledgeGraph, work_dir: Optional[Path]=None) -> list[dict[str, Any]]:
    """Return graph-level issues (build issues are already in ``kg.issues``)."""
    issues: list[dict[str, Any]] = []
    nodes = {n.id: n for n in kg.nodes}
    flow_deg: dict[str, int] = defaultdict(int)
    any_deg: dict[str, int] = defaultdict(int)
    measured: set[str] = set()
    for e in kg.edges:
        any_deg[e.source] += 1
        any_deg[e.target] += 1
        if e.type == 'FLOWS_TO':
            flow_deg[e.source] += 1
            flow_deg[e.target] += 1
        elif e.type == 'MEASURES':
            measured.add(e.source)

    def add(sev: str, code: str, msg: str, node=None) -> None:
        n = nodes.get(node) if node else None
        bbox = next((p.bbox for p in n.provenance if p.bbox), None) if n else None
        sheet = n.sheets[0] if n and n.sheets else None
        page = n.provenance[0].page if n and n.provenance else None
        issues.append({k: v for k, v in dict(severity=sev, code=code, message=msg, node=node, sheet=sheet, page=page, bbox=bbox).items() if v is not None})
    for n in kg.nodes:
        if n.type == 'Equipment' and flow_deg[n.id] == 0 and (not n.attributes.get('part_of')):
            add('warning', 'equipment_not_connected', f'equipment {n.label} has no process connections', n.id)
        elif n.type == 'Component' and flow_deg[n.id] == 0:
            add('warning', 'component_not_connected', f"component {n.label} is not on any line (add it to a line 'path')", n.id)
        elif n.type == 'Instrument':
            role = n.attributes.get('role')
            loc = n.attributes.get('location', 'unknown')
            if role in SENSING_ROLES and loc in ('field', 'unknown') and (n.id not in measured) and (not n.attributes.get('inline')):
                add('warning', 'instrument_not_located', f"{n.label} ({role}) senses the process but has no 'measures' location", n.id)
            if any_deg[n.id] == 0:
                add('info', 'isolated_instrument', f'{n.label} has no connections at all', n.id)
        if n.type not in ('Plant', 'Sheet') and n.confidence < LOW_CONFIDENCE:
            add('info', 'low_confidence', f'{n.label} was read with confidence {n.confidence:.2f}', n.id)
    padded: dict[str, list[str]] = defaultdict(list)
    for n in kg.nodes:
        if n.tag and n.type == 'Equipment':
            padded[re.sub('(?<![0-9])0+(?=[0-9])', '', n.tag.split('@')[0].split('#')[0])].append(n.id)
    for ids in padded.values():
        tags = sorted({nodes[i].tag for i in ids})
        if len(tags) > 1:
            add('warning', 'near_duplicate_tags', f"tags {', '.join(tags)} differ only in zero padding; probably one item drawn with inconsistent tags (check the sheets)", ids[0])
    issues.extend(_revision_overlap(kg))
    inferred = sum((1 for e in kg.edges if e.type == 'FLOWS_TO' and e.attributes.get('flow_direction') == 'inferred'))
    if inferred:
        issues.append({'severity': 'info', 'code': 'inferred_flow_direction', 'message': f'{inferred} flow edges have inferred (not drawn) direction'})
    if work_dir:
        issues.extend(_coverage_issues(kg, Path(work_dir)))
        issues.extend(_hint_issues(kg, Path(work_dir)))
    return issues

def _revision_overlap(kg: KnowledgeGraph) -> list[dict[str, Any]]:
    """Two sheets sharing most of their tags are probably two revisions of one drawing."""
    tags: dict[str, set[str]] = defaultdict(set)
    for n in kg.nodes:
        if n.tag and n.type in ('Equipment', 'Instrument', 'Component'):
            for s in {p.sheet for p in n.provenance}:
                tags[s].add(n.tag)
    out = []
    sheets = sorted((t for t in tags if len(tags[t]) >= 5))
    for i, a in enumerate(sheets):
        for b in sheets[i + 1:]:
            shared = tags[a] & tags[b]
            frac = len(shared) / min(len(tags[a]), len(tags[b]))
            if frac >= 0.5:
                out.append({'severity': 'warning', 'code': 'possible_duplicate_revision', 'sheet': b, 'message': f'{a} and {b} share {len(shared)} tags ({frac:.0%} of the smaller sheet); if they are two revisions of the same drawing, keep only the current one in this graph and ask the user what to do with the other'})
    return out

def _coverage_issues(kg: KnowledgeGraph, work: Path) -> list[dict[str, Any]]:
    out = []
    for n in kg.nodes:
        if n.type != 'Sheet':
            continue
        page = n.attributes.get('page')
        tiles_file = work / 'pages' / f'page_{page:02d}' / 'tiles.json'
        if not tiles_file.exists():
            continue
        tiles = json.loads(tiles_file.read_text(encoding='utf-8'))
        expected = {t['name'] for t in tiles['tiles'] if not t.get('blank')}
        reviewed = set(n.attributes.get('tiles_reviewed', []))
        missing = sorted(expected - reviewed)
        if missing:
            out.append({'severity': 'warning', 'code': 'tiles_not_reviewed', 'sheet': n.id, 'page': page, 'message': f"{len(missing)} non-blank tiles not listed in tiles_reviewed: {', '.join(missing)}"})
    return out

def _hint_issues(kg: KnowledgeGraph, work: Path) -> list[dict[str, Any]]:
    """Compare tags found by OCR / the text layer with tags in the graph."""
    out = []
    known = {n.tag for n in kg.nodes if n.tag} | {n.id for n in kg.nodes}
    known_core = {_core(t) for t in known if t}
    drawings = {_core(normalize_tag(v)) for n in kg.nodes for v in (n.attributes.get('drawing_number'), n.attributes.get('other_drawing')) if v}
    blob = _core(normalize_tag(' '.join((f"{n.name or ''} {n.label} {json.dumps(n.attributes)}" for n in kg.nodes))) or '')
    by_number: dict[str, set[str]] = defaultdict(set)
    for t in known:
        p = parse_isa_tag(t) if t else None
        if p:
            by_number[p.number].add(p.letters)
    for n in kg.nodes:
        if n.type != 'Sheet':
            continue
        page = n.attributes.get('page')
        hint_file = work / 'hints' / f'page_{page:02d}.json'
        if not hint_file.exists():
            continue
        hints = json.loads(hint_file.read_text(encoding='utf-8'))
        missed = []
        for cand in hints.get('tag_candidates', []):
            t = normalize_tag(cand['text'])
            if not t or t in known:
                continue
            core = _core(t)
            if core in known_core or core in drawings or _MONTHS.match(t):
                continue
            if any((core in k or k in core for k in known_core if len(k) >= 4)) or core in blob:
                continue
            isa = parse_isa_tag(t)
            if not isa and (not cand.get('equipment_like')):
                continue
            if isa and any((_close(isa.letters, l) for l in by_number.get(isa.number, ()))):
                continue
            missed.append(cand)
        if missed:
            listed = ', '.join((f"{c['text']}" for c in missed[:40]))
            out.append({'severity': 'warning', 'code': 'possible_missed_tags', 'sheet': n.id, 'page': page, 'count': len(missed), 'message': f"{len(missed)} tags found by {hints.get('source', 'hints')} are not in the graph: {listed}", 'candidates': missed})
    return out

def _edit1(a: str, b: str) -> bool:
    """True if a and b differ by at most one substitution, insertion or deletion."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum((x != y for x, y in zip(a, b))) <= 1
    if len(a) > len(b):
        a, b = (b, a)
    return any((a == b[:i] + b[i + 1:] for i in range(len(b))))

def _core(tag: str) -> str:
    """Tag without separators, so 'FIT-0502' and 'FIT0502' match."""
    return tag.replace('-', '')

def tiles_for_bbox(work: Path, page: int, bbox: Optional[list[float]]) -> list[str]:
    if not bbox:
        return []
    f = work / 'pages' / f'page_{page:02d}' / 'tiles.json'
    if not f.exists():
        return []
    tiles = json.loads(f.read_text(encoding='utf-8'))['tiles']
    x0, y0, x1, y1 = bbox
    cx, cy = ((x0 + x1) / 2, (y0 + y1) / 2)
    hits = [t['name'] for t in tiles if t['norm'][0] <= cx <= t['norm'][2] and t['norm'][1] <= cy <= t['norm'][3]]
    return hits[:2]

def write_report(kg: KnowledgeGraph, issues: list[dict[str, Any]], path: Path, work_dir: Optional[Path]=None) -> None:
    sev_order = {'error': 0, 'warning': 1, 'info': 2}
    nodes = {n.id: n for n in kg.nodes}
    for i in issues:
        n = nodes.get(i.get('node', ''))
        if n and n.provenance:
            i.setdefault('page', n.provenance[0].page)
            if not i.get('bbox'):
                bb = next((p.bbox for p in n.provenance if p.bbox), None)
                if bb:
                    i['bbox'] = bb
    issues = sorted(issues, key=lambda i: (sev_order.get(i['severity'], 3), i.get('page') or 0, i['code']))
    counts: dict[str, int] = defaultdict(int)
    by_code: dict[tuple[str, str], int] = defaultdict(int)
    for i in issues:
        counts[i['severity']] += 1
        by_code[i['severity'], i['code']] += 1
    lines = [f'# QA report: {kg.plant.name}', '', f'Generated {kg.generated_at} by {kg.generator}.', '', f"**{counts.get('error', 0)} errors, {counts.get('warning', 0)} warnings, {counts.get('info', 0)} info.**", '', 'Errors must be fixed in the page extraction files before the graph is trusted. Warnings are things to re-check on the drawing (the *Re-check* column names the tiles). Info items are for the record.', '', '| Severity | Code | Count |', '|---|---|---|']
    for (sev, code), c in sorted(by_code.items(), key=lambda kv: (sev_order.get(kv[0][0], 3), kv[0][1])):
        lines.append(f'| {sev} | `{code}` | {c} |')
    lines += ['', '## Details', '', '| Severity | Page | Code | Item | Message | Re-check |', '|---|---|---|---|---|---|']
    for i in issues:
        tiles = tiles_for_bbox(work_dir, i['page'], i.get('bbox')) if work_dir and i.get('page') else []
        msg = i['message'].replace('|', '\\|')
        lines.append(f"| {i['severity']} | {i.get('page', '')} | `{i['code']}` | {i.get('node', '')} | {msg} | {', '.join(tiles)} |")
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')

def _close(a: str, b: str) -> bool:
    """Letter codes close enough to be an OCR misread (same first letter, <=2 slips)."""
    if _edit1(a, b):
        return True
    return len(a) == len(b) and a[:1] == b[:1] and (sum((x != y for x, y in zip(a, b))) <= 2)

# ===== store.py =====
"""DuckDB storage and graph traversal.

The DuckDB file is a query layer over ``graph.json``: two tables (``nodes``,
``edges``), convenience views, and table macros for flow traversal, e.g.::

    SELECT * FROM downstream('660-TK-001');
    SELECT * FROM upstream('FV-0502');
    SELECT * FROM instruments WHERE variable = 'flow';
"""
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Optional
SCHEMA_SQL = '\nCREATE TABLE plant (\n    id VARCHAR PRIMARY KEY, name VARCHAR, source_file VARCHAR,\n    generated_at VARCHAR, generator VARCHAR, schema_version VARCHAR, stats JSON\n);\nCREATE TABLE nodes (\n    id VARCHAR PRIMARY KEY, type VARCHAR NOT NULL, label VARCHAR, tag VARCHAR,\n    kind VARCHAR, name VARCHAR, status VARCHAR, dexpi_class VARCHAR,\n    sheets VARCHAR[], confidence DOUBLE, attributes JSON, provenance JSON\n);\nCREATE TABLE edges (\n    id VARCHAR PRIMARY KEY, source VARCHAR NOT NULL, target VARCHAR NOT NULL,\n    type VARCHAR NOT NULL, confidence DOUBLE, derived BOOLEAN, sheet VARCHAR,\n    attributes JSON\n);\nCREATE TABLE issues (\n    severity VARCHAR, code VARCHAR, message VARCHAR, node VARCHAR, sheet VARCHAR, page INTEGER\n);\n'
FLOW_VIEW_SQL = "\nCREATE VIEW flow_edges AS\nSELECT source, target, sheet, attributes FROM edges\nWHERE type = 'FLOWS_TO' {pfd_filter};\n"
VIEWS_SQL = "\nCREATE VIEW equipment AS\nSELECT id, tag, kind, name, status, sheets, confidence FROM nodes WHERE type = 'Equipment';\n\nCREATE VIEW equipment_flow AS\nSELECT e.source AS from_id, s.label AS from_label, e.target AS to_id, t.label AS to_label,\n       e.attributes->>'via_lines' AS via_lines, e.attributes->>'via_items' AS via_items\nFROM edges e JOIN nodes s ON s.id = e.source JOIN nodes t ON t.id = e.target\nWHERE e.type = 'FEEDS' {feeds_filter};\n\nCREATE VIEW instruments AS\nSELECT n.id, n.tag, n.attributes->>'variable' AS variable, n.attributes->>'role' AS role,\n       n.attributes->>'location' AS location, n.name,\n       m.target AS measures_id, mt.label AS measures_label, mt.type AS measures_type,\n       l.target AS loop_id, n.sheets, n.confidence\nFROM nodes n\nLEFT JOIN edges m ON m.source = n.id AND m.type = 'MEASURES'\nLEFT JOIN nodes mt ON mt.id = m.target\nLEFT JOIN edges l ON l.source = n.id AND l.type = 'MEMBER_OF'\nWHERE n.type = 'Instrument';\n\nCREATE VIEW loops AS\nSELECT id, label AS loop, kind AS loop_type, attributes->>'variable' AS variable,\n       attributes->'sensors' AS sensors, attributes->'controllers' AS controllers,\n       attributes->'final_elements' AS final_elements,\n       attributes->>'description' AS description, sheets\nFROM nodes WHERE type = 'ControlLoop';\n\nCREATE VIEW signals AS\nSELECT e.source, e.target, e.attributes->>'signal_type' AS signal_type,\n       e.attributes->>'purpose' AS purpose, e.sheet\nFROM edges e WHERE e.type = 'SIGNAL_TO';\n\nCREATE MACRO downstream(start_id) AS TABLE\nWITH RECURSIVE walk(id) AS (\n    SELECT target FROM flow_edges WHERE source = start_id\n    UNION\n    SELECT e.target FROM flow_edges e JOIN walk w ON e.source = w.id\n)\nSELECT n.id, n.type, n.label, n.kind, n.name FROM walk JOIN nodes n ON n.id = walk.id;\n\nCREATE MACRO upstream(start_id) AS TABLE\nWITH RECURSIVE walk(id) AS (\n    SELECT source FROM flow_edges WHERE target = start_id\n    UNION\n    SELECT e.source FROM flow_edges e JOIN walk w ON e.target = w.id\n)\nSELECT n.id, n.type, n.label, n.kind, n.name FROM walk JOIN nodes n ON n.id = walk.id;\n"

def write_duckdb(kg: KnowledgeGraph, path: Path) -> None:
    import duckdb
    path = Path(path)
    if path.exists():
        path.unlink()
    con = duckdb.connect(str(path))
    try:
        con.execute(SCHEMA_SQL)
        con.execute('INSERT INTO plant VALUES (?, ?, ?, ?, ?, ?, ?)', [kg.plant.id, kg.plant.name, kg.plant.source_file, kg.generated_at, kg.generator, kg.schema_version, json.dumps(kg.stats)])
        con.executemany('INSERT INTO nodes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', [[n.id, n.type, n.label, n.tag, n.kind, n.name, n.status, n.dexpi_class, n.sheets, n.confidence, json.dumps(n.attributes), json.dumps([p.model_dump(exclude_none=True) for p in n.provenance])] for n in kg.nodes])
        con.executemany('INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?, ?)', [[e.id, e.source, e.target, e.type, e.confidence, e.derived, e.sheet, json.dumps(e.attributes)] for e in kg.edges])
        if kg.issues:
            con.executemany('INSERT INTO issues VALUES (?, ?, ?, ?, ?, ?)', [[i.get('severity'), i.get('code'), i.get('message'), i.get('node'), i.get('sheet'), i.get('page')] for i in kg.issues])
        pfd_filter = "AND coalesce(attributes->>'drawing_type', '') <> 'pfd'" if has_pid_sheets(kg) else ''
        con.execute(FLOW_VIEW_SQL.replace('{pfd_filter}', pfd_filter))
        con.execute(VIEWS_SQL.replace('{feeds_filter}', "AND coalesce(e.attributes->>'view', '') <> 'pfd'" if pfd_filter else ''))
    finally:
        con.close()

def has_pid_sheets(kg: KnowledgeGraph) -> bool:
    sheets = [n for n in kg.nodes if n.type == 'Sheet']
    return any((n.attributes.get('drawing_type', 'pid') != 'pfd' for n in sheets)) and any((n.attributes.get('drawing_type') == 'pfd' for n in sheets))

class Graph:
    """In-memory view of a knowledge graph for traversal queries."""

    def __init__(self, kg: KnowledgeGraph, include_pfd: bool=False):
        """``include_pfd``: when a plant has P&IDs, PFD-sheet flow is skipped in
        traversals by default because the P&IDs show the same flow in detail."""
        self.kg = kg
        self.nodes = {n.id: n for n in kg.nodes}
        self.out: dict[str, list] = defaultdict(list)
        self.inn: dict[str, list] = defaultdict(list)
        skip_pfd = not include_pfd and has_pid_sheets(kg)
        for e in kg.edges:
            if skip_pfd and e.attributes.get('drawing_type') == 'pfd':
                continue
            if skip_pfd and e.type == 'FEEDS' and (e.attributes.get('view') == 'pfd'):
                continue
            self.out[e.source].append(e)
            self.inn[e.target].append(e)
        self._by_tag = {}
        for n in kg.nodes:
            for key in {n.id, n.tag, n.label}:
                if key:
                    self._by_tag.setdefault(key.upper(), n.id)

    @classmethod
    def load(cls, path: Path, include_pfd: bool=False) -> 'Graph':
        path = Path(path)
        if path.suffix == '.duckdb':
            path = path.with_name('graph.json')
        return cls(KnowledgeGraph.model_validate_json(path.read_text(encoding='utf-8')), include_pfd)

    def find(self, ref: str) -> Optional[str]:
        if ref in self.nodes:
            return ref
        for key in (ref.upper(), normalize_tag(ref)):
            if key and key in self._by_tag:
                return self._by_tag[key]
        r = ref.upper()
        hits = [n.id for n in self.kg.nodes if n.id.upper().endswith('.' + r)]
        if len(hits) != 1:
            hits = [n.id for n in self.kg.nodes if n.name and n.name.upper() == r]
        return hits[0] if len(hits) == 1 else None

    def walk(self, start: str, direction: str='down', edge_types=('FLOWS_TO',), max_depth: Optional[int]=None) -> list[tuple[str, int]]:
        """Breadth-first traversal returning (node id, hops) in visiting order."""
        adj = self.out if direction == 'down' else self.inn
        seen = {start: 0}
        order: list[tuple[str, int]] = []
        q = deque([start])
        while q:
            cur = q.popleft()
            d = seen[cur]
            if max_depth is not None and d >= max_depth:
                continue
            for e in adj[cur]:
                if e.type not in edge_types:
                    continue
                nxt = e.target if direction == 'down' else e.source
                if nxt not in seen:
                    seen[nxt] = d + 1
                    order.append((nxt, d + 1))
                    q.append(nxt)
        return order

    def path(self, a: str, b: str, edge_types=('FLOWS_TO',)) -> Optional[list[str]]:
        prev: dict[str, Optional[str]] = {a: None}
        q = deque([a])
        while q:
            cur = q.popleft()
            if cur == b:
                out = []
                while cur is not None:
                    out.append(cur)
                    cur = prev[cur]
                return out[::-1]
            for e in self.out[cur]:
                if e.type in edge_types and e.target not in prev:
                    prev[e.target] = cur
                    q.append(e.target)
        return None

    def neighbors(self, nid: str) -> dict[str, list[dict[str, Any]]]:
        rel: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for e in self.out[nid]:
            rel[f'{e.type} ->'].append({'id': e.target, 'label': self.nodes[e.target].label, **({'attributes': e.attributes} if e.attributes else {})})
        for e in self.inn[nid]:
            rel[f'<- {e.type}'].append({'id': e.source, 'label': self.nodes[e.source].label, **({'attributes': e.attributes} if e.attributes else {})})
        return dict(rel)

# ===== summary.py =====
"""Compact Markdown summary of a knowledge graph, written for LLM context windows."""
from collections import defaultdict
from typing import Optional

def _esc(s: Optional[str]) -> str:
    return (s or '').replace('|', '\\|').replace('\n', ' ')

def _flow_order(g: Graph) -> list[str]:
    """Equipment/boundaries in reading order: sources first, then breadth-first along FEEDS."""
    feeds_in: dict[str, int] = defaultdict(int)
    terminals = [n.id for n in g.kg.nodes if n.type in ('Equipment', 'Boundary')]
    for e in g.kg.edges:
        if e.type == 'FEEDS':
            feeds_in[e.target] += 1
    starts = [t for t in terminals if feeds_in[t] == 0]
    starts.sort(key=lambda t: (g.nodes[t].type != 'Boundary', g.nodes[t].sheets[:1], t))
    order: list[str] = []
    seen: set[str] = set()
    for s in starts + terminals:
        if s in seen:
            continue
        queue = [s]
        while queue:
            cur = queue.pop(0)
            if cur in seen:
                continue
            seen.add(cur)
            order.append(cur)
            queue.extend((e.target for e in g.out[cur] if e.type == 'FEEDS'))
    return order

def write_summary(kg: KnowledgeGraph) -> str:
    g = Graph(kg)
    nodes = g.nodes
    sheets = [n for n in kg.nodes if n.type == 'Sheet']
    sheets.sort(key=lambda n: n.attributes.get('page', 0))
    st = kg.stats
    out: list[str] = []
    w = out.append
    w(f'# {kg.plant.name}: process knowledge graph summary')
    w('')
    w(f"Built from `{kg.plant.source_file or 'P&IDs'}` ({len(sheets)} sheets) by {kg.generator} on {kg.generated_at[:10]}. The graph has {st.get('nodes', 0)} nodes and {st.get('edges', 0)} edges; this summary covers equipment-level flow, instruments and control loops. Query `graph.duckdb` or `graph.json` for pipe-segment and valve detail.")
    w('')
    nbt = st.get('nodes_by_type', {})
    w('| Equipment | Instruments | Valves & fittings | Pipe segments | Control loops | Off-page links |')
    w('|---|---|---|---|---|---|')
    w(f"| {nbt.get('Equipment', 0)} | {nbt.get('Instrument', 0)} | {nbt.get('Component', 0)} | {nbt.get('PipeSegment', 0)} | {nbt.get('ControlLoop', 0)} | {nbt.get('OffPageConnector', 0)} |")
    w('')
    w('## Sheets')
    w('')
    w('| Page | Drawing | Title | Type |')
    w('|---|---|---|---|')
    for s in sheets:
        a = s.attributes
        w(f"| {a.get('page', '')} | {_esc(a.get('drawing_number'))} | {_esc(a.get('title'))} | {a.get('drawing_type', '')} |")
    w('')
    w('## Process flow (equipment to equipment)')
    w('')
    w('Each line reads *upstream → downstream*, with the pipe lines and in-line items between them. Pipes, valves and instruments are collapsed; use `kg_query.py path` for the full route.')
    w('')
    drains: dict[str, set[str]] = defaultdict(set)
    for nid in _flow_order(g):
        feeds = [e for e in g.out[nid] if e.type == 'FEEDS']
        for e in [e for e in feeds if _is_drain(nodes[e.target])]:
            drains[nodes[e.target].label].add(nodes[nid].label)
        feeds = [e for e in feeds if not _is_drain(nodes[e.target])]
        if not feeds:
            continue
        n = nodes[nid]
        head = f'**{n.label}**' + (f' ({_esc(n.name)})' if n.name and n.name != n.label else '')
        for e in feeds:
            t = nodes[e.target]
            via = []
            if e.attributes.get('via_lines'):
                via.append('lines ' + ', '.join(e.attributes['via_lines']))
            if e.attributes.get('via_items'):
                via.append('through ' + ', '.join(e.attributes['via_items']))
            if e.attributes.get('off_page'):
                via.append('crosses sheets')
            tname = f' ({_esc(t.name)})' if t.name and t.name != t.label else ''
            w(f'- {head} → **{t.label}**{tname}' + (f": {'; '.join(via)}" if via else ''))
    if drains:
        w('')
        w('Drains, vents and overflows (not process flow):')
        for d, srcs in sorted(drains.items()):
            w(f"- {d} ← {', '.join(sorted(srcs))}")
    w('')
    w('## Equipment')
    w('')
    w('| Tag | Kind | Description | Fed by | Feeds | Status | Sheets |')
    w('|---|---|---|---|---|---|---|')
    for n in sorted((n for n in kg.nodes if n.type == 'Equipment'), key=lambda n: n.label):
        ups = sorted({nodes[e.source].label for e in g.inn[n.id] if e.type == 'FEEDS'})
        downs = sorted({nodes[e.target].label for e in g.out[n.id] if e.type == 'FEEDS'})
        w(f"| {n.label} | {n.kind or ''} | {_esc(n.name)} | {', '.join(ups)} | {', '.join(downs)} | {n.status or ''} | {', '.join(_sheet_labels(n.sheets, nodes))} |")
    w('')
    w('## Instruments')
    w('')
    w('Location is where the instrument senses the process. Pipe locations read `line (upstream item -> downstream item)`.')
    w('')
    w('| Tag | Variable | Function | Mounted | Senses | Loop |')
    w('|---|---|---|---|---|---|')
    for n in sorted((n for n in kg.nodes if n.type == 'Instrument'), key=lambda n: n.label):
        a = n.attributes
        senses = sensed_points(n.id, nodes, kg.edges)
        loops = [nodes[e.target].label for e in g.out[n.id] if e.type == 'MEMBER_OF']
        w(f"| {n.label} | {a.get('variable', '')} | {a.get('role', '')} | {a.get('location', '')} | {_esc('; '.join(senses))} | {', '.join(loops)} |")
    w('')
    loops = [n for n in kg.nodes if n.type == 'ControlLoop']
    w('## Control loops')
    w('')
    if not loops:
        w('No control loops were identified.')
    else:
        w('| Loop | Type | Sensor(s) | Controller(s) | Final element(s) | Description |')
        w('|---|---|---|---|---|---|')
        lab = lambda ids: ', '.join((nodes[i].label for i in ids if i in nodes))
        for n in sorted(loops, key=lambda n: n.label):
            a = n.attributes
            w(f"| {n.label} | {n.kind} | {lab(a.get('sensors', []))} | {lab(a.get('controllers', []))} | {lab(a.get('final_elements', []))} | {_esc(a.get('description'))} |")
    w('')
    opcs = [n for n in kg.nodes if n.type == 'OffPageConnector']
    if opcs:
        w('## Off-page connections')
        w('')
        w('| Sheet | Connector | Direction | Other drawing | Linked to |')
        w('|---|---|---|---|---|')
        for n in sorted(opcs, key=lambda n: n.id):
            a = n.attributes
            link = a.get('linked_to') or a.get('linked_from') or a.get('linked_item') or 'unmatched'
            if link in nodes:
                link = f"{nodes[link].label} ({', '.join(_sheet_labels(nodes[link].sheets, nodes))})"
            w(f"| {', '.join(_sheet_labels(n.sheets, nodes))} | {_esc(n.label)} | {a.get('direction', '')} | {_esc(a.get('other_drawing'))} | {_esc(link)} |")
        w('')
    sev = st.get('issues_by_severity', {})
    w('## Data quality')
    w('')
    w(f"{sev.get('error', 0)} errors, {sev.get('warning', 0)} warnings and {sev.get('info', 0)} informational items; see `qa_report.md`. Every node carries `confidence` and the sheet region it was read from (`provenance`). This graph was machine-extracted from drawings and must be verified by a qualified engineer before use in design, operations or safety work.")
    return '\n'.join(out) + '\n'
_DRAIN_WORDS = ('DRAIN', 'VENT', 'OVERFLOW', 'SUMP')

def _is_drain(n) -> bool:
    return n.type == 'Boundary' and any((w in (n.label or '').upper() for w in _DRAIN_WORDS[:3]))

def _sheet_labels(sheet_ids: list[str], nodes) -> list[str]:
    return [nodes[s].label if s in nodes else s for s in sheet_ids]

# ===== pdf.py =====
"""PDF inspection and rendering (pypdfium2: Apache-2.0/BSD, no system dependencies)."""
import math
from dataclasses import asdict, dataclass, field
from typing import Optional
import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c
ROUTES = {'vector_text': 'Vector drawing with a text layer: render from vectors, take exact text and positions from the text layer as hints, then read visually.', 'vector_outlined': 'Vector drawing whose text was converted to outlines (no text layer): render from vectors at high resolution, OCR the render for hints, then read visually.', 'raster': "Scanned image: render at the scan's native resolution, upscale and enhance contrast, OCR for hints, then read visually.", 'raster_with_text': 'Scanned image with an OCR text layer: as raster, and use the existing text layer as (untrusted) hints.', 'hybrid': 'Mix of vector content and large images: render from vectors at high resolution and use both text layer and OCR hints.', 'blank': 'No meaningful content.'}
MIN_TEXT_CHARS = 50
MIN_VECTOR_PATHS = 200
BIG_IMAGE_COVERAGE = 0.5

@dataclass
class PageProbe:
    page: int
    width_pt: float
    height_pt: float
    pdf_rotation: int
    text_chars: int
    path_objects: int
    text_objects: int
    image_objects: int
    max_image_coverage: float
    image_px: Optional[list[int]]
    effective_image_dpi: Optional[float]
    page_class: str
    route: str = ''
    rotation: Optional[int] = None
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

def probe_pdf(path: str) -> list[PageProbe]:
    pdf = pdfium.PdfDocument(path)
    try:
        return [probe_page(pdf, i) for i in range(len(pdf))]
    finally:
        pdf.close()

def probe_page(pdf: 'pdfium.PdfDocument', index: int) -> PageProbe:
    page = pdf[index]
    w, h = page.get_size()
    area = max(w * h, 1.0)
    tp = page.get_textpage()
    text = tp.get_text_range() or ''
    chars = sum((1 for ch in text if not ch.isspace()))
    counts = {pdfium_c.FPDF_PAGEOBJ_PATH: 0, pdfium_c.FPDF_PAGEOBJ_TEXT: 0, pdfium_c.FPDF_PAGEOBJ_IMAGE: 0}
    best_cov, best_px, best_dpi = (0.0, None, None)
    for obj in page.get_objects(max_depth=8):
        if obj.type in counts:
            counts[obj.type] += 1
        if obj.type == pdfium_c.FPDF_PAGEOBJ_IMAGE:
            l, b, r, t = obj.get_bounds()
            cov = max(0.0, (r - l) * (t - b)) / area
            if cov > best_cov:
                best_cov = cov
                try:
                    px = list(obj.get_px_size())
                    best_px = px
                    best_dpi = round(72.0 * max(px) / max(r - l, t - b, 1e-06), 1)
                except Exception:
                    best_px, best_dpi = (None, None)
    paths = counts[pdfium_c.FPDF_PAGEOBJ_PATH]
    has_text = chars >= MIN_TEXT_CHARS
    has_vec = paths >= MIN_VECTOR_PATHS
    big_img = best_cov >= BIG_IMAGE_COVERAGE
    if big_img and (not has_vec):
        cls = 'raster_with_text' if has_text else 'raster'
    elif big_img and has_vec:
        cls = 'hybrid'
    elif has_text:
        cls = 'vector_text'
    elif has_vec:
        cls = 'vector_outlined'
    elif paths or counts[pdfium_c.FPDF_PAGEOBJ_IMAGE]:
        cls = 'vector_outlined' if paths else 'raster'
    else:
        cls = 'blank'
    probe = PageProbe(page=index + 1, width_pt=round(w, 1), height_pt=round(h, 1), pdf_rotation=page.get_rotation(), text_chars=chars, path_objects=paths, text_objects=counts[pdfium_c.FPDF_PAGEOBJ_TEXT], image_objects=counts[pdfium_c.FPDF_PAGEOBJ_IMAGE], max_image_coverage=round(best_cov, 3), image_px=best_px, effective_image_dpi=best_dpi, page_class=cls, route=ROUTES[cls])
    if cls.startswith('raster') and best_dpi and (best_dpi < 200):
        probe.notes.append(f"low scan resolution (~{best_dpi:.0f} dpi): small text may be illegible; record unreadable items in 'unreadable'")
    if max(w, h) < 1000:
        probe.notes.append('page is smaller than a typical drawing sheet; the drawing was probably reduced, so render at high resolution')
    return probe

def render_page(pdf_path: str, page_no: int, page_class: str, rotation: int=0, vector_long_edge: int=5000, raster_long_edge: int=4000, max_upscale: float=2.5):
    """Render a page to a PIL image following the route for its class."""
    from PIL import Image, ImageOps
    pdf = pdfium.PdfDocument(pdf_path)
    try:
        page = pdf[page_no - 1]
        w, h = page.get_size()
        if page_class.startswith('raster'):
            probe = probe_page(pdf, page_no - 1)
            native = (probe.effective_image_dpi or 200) / 72.0
            img = page.render(scale=native, rotation=rotation, grayscale=True).to_pil()
            long_edge = max(img.size)
            factor = min(max_upscale, max(1.0, raster_long_edge / long_edge))
            if factor > 1.0:
                img = img.resize((round(img.width * factor), round(img.height * factor)), Image.LANCZOS)
            img = ImageOps.autocontrast(img.convert('L'), cutoff=0.5)
            return img
        scale = vector_long_edge / max(w, h)
        return page.render(scale=scale, rotation=rotation).to_pil().convert('RGB')
    finally:
        pdf.close()

def tile_grid(width: int, height: int, tile: int=1400, overlap: int=200) -> list[dict]:
    """Evenly spaced overlapping tiles covering the image."""

    def spans(total: int) -> list[tuple[int, int]]:
        if total <= tile:
            return [(0, total)]
        n = math.ceil((total - overlap) / (tile - overlap))
        step = (total - tile) / (n - 1)
        return [(round(i * step), round(i * step) + tile) for i in range(n)]
    tiles = []
    for r, (y0, y1) in enumerate(spans(height), 1):
        for c, (x0, x1) in enumerate(spans(width), 1):
            tiles.append({'name': f'r{r}c{c}', 'row': r, 'col': c, 'px': [x0, y0, x1, y1], 'norm': [round(x0 / width, 4), round(y0 / height, 4), round(x1 / width, 4), round(y1 / height, 4)]})
    return tiles

def ink_fraction(img, threshold: int=200) -> float:
    """Fraction of pixels darker than ``threshold``, ignoring frame lines.

    Rows and columns that are dark across most of the tile (the drawing
    border, title-block rules) are not content, so they are excluded; a tile
    holding only a border line then counts as blank.
    """
    g = img.convert('L')
    try:
        import numpy as np
    except ImportError:
        hist = g.histogram()
        return sum(hist[:threshold]) / max(1, g.width * g.height)
    dark = np.asarray(g) < threshold
    rows = dark.mean(axis=1) > 0.6
    cols = dark.mean(axis=0) > 0.6
    dark[rows, :] = False
    dark[:, cols] = False
    return float(dark.mean())

def rotate_norm_bbox(b: list[float], rotation: int) -> list[float]:
    """Map a normalized bbox on the unrotated page onto the page rotated clockwise."""
    x0, y0, x1, y1 = b
    pts = [(x0, y0), (x1, y1)]
    if rotation == 90:
        pts = [(1 - y, x) for x, y in pts]
    elif rotation == 180:
        pts = [(1 - x, 1 - y) for x, y in pts]
    elif rotation == 270:
        pts = [(y, 1 - x) for x, y in pts]
    (a, b2), (c, d) = pts
    return [round(min(a, c), 4), round(min(b2, d), 4), round(max(a, c), 4), round(max(b2, d), 4)]

def text_runs(pdf_path: str, page_no: int, rotation: int=0) -> list[dict]:
    """Text-layer runs with normalized bboxes on the (rotated) page."""
    pdf = pdfium.PdfDocument(pdf_path)
    try:
        page = pdf[page_no - 1]
        w, h = page.get_size()
        tp = page.get_textpage()
        runs = []
        for i in range(tp.count_rects()):
            l, b, r, t = tp.get_rect(i)
            txt = (tp.get_text_bounded(l, b, r, t) or '').strip()
            if not txt:
                continue
            norm = [l / w, 1 - t / h, r / w, 1 - b / h]
            runs.append({'text': txt, 'bbox': rotate_norm_bbox(norm, rotation), 'conf': 1.0})
        return runs
    finally:
        pdf.close()

# ===== dexpi/writer.py =====
"""A small object model for DEXPI instances and its deterministic XML writer."""
import re
from dataclasses import dataclass
from typing import Optional, Union
_ILLEGAL_XML = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]')
CORE_URI = 'https://data.dexpi.org/models/2.0.1/Core.xml'
PLANT_URI = 'https://data.dexpi.org/models/2.0.1/Plant.xml'

@dataclass(frozen=True)
class DateTime:
    value: str

@dataclass(frozen=True)
class EnumValue:
    ref: str

@dataclass(frozen=True)
class MultiLang:
    """Free text. The drawing language is not extracted, so it is written as Undefined."""
    value: str
Value = Union[str, DateTime, EnumValue, MultiLang]

class Obj:

    def __init__(self, type_: str, id_: Optional[str]=None):
        self.type = type_
        self.id = id_
        self.parent: Optional['Obj'] = None
        self.data: dict[str, Value] = {}
        self.components: dict[str, list['Obj']] = {}
        self.references: dict[str, list['Obj']] = {}

    def set(self, prop: str, value: Optional[Value]) -> 'Obj':
        if value not in (None, ''):
            self.data[prop] = value
        return self

    def add(self, prop: str, child: 'Obj') -> 'Obj':
        child.parent = self
        self.components.setdefault(prop, []).append(child)
        return child

    def ref(self, prop: str, target: 'Obj') -> 'Obj':
        targets = self.references.setdefault(prop, [])
        if target not in targets:
            targets.append(target)
        return self

def _clean__dexpi_writer(text: str) -> str:
    return _ILLEGAL_XML.sub(' ', str(text))

def _write_value(etree, parent, value: Value) -> None:
    if isinstance(value, DateTime):
        etree.SubElement(parent, 'DateTime').text = value.value
    elif isinstance(value, EnumValue):
        etree.SubElement(parent, 'DataReference', data=value.ref)
    elif isinstance(value, MultiLang):
        multi = etree.SubElement(parent, 'AggregatedDataValue', type='Core/DataTypes.MultiLanguageString')
        strings = etree.SubElement(multi, 'Data', property='SingleLanguageStrings')
        single = etree.SubElement(strings, 'AggregatedDataValue', type='Core/DataTypes.SingleLanguageString')
        etree.SubElement(etree.SubElement(single, 'Data', property='Language'), 'Undefined')
        etree.SubElement(etree.SubElement(single, 'Data', property='Value'), 'String').text = _clean__dexpi_writer(value.value)
    else:
        etree.SubElement(parent, 'String').text = _clean__dexpi_writer(value)

def _write_object(etree, parent, obj: Obj) -> None:
    attrs = {'type': obj.type}
    if obj.id:
        attrs['id'] = obj.id
    el = etree.SubElement(parent, 'Object', attrs)
    rows = [(p, 0) for p in obj.components] + [(p, 1) for p in obj.data] + [(p, 2) for p in obj.references]
    for prop, kind in sorted(rows):
        if kind == 0:
            node = etree.SubElement(el, 'Components', property=prop)
            for child in obj.components[prop]:
                _write_object(etree, node, child)
        elif kind == 1:
            _write_value(etree, etree.SubElement(el, 'Data', property=prop), obj.data[prop])
        else:
            objects = ' '.join((f'#{t.id}' for t in obj.references[prop]))
            etree.SubElement(el, 'References', objects=objects, property=prop)

def to_xml(root_obj: Obj, model_name: str, model_uri: str, local_classes: dict[str, str]) -> bytes:
    from lxml import etree
    model = etree.Element('Model', name=model_name, uri=model_uri)
    etree.SubElement(model, 'Import', prefix='Core', source=CORE_URI)
    etree.SubElement(model, 'Import', prefix='Plant', source=PLANT_URI)
    for name, super_type in sorted(local_classes.items()):
        etree.SubElement(model, 'ConcreteClass', name=name, superTypes=super_type)
    _write_object(etree, model, root_obj)
    etree.indent(model, space='  ')
    return etree.tostring(model, xml_declaration=True, encoding='UTF-8', pretty_print=True)

# ===== dexpi/metamodel.py =====
"""Read the vendored DEXPI 2.0.1 model files into a queryable metamodel.

The XSD only checks the shape of a DEXPI file. Which classes exist, which
properties they have and how many values each may hold is defined by
``Core.xml`` and ``Plant.xml``. The exporter and validator both use this module
so they cannot disagree about the standard.
"""
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
MODEL_DIR = Path(PIDKG_ROOT) / 'references' / 'dexpi' / '2.0.1'
XSD_PATH = MODEL_DIR / 'DEXPI_XML_Schema.xsd'
MODEL_URIS = {'https://data.dexpi.org/models/2.0.1/Core.xml': 'Core', 'https://data.dexpi.org/models/2.0.1/Plant.xml': 'Plant'}
LOCAL = '$local'

@dataclass
class Prop:
    name: str
    kind: str
    lower: int
    upper: Optional[int]
    types: list[str] = field(default_factory=list)

@dataclass
class ClassDef:
    qname: str
    abstract: bool
    supers: list[str]
    props: dict[str, Prop] = field(default_factory=dict)

def qualify(ref: str, model: str, prefixes: dict[str, str]) -> str:
    """Turn ``/Piping.Pipe`` or ``Core/X`` into a model-qualified name."""
    if ref.startswith('/'):
        return f'{model}{ref}'
    prefix, _, rest = ref.partition('/')
    return f'{prefixes.get(prefix, prefix)}/{rest}'

def _data_types(elem, model: str, prefixes: dict[str, str]) -> list[str]:
    out: list[str] = []
    for child in elem:
        if child.tag == 'DataTypeReference':
            out.append(qualify(child.get('type'), model, prefixes))
        elif child.tag == 'UnionDataType':
            out.extend(_data_types(child, model, prefixes))
        elif child.tag == 'BoundDataType':
            ref = child.find('DataTypeReference')
            if ref is not None:
                out.append(qualify(ref.get('type'), model, prefixes))
    return out

def _props(elem, model: str, prefixes: dict[str, str]) -> dict[str, Prop]:
    props: dict[str, Prop] = {}
    kinds = {'CompositionProperty': 'composition', 'ReferenceProperty': 'reference', 'DataProperty': 'data'}
    for child in elem:
        kind = kinds.get(child.tag)
        if not kind:
            continue
        upper = child.get('upper')
        if kind == 'data':
            types = _data_types(child, model, prefixes)
        else:
            types = [qualify(c.get('type'), model, prefixes) for c in child.findall('ClassReference')]
        props[child.get('name')] = Prop(child.get('name'), kind, int(child.get('lower', '0')), int(upper) if upper is not None else None, types)
    return props

class Metamodel:

    def __init__(self, model_dir: Path=MODEL_DIR):
        self.classes: dict[str, ClassDef] = {}
        self.aggregates: dict[str, ClassDef] = {}
        self.enums: dict[str, set[str]] = {}
        self.data_supers: dict[str, list[str]] = {}
        self.parameters: set[str] = set()
        self._all_props: dict[str, dict[str, Prop]] = {}
        for name in ('Core', 'Plant'):
            root = ET.parse(model_dir / f'{name}.xml').getroot()
            prefixes = {i.get('prefix'): MODEL_URIS.get(i.get('source'), i.get('prefix')) for i in root.findall('Import')}
            self._walk(root, '', name, prefixes)
        self._by_simple: dict[str, list[str]] = {}
        for q in self.classes:
            self._by_simple.setdefault(q.rsplit('/', 1)[-1].rsplit('.', 1)[-1], []).append(q)

    def _walk(self, elem, path: str, model: str, prefixes: dict[str, str]) -> None:
        for c in elem:
            name = c.get('name')
            q = f"{model}/{(path + '.' if path else '')}{name}"
            if c.tag == 'Package':
                self._walk(c, f'{path}.{name}' if path else name, model, prefixes)
            elif c.tag in ('ConcreteClass', 'AbstractClass'):
                self.add_class(q, c.tag == 'AbstractClass', [qualify(s, model, prefixes) for s in (c.get('superTypes') or '').split()], _props(c, model, prefixes))
            elif c.tag == 'AggregatedDataType':
                self.aggregates[q] = ClassDef(q, False, [], _props(c, model, prefixes))
                for p in c.findall('DataTypeParameter'):
                    self.parameters.add(f"{q}.{p.get('name')}")
            elif c.tag == 'Enumeration':
                self.enums[q] = {l.get('name') for l in c.findall('EnumerationLiteral')}
                self.data_supers[q] = [qualify(s, model, prefixes) for s in (c.get('superTypes') or '').split()]
            elif c.tag == 'AbstractDataType':
                self.data_supers[q] = [qualify(s, model, prefixes) for s in (c.get('superTypes') or '').split()]

    def add_class(self, qname: str, abstract: bool, supers: list[str], props: Optional[dict]=None) -> None:
        self.classes[qname] = ClassDef(qname, abstract, supers, props or {})
        self._all_props.clear()

    def resolve(self, simple: str) -> str:
        """The unique qualified Plant class for a simple class name."""
        hits = [q for q in self._by_simple.get(simple, []) if q.startswith('Plant/')]
        if len(hits) != 1:
            raise KeyError(f"DEXPI class '{simple}' does not resolve to exactly one Plant class")
        return hits[0]

    def ancestors(self, qname: str) -> set[str]:
        seen: set[str] = set()
        stack = [qname]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            if cur in self.classes:
                stack.extend(self.classes[cur].supers)
        return seen

    def is_a(self, qname: str, target: str) -> bool:
        return target in self.ancestors(qname)

    def props(self, qname: str) -> dict[str, Prop]:
        if qname not in self._all_props:
            merged: dict[str, Prop] = {}
            for a in self.ancestors(qname):
                if a in self.classes:
                    merged.update(self.classes[a].props)
            self._all_props[qname] = merged
        return self._all_props[qname]

    def data_is_a(self, qname: str, target: str) -> bool:
        seen: set[str] = set()
        stack = [qname]
        while stack:
            cur = stack.pop()
            if cur == target:
                return True
            if cur not in seen:
                seen.add(cur)
                stack.extend(self.data_supers.get(cur, []))
        return False

# ===== dexpi/validate.py =====
"""Two-layer validation of a DEXPI 2.0.1 XML document.

1. The official XSD checks document structure.
2. The metamodel check uses ``Core.xml`` and ``Plant.xml`` to verify classes,
   properties, multiplicities, value types, enumeration literals and references.
"""
from dataclasses import dataclass, field
from lxml import etree
_VALUE_TYPES = {'String': {'Builtin/String', 'Builtin/AnyURI'}, 'Double': {'Builtin/Double'}, 'Integer': {'Builtin/Integer', 'Builtin/UnsignedByte'}, 'Boolean': {'Builtin/Boolean'}, 'DateTime': {'Builtin/DateTime'}, 'Undefined': {'Builtin/Undefined'}}
_MAX_ERRORS = 200

@dataclass
class ValidationResult:
    xsd_errors: list[str] = field(default_factory=list)
    model_errors: list[str] = field(default_factory=list)
    objects: int = 0

    @property
    def ok(self) -> bool:
        return not self.xsd_errors and (not self.model_errors)

def _elements(node):
    return [c for c in node if isinstance(c.tag, str)]

class _Checker:

    def __init__(self, root, mm: Metamodel):
        self.mm = mm
        self.errors: list[str] = []
        self.prefixes: dict[str, str] = {}
        for imp in root.findall('Import'):
            model = MODEL_URIS.get(imp.get('source'))
            if model is None:
                self.err(f"import '{imp.get('prefix')}' has unknown source {imp.get('source')}")
            else:
                self.prefixes[imp.get('prefix')] = model
        for c in _elements(root):
            if c.tag in ('ConcreteClass', 'AbstractClass'):
                supers = [qualify(s, LOCAL, self.prefixes) for s in (c.get('superTypes') or '').split()]
                for s in supers:
                    if s not in mm.classes:
                        self.err(f"local class {c.get('name')}: unknown supertype {s}")
                mm.add_class(f"{LOCAL}/{c.get('name')}", c.tag == 'AbstractClass', supers)
        self.objects = list(root.iter('Object'))
        self.by_id: dict[str, object] = {}
        for o in self.objects:
            oid = o.get('id')
            if oid is None:
                continue
            if oid in self.by_id:
                self.err(f"duplicate object id '{oid}'")
            self.by_id[oid] = o

    def err(self, message: str) -> None:
        if len(self.errors) < _MAX_ERRORS:
            self.errors.append(message)

    def q(self, ref: str) -> str:
        return qualify(ref, LOCAL, self.prefixes)

    def where(self, obj) -> str:
        return f"{obj.get('type')}#{obj.get('id') or '?'} (line {obj.sourceline})"

    def run(self) -> None:
        for o in self.objects:
            self.check_object(o)

    def check_object(self, obj) -> None:
        q = self.q(obj.get('type'))
        cls = self.mm.classes.get(q)
        if cls is None:
            self.err(f'{self.where(obj)}: class does not exist')
            return
        if cls.abstract:
            self.err(f'{self.where(obj)}: class is abstract')
        props = self.mm.props(q)
        counts: dict[str, int] = {}
        for child in _elements(obj):
            name = child.get('property')
            prop = props.get(name)
            if prop is None:
                self.err(f"{self.where(obj)}: class has no property '{name}'")
                continue
            expected = {'Components': 'composition', 'References': 'reference', 'Data': 'data'}[child.tag]
            if prop.kind != expected:
                self.err(f"{self.where(obj)}: '{name}' is a {prop.kind} property, written as {child.tag}")
                continue
            if child.tag == 'Components':
                counts[name] = counts.get(name, 0) + self.check_components(obj, child, prop)
            elif child.tag == 'References':
                counts[name] = counts.get(name, 0) + self.check_references(obj, child, prop)
            else:
                values = _elements(child)
                counts[name] = counts.get(name, 0) + len(values)
                for v in values:
                    self.check_value(v, prop, self.where(obj))
        self.check_counts(props, counts, self.where(obj))

    def check_counts(self, props, counts, where: str) -> None:
        for name, prop in props.items():
            n = counts.get(name, 0)
            if n < prop.lower:
                self.err(f"{where}: '{name}' needs at least {prop.lower} value(s), found {n}")
            if prop.upper is not None and n > prop.upper:
                self.err(f"{where}: '{name}' allows at most {prop.upper} value(s), found {n}")

    def check_target(self, obj, name: str, target, prop) -> None:
        tq = self.q(target.get('type'))
        if not any((self.mm.is_a(tq, t) for t in prop.types)):
            self.err(f"{self.where(obj)}: '{name}' cannot hold a {target.get('type')}")

    def check_components(self, obj, node, prop) -> int:
        children = _elements(node)
        for c in children:
            if c.tag == 'Object':
                self.check_target(obj, prop.name, c, prop)
            else:
                self.check_id_ref(obj, prop, c.get('object'))
        return len(children)

    def check_id_ref(self, obj, prop, ref: str) -> None:
        target = self.by_id.get((ref or '').lstrip('#'))
        if target is None:
            self.err(f"{self.where(obj)}: '{prop.name}' points to missing object '{ref}'")
        else:
            self.check_target(obj, prop.name, target, prop)

    def check_references(self, obj, node, prop) -> int:
        refs = node.get('objects').split()
        for ref in refs:
            self.check_id_ref(obj, prop, ref)
        return len(refs)

    def check_value(self, value, prop, where: str) -> None:
        allowed = prop.types
        if any((t in self.mm.parameters for t in allowed)):
            return
        if value.tag in _VALUE_TYPES:
            if not _VALUE_TYPES[value.tag] & set(allowed):
                self.err(f"{where}: '{prop.name}' cannot hold a {value.tag} value")
        elif value.tag == 'DataReference':
            enum, _, literal = self.q(value.get('data')).rpartition('.')
            if enum not in self.mm.enums or literal not in self.mm.enums[enum]:
                self.err(f"{where}: '{prop.name}' has unknown enumeration value {value.get('data')}")
            elif not any((self.mm.data_is_a(enum, t) for t in allowed)):
                self.err(f"{where}: '{prop.name}' cannot hold {value.get('data')}")
        elif value.tag == 'AggregatedDataValue':
            q = self.q(value.get('type'))
            agg = self.mm.aggregates.get(q)
            if agg is None or q not in allowed:
                self.err(f"{where}: '{prop.name}' cannot hold aggregated type {value.get('type')}")
                return
            counts: dict[str, int] = {}
            for d in _elements(value):
                sub = agg.props.get(d.get('property'))
                if sub is None:
                    self.err(f"{where}: {value.get('type')} has no field '{d.get('property')}'")
                    continue
                values = _elements(d)
                counts[sub.name] = counts.get(sub.name, 0) + len(values)
                for v in values:
                    self.check_value(v, sub, where)
            self.check_counts(agg.props, counts, f"{where} {value.get('type')}")

def validate_bytes(xml: bytes, mm: Metamodel | None=None) -> ValidationResult:
    result = ValidationResult()
    try:
        root = etree.fromstring(xml)
    except etree.XMLSyntaxError as e:
        result.xsd_errors.append(f'not well-formed XML: {e}')
        return result
    schema = etree.XMLSchema(etree.parse(str(XSD_PATH)))
    if not schema.validate(root):
        result.xsd_errors = [f'line {e.line}: {e.message}' for e in list(schema.error_log)[:_MAX_ERRORS]]
    checker = _Checker(root, Metamodel() if mm is None else mm)
    checker.run()
    result.model_errors = checker.errors
    result.objects = len(checker.objects)
    return result

# ===== dexpi/mapping.py =====
"""Map a knowledge graph onto the DEXPI 2.0.1 plant model.

Classes are chosen from each node's ``kind``, not its stored ``dexpi_class``,
so a ``graph.json`` written by an older version exports correctly.

Every graph node and edge receives exactly one outcome:

* ``mapped``: has a direct DEXPI counterpart
* ``transformed``: represented, but in a different structure
* ``derived_omitted``: not written because it follows from what is written
* ``unrepresented``: DEXPI output does not carry it; listed in the report

DEXPI objects the drawing did not state (nozzles, tees, couplings) are counted
as synthesized and reported, so nobody mistakes them for extracted facts.
"""
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Optional
MAPPED, TRANSFORMED, OMITTED, UNREPRESENTED = ('mapped', 'transformed', 'derived_omitted', 'unrepresented')
OUTCOMES = (MAPPED, TRANSFORMED, OMITTED, UNREPRESENTED)
LOCAL_CLASSES = {UNCLASSIFIED_EQUIPMENT: 'Plant/ProcessEquipment.ProcessEquipment', UNCLASSIFIED_COMPONENT: 'Plant/Piping.PipingComponent'}
_LOCATION = {'field': 'Field', 'local_panel': 'ControlPanel', 'behind_panel': 'ControlPanel', 'main_panel': 'CentralLocation', 'dcs': 'CentralLocation', 'plc': 'CentralLocation', 'scada': 'CentralLocation', 'sis': 'CentralLocation', 'computer': 'CentralLocation'}
_SIGNAL = {'electrical': 'ElectricalSignalConveying', 'pneumatic': 'PneumaticSignalConveying', 'hydraulic': 'HydraulicSignalConveying', 'capillary': 'CapillarySignalConveying'}
_FAIL = {'FO': 'FailOpen', 'FC': 'FailClose', 'FL': 'FailRetainPosition'}

@dataclass
class MappingResult:
    root: Obj
    model_name: str
    model_uri: str
    local_classes: dict[str, str]
    node_outcomes: dict[str, str]
    edge_outcomes: dict[str, str]
    synthesized: Counter
    warnings: dict[str, list[str]] = field(default_factory=dict)

class Mapper:

    def __init__(self, kg: KnowledgeGraph, mm: Metamodel):
        self.kg, self.mm = (kg, mm)
        self.nodes: dict[str, Node] = {n.id: n for n in kg.nodes}
        self.node_outcomes: dict[str, str] = {}
        self.edge_outcomes: dict[str, str] = {}
        self.synthesized: Counter = Counter()
        self.warnings: dict[str, list[str]] = defaultdict(list)
        self.local_used: dict[str, str] = {}
        self._ids: set[str] = set()
        self.objs: dict[str, Obj] = {}
        self.run_segments: dict[str, Obj] = {}
        self.systems: dict[str, Obj] = {}
        self.pif: dict[str, Obj] = {}
        self.psgf: dict[str, list[Obj]] = defaultdict(list)
        self.actuating: dict[str, Obj] = {}
        self.electrical: dict[str, Obj] = {}
        self.instrument_nozzles: dict[str, Obj] = {}
        self.root = Obj('Core/EngineeringModel')
        self.plant = Obj('Plant/PlantModel', self.new_id('PlantModel'))

    def new_id(self, prefix: str, base: str='') -> str:
        slug = re.sub('[^A-Za-z0-9_]+', '_', f'{prefix}_{base}' if base else prefix).strip('_')
        candidate, n = (slug, 1)
        while candidate in self._ids:
            n += 1
            candidate = f'{slug}_{n}'
        self._ids.add(candidate)
        return candidate

    def obj(self, simple: str, base: str='') -> Obj:
        if simple in LOCAL_CLASSES:
            self.local_used[simple] = LOCAL_CLASSES[simple]
            return Obj(f'/{simple}', self.new_id(simple, base))
        return Obj(self.mm.resolve(simple), self.new_id(simple, base))

    def warn(self, code: str, item: str) -> None:
        if item not in self.warnings[code]:
            self.warnings[code].append(item)

    def is_pipe(self, nid: str) -> bool:
        return self.nodes[nid].type == 'PipeSegment'

    def is_inline(self, n: Node) -> bool:
        return n.type == 'Instrument' and bool(n.attributes.get('inline'))

    def type_of(self, obj: Obj) -> str:
        return f'{LOCAL}{obj.type}' if obj.type.startswith('/') else obj.type

    def run(self) -> MappingResult:
        kg = self.kg
        self.root.set('ExportDateTime', DateTime(kg.generated_at))
        self.root.set('OriginatingSystemName', 'pid-to-kg')
        self.root.set('OriginatingSystemVendorName', 'pid-to-kg')
        self.root.set('OriginatingSystemVersion', __version__)
        self.root.add('ConceptualModel', self.plant)
        for n in kg.nodes:
            if n.type == 'Plant':
                self.node_outcomes[n.id] = MAPPED
            elif n.type == 'Sheet':
                self.node_outcomes[n.id] = UNREPRESENTED
                self.warn('sheet_not_represented', n.label)
                if n.attributes.get('drawing_type') == 'pfd':
                    self.warn('pfd_sheet_included', n.label)
            if n.status in ('future', 'demolish'):
                self.warn('status_not_represented', f'{n.label} ({n.status})')
        self._items()
        self._piping()
        self._off_page()
        self._orphans()
        self._instruments()
        self._signals()
        self._loops()
        self._remaining_edges()
        missing = [n.id for n in kg.nodes if n.id not in self.node_outcomes] + [e.id for e in kg.edges if e.id not in self.edge_outcomes]
        if missing:
            raise RuntimeError(f'mapping left {len(missing)} graph items unaccounted for: {missing[:5]}')
        slug = re.sub('[^A-Za-z0-9_-]+', '_', kg.plant.id).strip('_') or 'plant'
        return MappingResult(self.root, slug, f'urn:pid-to-kg:{slug}', self.local_used, self.node_outcomes, self.edge_outcomes, self.synthesized, {k: v for k, v in self.warnings.items() if v})

    def _items(self) -> None:
        for n in self.kg.nodes:
            if n.type == 'Equipment':
                simple = EQUIPMENT_DEXPI.get(n.kind or '', UNCLASSIFIED_EQUIPMENT)
                o = self.obj(simple, n.id).set('TagName', n.tag)
                if n.name:
                    o.set('EquipmentDescription', MultiLang(n.name))
                self.plant.add('TaggedPlantItems', o)
                self.objs[n.id] = o
                self.node_outcomes[n.id] = TRANSFORMED if simple == UNCLASSIFIED_EQUIPMENT else MAPPED
                if simple == UNCLASSIFIED_EQUIPMENT:
                    self.warn('unclassified_equipment', f'{n.label} (kind: {n.kind})')
            elif n.type == 'Component':
                simple = COMPONENT_DEXPI.get(n.kind or '', UNCLASSIFIED_COMPONENT)
                o = self.obj(simple, n.id).set('PipingComponentName', n.tag or n.name)
                self.objs[n.id] = o
                self.node_outcomes[n.id] = TRANSFORMED if simple == UNCLASSIFIED_COMPONENT else MAPPED
                if simple == UNCLASSIFIED_COMPONENT:
                    self.warn('unclassified_component', f'{n.label} (kind: {n.kind})')
            elif self.is_inline(n):
                self.objs[n.id] = self.obj('InlineMeasuringElement', n.id).set('PipingComponentName', n.tag or n.label)
            elif n.type == 'OffPageConnector':
                simple = 'FlowOutPipeOffPageConnector' if n.attributes.get('direction') == 'out' else 'FlowInPipeOffPageConnector'
                o = self.obj(simple, n.id)
                text = [n.label]
                if n.attributes.get('other_drawing'):
                    text.append(f"drawing {n.attributes['other_drawing']}")
                if n.attributes.get('other_item'):
                    text.append(f"item {n.attributes['other_item']}")
                o.set('PipeConnectorDescription', MultiLang('; '.join(text)))
                self.objs[n.id] = o
                self.node_outcomes[n.id] = MAPPED

    def _run_segment(self, n: Node) -> Obj:
        run = n.id.rsplit('.', 1)[0]
        if run in self.run_segments:
            return self.run_segments[run]
        key = n.tag or run
        system = self.systems.get(key)
        if system is None:
            system = self.obj('PipingNetworkSystem', key).set('LineNumber', n.attributes.get('line_number'))
            self.plant.add('PipingNetworkSystems', system)
            self.systems[key] = system
        seg = system.add('Segments', self.obj('PipingNetworkSegment', run))
        seg.set('SegmentNumber', run)
        seg.set('NominalDiameterRepresentation', n.attributes.get('size'))
        seg.set('FluidCode', n.attributes.get('service'))
        self.run_segments[run] = seg
        return seg

    def _fixture(self, simple: str, seg: Obj, base: str) -> Obj:
        self.synthesized[simple] += 1
        return seg.add('Items', self.obj(simple, base))

    def _piping(self) -> None:
        pipes = [n for n in self.kg.nodes if n.type == 'PipeSegment']
        state = {n.id: {'src': None, 'tgt': None, 'tees': [], 'stubs': []} for n in pipes}
        segs = {n.id: self._run_segment(n) for n in pipes}

        def tee(sid: str) -> tuple:
            fixture = self._fixture('PipeTee', segs[sid], sid)
            state[sid]['tees'].append(('fixture', fixture, None))
            return ('fixture', fixture, None)
        branches: list[Edge] = []
        self.direct: list[Edge] = []
        for e in self.kg.edges:
            if e.type != 'FLOWS_TO':
                continue
            s_pipe, t_pipe = (self.is_pipe(e.source), self.is_pipe(e.target))
            if e.attributes.get('flow_direction') == 'inferred':
                self.warn('flow_direction_inferred', f'{self.nodes[e.source].label} -> {self.nodes[e.target].label}')
            if s_pipe and t_pipe:
                branches.append(e)
            elif t_pipe:
                token = ('node', e.source, e.id)
                if state[e.target]['src'] is None:
                    state[e.target]['src'] = token
                else:
                    state[e.target]['stubs'].append((token, tee(e.target)))
            elif s_pipe:
                token = ('node', e.target, e.id)
                if state[e.source]['tgt'] is None:
                    state[e.source]['tgt'] = token
                else:
                    state[e.source]['stubs'].append((tee(e.source), token))
            else:
                self.direct.append(e)
        for e in branches:
            a, b = (state[e.source], state[e.target])
            self.edge_outcomes[e.id] = TRANSFORMED
            if a['tgt'] is None and b['src'] is None:
                coupling = ('fixture', self._fixture('PipeCoupling', segs[e.source], e.source), None)
                a['tgt'] = b['src'] = coupling
            elif b['src'] is None:
                b['src'] = tee(e.source)
            elif a['tgt'] is None:
                a['tgt'] = tee(e.target)
            else:
                state[e.source]['stubs'].append((tee(e.source), tee(e.target)))
            self.warn('junction_synthesized', f'{self.nodes[e.source].label} -> {self.nodes[e.target].label}')
        for n in pipes:
            st, seg = (state[n.id], segs[n.id])
            chain = [st['src'], *st['tees'], st['tgt']]
            made = []
            for a, b in zip(chain, chain[1:]):
                pipe = seg.add('Connections', self.obj('Pipe', n.id))
                self._attach(pipe, 'Source', a, seg, n)
                self._attach(pipe, 'Target', b, seg, n)
                made.append(pipe)
            for a, b in st['stubs']:
                stub = seg.add('Connections', self.obj('Pipe', f'{n.id}_branch'))
                self.synthesized['Pipe (branch stub)'] += 1
                self._attach(stub, 'Source', a, seg, n)
                self._attach(stub, 'Target', b, seg, n)
            for prop in ('SourceItem', 'SourceNode'):
                if prop in made[0].references and prop not in seg.references:
                    seg.ref(prop, made[0].references[prop][0])
            for prop in ('TargetItem', 'TargetNode'):
                if prop in made[-1].references:
                    seg.references[prop] = [made[-1].references[prop][0]]
            self.node_outcomes[n.id] = TRANSFORMED

    def _attach(self, pipe: Obj, side: str, token, seg: Obj, pipe_node: Node) -> None:
        if token is None:
            self.warn('open_pipe_end', f'{pipe_node.label} ({side.lower()})')
            return
        kind, ref, edge_id = token
        if kind == 'fixture':
            item = ref
        else:
            n = self.nodes[ref]
            item = self._item_for(n, side, seg)
            if item is None:
                self.edge_outcomes[edge_id] = UNREPRESENTED
                self.warn('connection_not_represented', f'{n.label} at {side.lower()} of {pipe_node.label}')
                return
            self.edge_outcomes[edge_id] = TRANSFORMED
        node = item.add('Nodes', self.obj('PipingNode', item.id))
        pipe.ref(f'{side}Item', item).ref(f'{side}Node', node)

    def _item_for(self, n: Node, side: str, seg: Obj) -> Optional[Obj]:
        if n.type == 'Equipment':
            self.synthesized['ProcessNozzle'] += 1
            self.warn('nozzle_synthesized', n.label)
            return self.objs[n.id].add('Nozzles', self.obj('ProcessNozzle', n.id))
        if n.type == 'Component' or self.is_inline(n):
            o = self.objs[n.id]
            if o.parent is None:
                seg.add('Items', o)
            return o
        if n.type == 'OffPageConnector':
            o = self.objs[n.id]
            wanted = 'FlowInPipeOffPageConnector' if side == 'Source' else 'FlowOutPipeOffPageConnector'
            if not o.type.endswith(wanted):
                return None
            if o.parent is None:
                seg.add('Items', o)
            return o
        if n.type == 'Boundary' and n.attributes.get('direction') != 'area':
            simple = 'FlowInPipeOffPageConnector' if side == 'Source' else 'FlowOutPipeOffPageConnector'
            o = seg.add('Items', self.obj(simple, n.id))
            o.set('PipeConnectorDescription', MultiLang(n.label))
            self.node_outcomes[n.id] = TRANSFORMED
            return o
        return None

    def _off_page(self) -> None:
        for e in getattr(self, 'direct', []):
            a, b = (self.nodes[e.source], self.nodes[e.target])
            if a.type == b.type == 'OffPageConnector' and 'ConnectorReference' not in self.objs[a.id].components:
                for x, y in ((a, b), (b, a)):
                    ref = self.objs[x.id].add('ConnectorReference', self.obj('PipeOffPageConnectorObjectReference', x.id))
                    ref.ref('ReferencedConnector', self.objs[y.id])
                self.edge_outcomes[e.id] = TRANSFORMED
            else:
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('connection_not_represented', f'{a.label} -> {b.label}')

    def _orphans(self) -> None:
        loose = [n for n in self.kg.nodes if (n.type in ('Component', 'OffPageConnector') or self.is_inline(n)) and self.objs[n.id].parent is None]
        if loose:
            system = self.plant.add('PipingNetworkSystems', self.obj('PipingNetworkSystem', 'unconnected_items'))
            seg = system.add('Segments', self.obj('PipingNetworkSegment', 'unconnected_items'))
            self.synthesized['PipingNetworkSystem (unconnected items)'] += 1
            for n in loose:
                seg.add('Items', self.objs[n.id])
                self.warn('item_not_connected', n.label)
        for n in self.kg.nodes:
            if n.type == 'Boundary' and n.id not in self.node_outcomes:
                self.node_outcomes[n.id] = UNREPRESENTED
                self.warn('boundary_not_represented', f"{n.label} ({n.attributes.get('direction')})")

    def _instruments(self) -> None:
        instruments = [n for n in self.kg.nodes if n.type == 'Instrument']
        for n in instruments:
            a = n.attributes
            letters = a.get('isa_letters') or ''
            pif = self.plant.add('ProcessInstrumentationFunctions', self.obj('ProcessInstrumentationFunction', n.id))
            pif.set('ProcessInstrumentationFunctionNumber', n.tag or n.label)
            pif.set('ProcessInstrumentationFunctionCategory', letters[:1])
            pif.set('ProcessInstrumentationFunctions', letters[1:])
            if a.get('location') in _LOCATION:
                pif.set('Location', EnumValue(f"Plant/Enumerations.LocationClassification.{_LOCATION[a['location']]}"))
            self.pif[n.id] = pif
            self.node_outcomes[n.id] = TRANSFORMED if self.is_inline(n) else MAPPED
            if self.is_inline(n):
                element = self.objs[n.id]
                system = self.plant.add('MeasuringSystems', self.obj('MeasuringSystem', n.id))
                system.set('MeasuringSystemNumber', n.tag or n.label)
                ref = system.add('MeasuringElement', self.obj('InlineMeasuringElementReference', n.id))
                ref.ref('InlineMeasuringElement', element)
                self._psgf(n, element).ref('Systems', system)
        for e in self.kg.edges:
            if e.type != 'MEASURES':
                continue
            source = self.nodes[e.source]
            if source.type != 'Instrument':
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('measurement_not_represented', f'{source.label} -> {self.nodes[e.target].label}')
            elif self.is_inline(source):
                self.edge_outcomes[e.id] = TRANSFORMED
            else:
                location = self._sensing_location(e)
                if location is None:
                    self.edge_outcomes[e.id] = UNREPRESENTED
                    self.warn('measurement_not_represented', f'{source.label} -> {self.nodes[e.target].label}')
                else:
                    self._psgf(source, location)
                    self.edge_outcomes[e.id] = TRANSFORMED

    def _psgf(self, n: Node, location: Optional[Obj]) -> Obj:
        psgf = self.pif[n.id].add('ProcessSignalGeneratingFunctions', self.obj('ProcessSignalGeneratingFunction', n.id))
        psgf.set('ProcessSignalGeneratingFunctionNumber', n.tag or n.label)
        if location is not None:
            psgf.ref('SensingLocation', location)
        self.psgf[n.id].append(psgf)
        return psgf

    def _sensing_location(self, e: Edge) -> Optional[Obj]:
        target = self.nodes[e.target]
        if target.type == 'PipeSegment':
            self.warn('sensing_location_coarsened', f'{self.nodes[e.source].label} on {target.label} (exact tap is in graph.json)')
            return self.run_segments[target.id.rsplit('.', 1)[0]]
        if target.type == 'Component' or self.is_inline(target):
            return self.objs[target.id]
        if target.type == 'Equipment':
            if target.id not in self.instrument_nozzles:
                self.synthesized['InstrumentNozzle'] += 1
                self.warn('nozzle_synthesized', target.label)
                self.instrument_nozzles[target.id] = self.objs[target.id].add('Nozzles', self.obj('InstrumentNozzle', target.id))
            return self.instrument_nozzles[target.id]
        return None

    def _actuating_function(self, target: Node, owner: Obj) -> Obj:
        if target.id in self.actuating:
            return self.actuating[target.id]
        function = owner.add('ActuatingFunctions', self.obj('ActuatingFunction', target.id))
        function.set('ActuatingFunctionNumber', target.tag or target.label)
        valve = self.objs[target.id]
        if valve.parent is not None and valve.parent.type.endswith('PipingNetworkSegment'):
            function.ref('ActuatingLocation', valve.parent)
        system = self.plant.add('ActuatingSystems', self.obj('ActuatingSystem', target.id))
        system.set('ActuatingSystemNumber', target.tag or target.label)
        function.ref('Systems', system)
        if self.mm.is_a(self.type_of(valve), 'Plant/Piping.OperatedValve'):
            system.add('OperatedValveReference', self.obj('OperatedValveReference', target.id)).ref('Valve', valve)
        else:
            self.warn('actuated_item_not_operated_valve', target.label)
        fail = target.attributes.get('fail_position')
        actuator = target.attributes.get('actuator')
        if fail or actuator not in (None, 'manual', 'none', 'self'):
            device = system.add('ControlledActuator', self.obj('ControlledActuator', target.id))
            if fail in _FAIL:
                device.set('FailAction', EnumValue(f'Plant/Enumerations.FailActionClassification.{_FAIL[fail]}'))
            elif fail:
                self.warn('fail_position_not_represented', f'{target.label} ({fail})')
        self.actuating[target.id] = function
        return function

    def _electrical_function(self, target: Node, owner: Obj) -> Obj:
        if target.id not in self.electrical:
            function = owner.add('ActuatingElectricalFunctions', self.obj('ActuatingElectricalFunction', target.id))
            function.set('ActuatingElectricalFunctionNumber', target.tag or target.label)
            self.electrical[target.id] = function
            self.warn('equipment_actuation_by_tag', target.label)
        return self.electrical[target.id]

    def _signals(self) -> None:
        for e in self.kg.edges:
            if e.type != 'SIGNAL_TO':
                continue
            a, b = (self.nodes[e.source], self.nodes[e.target])
            if a.type != 'Instrument' or b.type not in ('Instrument', 'Component', 'Equipment'):
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('signal_not_represented', f'{a.label} -> {b.label}')
                continue
            owner = self.pif[a.id]
            measuring = e.attributes.get('purpose') == 'measurement' and bool(self.psgf.get(a.id))
            source = self.psgf[a.id][0] if measuring else owner
            if b.type == 'Instrument':
                target = self.pif[b.id]
                holder = target
                outcome = MAPPED
            elif b.type == 'Component':
                target = self._actuating_function(b, owner)
                holder, outcome = (owner, TRANSFORMED)
            else:
                target = self._electrical_function(b, owner)
                holder, outcome = (owner, TRANSFORMED)
            line = holder.add('SignalConveyingFunctions', self.obj('MeasuringLineFunction' if measuring else 'SignalLineFunction', e.id))
            line.ref('Source', source).ref('Target', target)
            medium = e.attributes.get('signal_type')
            if medium in _SIGNAL:
                line.set('SignalConveyingType', EnumValue(f'Plant/Enumerations.SignalConveyingTypeClassification.{_SIGNAL[medium]}'))
            elif medium and medium != 'unknown':
                self.warn('signal_type_not_represented', f'{a.label} -> {b.label} ({medium})')
            self.edge_outcomes[e.id] = outcome

    def _loops(self) -> None:
        loops: dict[str, Obj] = {}
        for n in self.kg.nodes:
            if n.type == 'ControlLoop':
                loop = self.plant.add('InstrumentationLoopFunctions', self.obj('InstrumentationLoopFunction', n.id))
                loop.set('InstrumentationLoopFunctionNumber', n.label)
                loops[n.id] = loop
                self.node_outcomes[n.id] = MAPPED
                if n.kind and n.kind != 'control':
                    self.warn('loop_type_not_represented', f'{n.label} ({n.kind})')
        for e in self.kg.edges:
            if e.type != 'MEMBER_OF':
                continue
            if e.source in self.pif and e.target in loops:
                loops[e.target].ref('ProcessInstrumentationFunctions', self.pif[e.source])
                self.edge_outcomes[e.id] = MAPPED
            elif e.source in self.actuating or e.source in self.electrical:
                self.edge_outcomes[e.id] = TRANSFORMED
            else:
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('loop_member_not_represented', f'{self.nodes[e.source].label} in {self.nodes[e.target].label}')

    def _remaining_edges(self) -> None:
        for e in self.kg.edges:
            if e.id in self.edge_outcomes:
                continue
            a, b = (self.nodes[e.source], self.nodes[e.target])
            if e.type in ('FEEDS', 'ACTUATES'):
                self.edge_outcomes[e.id] = OMITTED
            elif e.type == 'CASCADES_TO':
                self.edge_outcomes[e.id] = OMITTED
                self.warn('cascade_role_implicit', f'{a.label} -> {b.label}')
            elif e.type == 'TRIPS':
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('trip_not_represented', f'{a.label} -> {b.label}')
            elif e.type == 'PART_OF' and a.type == 'Sheet':
                self.edge_outcomes[e.id] = UNREPRESENTED
            elif e.type == 'PART_OF' and a.type == 'Equipment' and (b.type == 'Equipment'):
                child, parent = (self.objs[a.id], self.objs[b.id])
                if self.mm.is_a(self.type_of(child), 'Plant/ProcessEquipment.Agitator') and self.mm.is_a(self.type_of(parent), 'Plant/ProcessEquipment.Vessel') and ('Agitator' not in parent.references):
                    parent.ref('Agitator', child)
                    self.edge_outcomes[e.id] = MAPPED
                else:
                    self.edge_outcomes[e.id] = UNREPRESENTED
                    self.warn('mounting_not_represented', f'{a.label} on {b.label}')
            else:
                self.edge_outcomes[e.id] = UNREPRESENTED
                self.warn('relationship_not_represented', f'{e.type}: {a.label} -> {b.label}')

def map_graph(kg: KnowledgeGraph, mm: Metamodel) -> MappingResult:
    return Mapper(kg, mm).run()

# ===== dexpi/report.py =====
"""Write ``dexpi_export_report.md``: what was exported and what was not."""
from collections import Counter
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    pass
WARNING_TEXT = {'nozzle_synthesized': 'Nozzles were added because DEXPI connects pipes and instruments to nozzles. They were not read from the drawing', 'junction_synthesized': 'A tee or coupling was added where lines join. Its position along the pipe is not known', 'sensing_location_coarsened': 'The sensing point is recorded on the line segment, not the exact tap', 'unclassified_equipment': 'No DEXPI class fits. Exported as the extension class UnclassifiedEquipment, which other tools may not recognize', 'unclassified_component': 'No DEXPI class fits. Exported as the extension class UnclassifiedPipingComponent, which other tools may not recognize', 'equipment_actuation_by_tag': 'DEXPI has no direct link from a signal to this equipment. The target is identified by tag only', 'actuated_item_not_operated_valve': 'The actuated item is not an operated valve, so no valve link was written', 'flow_direction_inferred': 'Flow direction was inferred, not drawn. DEXPI records it as a normal direction', 'open_pipe_end': 'A pipe end has no connected item', 'connection_not_represented': 'A process connection could not be written', 'item_not_connected': "The item has no pipe connection and was placed in the 'unconnected_items' system", 'measurement_not_represented': 'The measured location could not be written', 'signal_not_represented': 'The signal could not be written', 'signal_type_not_represented': 'DEXPI has no value for this signal medium', 'fail_position_not_represented': 'DEXPI has no value for this fail position', 'loop_type_not_represented': 'The loop is exported, but its type is not', 'loop_member_not_represented': 'The item is not linked to the loop', 'cascade_role_implicit': 'The controller signal is exported, but the master/slave cascade role is not explicit', 'trip_not_represented': 'The trip signal is exported, but its safety meaning is not', 'mounting_not_represented': 'The mounting relationship could not be written', 'boundary_not_represented': 'The boundary could not be written', 'relationship_not_represented': 'The relationship could not be written', 'sheet_not_represented': 'Sheet identity and title-block data are not in the semantic export. See graph.json', 'pfd_sheet_included': 'This PFD sheet is included, so PFD connections may overlap P&ID detail', 'status_not_represented': 'Status is not exported, so this item looks like normal plant equipment'}

def _esc__dexpi_report(text: str) -> str:
    return str(text).replace('|', '\\|').replace('\n', ' ')

def render_report(result: 'DexpiResult') -> str:
    out: list[str] = []
    w = out.append
    verdict = {'passed': 'VALID', 'passed_with_warnings': 'VALID, WITH MAPPING WARNINGS', 'failed': 'FAILED'}[result.status]
    w('# DEXPI export report')
    w('')
    w(f'**Status: {verdict}**')
    w('')
    if result.status == 'failed':
        w('`graph.dexpi.xml` was **not** written for this build, and any earlier copy was removed. The other graph outputs are unaffected.')
    else:
        w('`graph.dexpi.xml` is the DEXPI 2.0.1 native XML export of this build.')
    w('')
    w('| Check | Result |')
    w('|---|---|')
    w(f'| Official XSD | {result.xsd_status} |')
    w(f'| DEXPI metamodel (classes, properties, multiplicity, types, references) | {result.model_status} |')
    w(f'| DEXPI objects written | {result.objects} |')
    w(f'| Source graph QA errors | {result.qa_errors} |')
    w(f"| `graph.json` SHA-256 | `{result.graph_sha256 or 'n/a'}` |")
    w(f"| `graph.dexpi.xml` SHA-256 | `{result.xml_sha256 or 'not written'}` |")
    w('')
    if result.qa_errors:
        w(f'> The source graph has {result.qa_errors} open QA error(s). Fix them in `qa_report.md` and rebuild before relying on this file.')
        w('')
    if result.errors:
        w('## Errors')
        w('')
        for e in result.errors:
            w(f'- {_esc__dexpi_report(e)}')
        w('')
    w('This is a semantic export: plant objects, connectivity and instrumentation, with no drawing graphics, so CAD tools will not redraw it as a P&ID. It is machine-extracted, is not a certified DEXPI export, and needs engineering review before use in design, operations or safety work. Confidence scores and drawing provenance stay in `graph.json`.')
    w('')
    if result.mapping is None:
        return '\n'.join(out) + '\n'
    m = result.mapping
    w('## Coverage')
    w('')
    w('| Outcome | Nodes | Edges |')
    w('|---|---|---|')
    nodes, edges = (Counter(m.node_outcomes.values()), Counter(m.edge_outcomes.values()))
    labels = {'mapped': 'Mapped directly', 'transformed': 'Represented in a different structure', 'derived_omitted': 'Omitted, derivable from the export', 'unrepresented': 'Not represented'}
    for o in OUTCOMES:
        w(f'| {labels[o]} | {nodes.get(o, 0)} | {edges.get(o, 0)} |')
    w(f'| **Total** | **{sum(nodes.values())}** | **{sum(edges.values())}** |')
    w('')
    if m.synthesized:
        w('## Objects added to satisfy the DEXPI model')
        w('')
        w('These were not read from the drawings.')
        w('')
        w('| Object | Count |')
        w('|---|---|')
        for name, count in sorted(m.synthesized.items()):
            w(f'| {name} | {count} |')
        w('')
    if m.warnings:
        w('## Mapping warnings')
        w('')
        for code, items in sorted(m.warnings.items()):
            w(f'### `{code}` ({len(items)})')
            w('')
            w(WARNING_TEXT.get(code, code) + '.')
            w('')
            w(', '.join((f'`{_esc__dexpi_report(i)}`' for i in items)))
            w('')
    return '\n'.join(out).rstrip() + '\n'

# ===== dexpi/__init__.py =====
"""DEXPI 2.0.1 native XML export. ``export_dexpi`` is the single entry point."""
import hashlib
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
XML_NAME = 'graph.dexpi.xml'
REPORT_NAME = 'dexpi_export_report.md'

@dataclass
class DexpiResult:
    status: str = 'failed'
    xml_path: Optional[Path] = None
    report_path: Optional[Path] = None
    xsd_status: str = 'not run'
    model_status: str = 'not run'
    objects: int = 0
    qa_errors: int = 0
    graph_sha256: Optional[str] = None
    xml_sha256: Optional[str] = None
    errors: list[str] = field(default_factory=list)
    mapping: Any = None

    @property
    def ok(self) -> bool:
        return self.status != 'failed'

    @property
    def warning_count(self) -> int:
        return sum((len(v) for v in self.mapping.warnings.values())) if self.mapping else 0

    def summary_line(self) -> str:
        if not self.ok:
            first = self.errors[0] if self.errors else 'unknown error'
            return f'dexpi: FAILED, no graph.dexpi.xml written ({first}). See {REPORT_NAME}'
        if self.status == 'passed_with_warnings':
            return f'dexpi: valid DEXPI 2.0.1, {self.objects} objects -> {XML_NAME} ({self.warning_count} mapping warnings, see {REPORT_NAME})'
        return f'dexpi: valid DEXPI 2.0.1, {self.objects} objects -> {XML_NAME}'

def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def export_dexpi(kg, out_dir: Path) -> DexpiResult:
    """Map, validate and publish the DEXPI file. Failures are reported, never raised.

    Any previous XML is removed first and the new file only takes the final
    name after validation, so ``graph.dexpi.xml`` always belongs to this build.
    """
    out_dir = Path(out_dir)
    xml_path, report_path = (out_dir / XML_NAME, out_dir / REPORT_NAME)
    tmp_path = out_dir / f'{XML_NAME}.tmp'
    result = DexpiResult(report_path=report_path)
    result.qa_errors = sum((1 for i in kg.issues if i.get('severity') == 'error'))
    graph_json = out_dir / 'graph.json'
    try:
        if graph_json.exists():
            result.graph_sha256 = _sha256(graph_json.read_bytes())
        xml_path.unlink(missing_ok=True)
        result.mapping = map_graph(kg, Metamodel())
        m = result.mapping
        xml = to_xml(m.root, m.model_name, m.model_uri, m.local_classes)
        check = validate_bytes(xml)
        result.objects = check.objects
        result.xsd_status = 'passed' if not check.xsd_errors else f'FAILED ({len(check.xsd_errors)} errors)'
        result.model_status = 'passed' if not check.model_errors else f'FAILED ({len(check.model_errors)} errors)'
        if not check.ok:
            result.errors = check.xsd_errors + check.model_errors
        else:
            tmp_path.write_bytes(xml)
            os.replace(tmp_path, xml_path)
            result.xml_path = xml_path
            result.xml_sha256 = _sha256(xml)
            result.status = 'passed_with_warnings' if m.warnings else 'passed'
    except Exception as e:
        result.status = 'failed'
        result.xml_path = None
        result.xml_sha256 = None
        result.errors.append(f'error: {e!r}')
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
    try:
        report_path.write_text(render_report(result), encoding='utf-8')
    except Exception as e:
        result.errors.append(f'could not write {REPORT_NAME}: {e}')
        if result.ok:
            result.status = 'failed'
            result.xml_path = None
            xml_path.unlink(missing_ok=True)
    return result
# ===== render_pages.py (helpers) =====
OVERVIEW_LONG_EDGE = 1568
BLANK_INK = 0.0002
PREVIEW_EDGE = 2400
TARGET_TEXT_BOX = 32
MIN_EDGE, MAX_EDGE = 3000, 8000
DEFAULT_VECTOR_EDGE, DEFAULT_RASTER_EDGE = 5000, 4000

def parse_pages(spec: str | None, n: int, default: list[int] | None = None) -> list[int]:
    """Parse '1-3,5'. With no spec, use `default` (the pages chosen at probe time) or all pages."""
    if not spec:
        return [p for p in default if 1 <= p <= n] if default else list(range(1, n + 1))
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return [p for p in out if 1 <= p <= n]


def _cores(tiles, key_lo, key_hi, total):
    """Split the overlap between neighbouring tiles at its midpoint."""
    spans = sorted({(t["px"][key_lo], t["px"][key_hi]) for t in tiles})
    cores = {}
    for i, (lo, hi) in enumerate(spans):
        c_lo = 0 if i == 0 else (spans[i - 1][1] + lo) / 2
        c_hi = total if i == len(spans) - 1 else (hi + spans[i + 1][0]) / 2
        cores[i + 1] = (c_lo, c_hi)
    return cores


def draw_grid(overview, tiles, scale, width, height):
    """Overlay each tile's core region (overlaps split at the midpoint) and its name."""
    from PIL import ImageDraw, ImageFont

    img = overview.convert("RGB")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    xs = _cores(tiles, 0, 2, width)
    ys = _cores(tiles, 1, 3, height)
    for t in tiles:
        x0, x1 = xs[t["col"]]
        y0, y1 = ys[t["row"]]
        x0, y0, x1, y1 = (round(v * scale) for v in (x0, y0, x1, y1))
        colour = (170, 170, 170) if t.get("blank") else (220, 30, 30)
        d.rectangle([x0, y0, x1, y1], outline=colour, width=1)
        d.text((x0 + 5, y0 + 3), t["name"], fill=colour, font=font)
    return img


