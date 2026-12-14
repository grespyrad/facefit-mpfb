"""Offline geometry smoke test against an isolated, running FaceFit background fixture."""
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


async def check(image, output):
    env = {k: v for k, v in os.environ.items() if k.startswith("FACEFIT_")}
    env["FACEFIT_OUT"] = str(output)
    server = StdioServerParameters(
        command=sys.executable, args=["-m", "facefit.mcp_server"], cwd=str(ROOT), env=env
    )
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()

            async def tool(name, **kwargs):
                result = await session.call_tool(name, kwargs)
                payload = result.model_dump(by_alias=True)
                if payload["isError"]:
                    raise RuntimeError(f"{name}: {result.content}")
                print(name, "ok", flush=True)
                return payload.get("structuredContent") or json.loads(result.content[0].text)

            await tool("load_reference_image", path=str(image))
            landmarks = await tool("detect_landmarks")
            assert landmarks["used_for_fit"] > 0
            await tool("new_human")
            before = await tool("get_landmark_error")
            await tool("auto_fit", depth_weight=0.3)
            after = await tool("get_landmark_error")
            print("RMS (% IOD)", before["rms_iod_pct"], "->", after["rms_iod_pct"])
            assert after["rms_iod_pct"] < before["rms_iod_pct"]
            await tool("render_view", path=str(output / "fit.png"))
            await tool("export_model", path=str(output / "fit.stl"), fmt="stl")
            for name in ("fit.png", "fit.stl"):
                assert (output / name).stat().st_size > 100


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass one front-facing image for a disposable background test scene.")
    with tempfile.TemporaryDirectory() as folder:
        asyncio.run(check(Path(sys.argv[1]).resolve(strict=True), Path(folder)))
