"""Run inside Blender:  blender -b --python scripts/blender_headless_server.py -- [--port 9886]
Imports the add-on package from the repo (no install needed) and serves authenticated local requests."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender_addon"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
port = int(argv[argv.index("--port") + 1]) if "--port" in argv else int(os.environ.get("FACEFIT_PORT", "9886"))
from facefit_bridge import server, core
import bpy
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Start a disposable background scene without a .blend file")
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
core.create_human()
server.serve_blocking(port=port)
