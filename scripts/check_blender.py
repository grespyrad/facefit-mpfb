"""Background regression test. Run with MPFB enabled and MakeHuman eyes installed."""
import json
from pathlib import Path
import sys
import tempfile

import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a disposable Blender background scene")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "blender_addon"))
from facefit_bridge import core, server

with tempfile.TemporaryDirectory() as output:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    human = core.create_human()
    assert len(human.data.vertices) > 0
    assert len(core.list_parameters()) > 0
    assert Path(core.eye_template()).is_file()
    assert core.add_eyes()
    core.setup_camera(res=256)
    core.mesh_dump(str(Path(output) / "mesh.npz"))
    core.render(str(Path(output) / "sample.png"), res=256)
    assert (Path(output) / "sample.png").stat().st_size > 100
    assert not server.handle(json.dumps({"cmd": "ping"}), "test")["ok"]
    assert server.handle(json.dumps({"cmd": "ping", "token": "test"}), "test")["ok"]
    assert "load_blend" not in server.COMMANDS
    print("FaceFit background checks passed")
