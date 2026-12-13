# AUTO GENERATED FILE - DO NOT EDIT

import typing  # noqa: F401
from typing_extensions import TypedDict, NotRequired, Literal # noqa: F401
from dash.development.base_component import Component, _explicitize_args
try:
    from dash.types import NumberType  # noqa: F401
except ImportError:
    # Backwards compatibility for dash<=4.1.0
    if typing.TYPE_CHECKING:
        raise
    NumberType = typing.Union[  # noqa: F401
        typing.SupportsFloat, typing.SupportsInt, typing.SupportsComplex
    ]

ComponentSingleType = typing.Union[str, int, float, Component, None]
ComponentType = typing.Union[
    ComponentSingleType,
    typing.Sequence[ComponentSingleType],
]


class HazardClock(Component):
    """A HazardClock component.
HazardClock is a radial heatmap. Months run clockwise around the circle (January
just right of 12 o'clock, December just left of it) and each ring is one hazard group.
A cell's shade shows how much of the chosen metric fell in that month: either its
share of the hazard's whole year (each ring's seasonal shape) or the absolute amount.
Hover a cell for details; click a cell, a ring label or a month label to select it.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- clickData (dict; optional):
    Set by the component on click: {hazard, month, ts}. hazard or
    month is None when a month label or a ring label was clicked; ts
    makes repeated clicks fire a callback.

- colors (dict; optional):
    Hazard colors (hex), keyed by hazard; used for the swatch in the
    tooltip.

- data (list of dicts; optional):
    Cells to draw: a list of {hazard, month (1-12), value}.

    `data` is a list of dicts with keys:

    - hazard (string; optional)

    - month (number; optional)

    - value (number; optional)

- hazards (list of strings; optional):
    Hazard groups in ring order, innermost first.

- metricLabel (string; default 'Value'):
    Name of the metric, shown in the center, tooltip and legend.

- scale (a value equal to: 'share', 'absolute'; default 'share'):
    'share' shades each cell by its share of the hazard's year
    (seasonal shape); 'absolute' shades by the raw metric value
    (square-root scale).

- selectedHazard (string; optional):
    Hazard to highlight (others are dimmed).

- selectedMonth (number; optional):
    Month (1-12) to highlight (others are dimmed).

- shortLabels (dict; optional):
    Optional short names for the ring labels, keyed by hazard.

- size (number; default 520):
    Width of the drawing in pixels (it scales down to fit its
    container).

- valueFormat (a value equal to: 'usd', 'number'; default 'number'):
    How to format values: 'usd' ($1.2B) or 'number' (1,234)."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'storm_clock'
    _type = 'HazardClock'
    Data = TypedDict(
        "Data",
            {
            "hazard": NotRequired[str],
            "month": NotRequired[NumberType],
            "value": NotRequired[NumberType]
        }
    )


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        data: typing.Optional[typing.Sequence["Data"]] = None,
        hazards: typing.Optional[typing.Sequence[str]] = None,
        shortLabels: typing.Optional[dict] = None,
        colors: typing.Optional[dict] = None,
        scale: typing.Optional[Literal["share", "absolute"]] = None,
        metricLabel: typing.Optional[str] = None,
        valueFormat: typing.Optional[Literal["usd", "number"]] = None,
        selectedHazard: typing.Optional[str] = None,
        selectedMonth: typing.Optional[NumberType] = None,
        clickData: typing.Optional[dict] = None,
        size: typing.Optional[NumberType] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'clickData', 'colors', 'data', 'hazards', 'metricLabel', 'scale', 'selectedHazard', 'selectedMonth', 'shortLabels', 'size', 'valueFormat']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'clickData', 'colors', 'data', 'hazards', 'metricLabel', 'scale', 'selectedHazard', 'selectedMonth', 'shortLabels', 'size', 'valueFormat']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(HazardClock, self).__init__(**args)

setattr(HazardClock, "__init__", _explicitize_args(HazardClock.__init__))
