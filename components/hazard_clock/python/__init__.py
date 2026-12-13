"""storm_clock: the Hazard Clock custom Dash component (React + D3).

Built from components/hazard_clock (npm run build). Registers the JS bundle with Dash.
"""
import json as _json
import os as _os

from ._imports_ import *  # noqa: F401,F403
from ._imports_ import __all__

_basepath = _os.path.dirname(__file__)
with open(_os.path.join(_basepath, "package-info.json"), encoding="utf-8") as _f:
    _package = _json.load(_f)

package_name = _package["name"].replace(" ", "_").replace("-", "_")
__version__ = _package["version"]

_js_dist = [
    {"relative_package_path": "storm_clock.min.js", "namespace": package_name},
    {"relative_package_path": "storm_clock.min.js.map", "namespace": package_name, "dynamic": True},
]
_css_dist = []

for _component in __all__:
    setattr(locals()[_component], "_js_dist", _js_dist)
    setattr(locals()[_component], "_css_dist", _css_dist)
