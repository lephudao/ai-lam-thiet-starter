"""Tập 7 · Lõi Máy Dựng Điện Ảnh 3D (`san_khau_ricks_3d.py`)."""

from __future__ import annotations

import html
import json


def build_ricks_3d_html(
    spec: dict,
    timed_shots: list[dict],
    captions: list[tuple[float, float, str, str]],
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
) -> tuple[str, list[tuple[float, str]]]:
    total_dur = round(max(1.0, float(timed_shots[-1]["start"] + timed_shots[-1]["duration"])), 3)
    events: list[tuple[float, str]] = []
    shots_payload = []

    for i, s in enumerate(timed_shots):
        t0 = round(float(s["start"]), 3)
        dur = round(float(s["duration"]), 3)
        events.append((round(t0 + 0.03, 3), "whoosh" if i > 0 else "pop"))
        events.append((round(t0 + min(0.85, dur * 0.42), 3), "tick"))
        actors = s.get("actors")
        if not actors:
            pos0 = s.get("hero_from") or [-0.32, 0.0, 0.25]
            pos1 = s.get("hero_to") or pos0
            actors = [{
                "shirt": s.get("shirt", "#E59838"),
                "hair": s.get("hair", "#7A4B2A"),
                "mood": s.get("mood", "worried"),
                "pose": s.get("pose", "stand"),
                "prop": s.get("prop", "none"),
                "from": pos0,
                "to": pos1,
                "scale": float(s.get("scale", 1.0)),
            }]
        shots_payload.append({
            "id": s["id"],
            "start": t0,
            "end": round(t0 + dur, 3),
            "world": s["world"],
            "actors": actors[:4],
            "camera": s["camera"],
        })

    caps_payload = [{"s": c0, "e": c1, "t": txt, "kw": kw} for (c0, c1, txt, kw) in captions]
    shots_json = json.dumps(shots_payload, ensure_ascii=False)
    caps_json = json.dumps(caps_payload, ensure_ascii=False)

    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(str(spec.get("title") or "Rick's Clips 3D Style"))}</title>
  <style>
    @font-face {{
      font-family: "Be Vietnam Pro";
      src: url("assets/fonts/BeVietnamPro-ExtraBold.ttf") format("truetype");
      font-weight: 800;
    }}
    @font-face {{
      font-family: "Be Vietnam Pro";
      src: url("assets/fonts/BeVietnamPro-Black.ttf") format("truetype");
      font-weight: 900;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {width}px; height: {height}px; overflow: hidden;
      background: #120F1A; font-family: "Be Vietnam Pro", Arial, sans-serif;
    }}
    #stage {{ position: relative; width: {width}px; height: {height}px; overflow: hidden; background: #120F1A; }}
    #gl-canvas {{ position: absolute; inset: 0; width: {width}px; height: {height}px; display: block; z-index: 1; }}
    #hud-canvas {{ position: absolute; inset: 0; width: {width}px; height: {height}px; display: block; z-index: 10; pointer-events: none; }}
  </style>
</head>
<body>
  <div id="stage" data-composition-id="main" data-width="{width}" data-height="{height}" data-fps="{fps}" data-duration="{total_dur:.3f}">
    <audio id="main-audio" src="mix.wav" data-start="0" data-duration="{total_dur:.3f}" data-track-index="0" data-volume="1"></audio>
    <canvas id="gl-canvas" data-layout-allow-overflow width="{width}" height="{height}"></canvas>
    <canvas id="hud-canvas" class="clip" data-layout-allow-overflow data-start="0" data-duration="{total_dur:.3f}" data-track-index="1" width="{width}" height="{height}"></canvas>
  </div>
  <script type="module">
    import * as KIT from "./assets/painted_kit.js";
    import {{ buildCustomWorlds }} from "./assets/boi_canh_rieng.js";

    const W = {width}, H = {height}, TOTAL = {total_dur:.3f};
    const SHOTS = {shots_json};
    const CAPS = {caps_json};
    const glCanvas = document.getElementById("gl-canvas");
    const hud = document.getElementById("hud-canvas").getContext("2d");

    let renderAt = null;
    let curT = 0;
    window.addEventListener("hf-seek", (e) => {{
      curT = (e.detail && typeof e.detail.time === "number") ? e.detail.time : 0;
      if (renderAt) renderAt(curT);
    }});

    function findShot(t) {{
      for (let i = 0; i < SHOTS.length; i++) {{
        if (t < SHOTS[i].end || i === SHOTS.length - 1) return SHOTS[i];
      }}
      return SHOTS[0];
    }}

    (async function bootWorld() {{
      window.__hf = window.__hf || {{}};
      window.__hf.buildReady = window.__hf.buildReady || {{}};
      let readyResolve;
      window.__hf.buildReady["main"] = new Promise((r) => {{ readyResolve = r; }});

      try {{
        await document.fonts.ready;
        const THREE = await import("./assets/vendor/three.module.min.js");
        const gl = glCanvas.getContext("webgl2", {{ preserveDrawingBuffer: true, antialias: true }})
                || glCanvas.getContext("webgl", {{ preserveDrawingBuffer: true, antialias: true }});
        const renderer = new THREE.WebGLRenderer({{ canvas: glCanvas, context: gl, antialias: true, preserveDrawingBuffer: true }});
        renderer.setSize(W, H, false);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.08;

        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2("#1A1423", 0.042);
        const cam = new THREE.PerspectiveCamera(36, W / H, 0.1, 80);
        const texFrom = (cv) => {{
          const tx = new THREE.CanvasTexture(cv);
          tx.colorSpace = THREE.SRGBColorSpace;
          return tx;
        }};

        const hemiLight = new THREE.HemisphereLight("#FFF3D6", "#23192D", 0.55);
        const ambLight = new THREE.AmbientLight("#A8896C", 0.9);
        const dirLight = new THREE.DirectionalLight("#FFE8BF", 1.35);
        dirLight.position.set(4.2, 8.5, 5.5);
        dirLight.castShadow = true;
        dirLight.shadow.mapSize.set(1024, 1024);
        const warmPoint = new THREE.PointLight("#FFA94D", 4.5, 15, 1.35);
        scene.add(hemiLight, ambLight, dirLight, warmPoint);

        const worlds = buildCustomWorlds(THREE, {{ ...KIT, texFrom }});
        Object.values(worlds).forEach((wObj) => {{ wObj.group.visible = false; scene.add(wObj.group); }});

        const shadowCv = document.createElement("canvas");
        shadowCv.width = 128; shadowCv.height = 128;
        const sg = shadowCv.getContext("2d");
        const sGrd = sg.createRadialGradient(64, 64, 6, 64, 64, 58);
        sGrd.addColorStop(0, "rgba(10,7,6,0.52)"); sGrd.addColorStop(1, "rgba(10,7,6,0)");
        sg.fillStyle = sGrd; sg.fillRect(0, 0, 128, 128);
        const shadowTex = texFrom(shadowCv);

        const actorPool = Array.from({{ length: 4 }}, () => {{
          const cv = document.createElement("canvas"); cv.width = 512; cv.height = 768;
          const tx = texFrom(cv);
          const mesh = new THREE.Mesh(
            new THREE.PlaneGeometry(1.74, 2.60),
            new THREE.MeshBasicMaterial({{ map: tx, transparent: true, alphaTest: 0.06, side: THREE.DoubleSide }})
          );
          const shDisc = new THREE.Mesh(
            new THREE.PlaneGeometry(1.08, 0.52),
            new THREE.MeshBasicMaterial({{ map: shadowTex, transparent: true, depthWrite: false }})
          );
          shDisc.rotation.x = -Math.PI / 2;
          scene.add(mesh, shDisc);
          return {{ cv, tx, mesh, shDisc }};
        }});

        const pCount = 75, pGeo = new THREE.BufferGeometry();
        const pBase = new Float32Array(pCount * 3), pLive = new Float32Array(pCount * 3);
        for (let i = 0; i < pCount; i++) {{
          pBase[i * 3] = ((i * 37) % 100 - 50) * 0.09;
          pBase[i * 3 + 1] = ((i * 53) % 100) * 0.055;
          pBase[i * 3 + 2] = ((i * 29) % 100 - 50) * 0.06;
        }}
        pGeo.setAttribute("position", new THREE.BufferAttribute(pLive, 3));
        const dust = new THREE.Points(
          pGeo,
          new THREE.PointsMaterial({{
            map: texFrom(KIT.makeGlowDotTex()), size: 0.22, transparent: true,
            opacity: 0.88, depthWrite: false, blending: THREE.AdditiveBlending,
          }})
        );
        scene.add(dust);

        renderAt = function (t) {{
          const sh = findShot(t);
          const p = Math.min(1, Math.max(0, (t - sh.start) / Math.max(0.15, sh.end - sh.start)));
          const ease = 0.5 - 0.5 * Math.cos(Math.PI * p);

          Object.entries(worlds).forEach(([k, wObj]) => {{ wObj.group.visible = (k === sh.world); }});
          const activeW = worlds[sh.world] || Object.values(worlds)[0];
          if (activeW) {{
            scene.background = new THREE.Color(activeW.bg || "#1A1423");
            if (activeW.fog) {{ scene.fog.color.set(activeW.fog[0]); scene.fog.density = activeW.fog[1]; }}
            if (activeW.amb) {{ ambLight.color.set(activeW.amb[0]); ambLight.intensity = activeW.amb[1]; }}
            if (activeW.point) {{
              warmPoint.color.set(activeW.point[0]); warmPoint.intensity = activeW.point[1];
              warmPoint.position.set(activeW.point[2], activeW.point[3], activeW.point[4]);
            }}
            dust.visible = activeW.dust !== false;
            if (typeof activeW.animate === "function") activeW.animate(t, p);
          }}

          for (let i = 0; i < pCount; i++) {{
            pLive[i * 3] = pBase[i * 3] + Math.sin(t * 0.9 + i) * 0.18;
            pLive[i * 3 + 1] = ((pBase[i * 3 + 1] + t * 0.28) % 5.5);
            pLive[i * 3 + 2] = pBase[i * 3 + 2] + Math.cos(t * 0.7 + i) * 0.14;
          }}
          pGeo.attributes.position.needsUpdate = true;

          const c0 = sh.camera.from, c1 = sh.camera.to, lk = sh.camera.look;
          cam.position.set(c0[0] + (c1[0] - c0[0]) * ease, c0[1] + (c1[1] - c0[1]) * ease, c0[2] + (c1[2] - c0[2]) * ease);
          cam.lookAt(lk[0], lk[1], lk[2]);

          actorPool.forEach((slot, idx) => {{
            const ac = sh.actors[idx];
            if (!ac) {{ slot.mesh.visible = false; slot.shDisc.visible = false; return; }}
            slot.mesh.visible = true; slot.shDisc.visible = true;
            const sc = Number(ac.scale || 1.0), f0 = ac.from || [0, 0, 0], f1 = ac.to || f0;
            const ax = f0[0] + (f1[0] - f0[0]) * ease, groundY = f0[1] + (f1[1] - f0[1]) * ease, az = f0[2] + (f1[2] - f0[2]) * ease;
            const walking = Math.hypot(f1[0] - f0[0], f1[2] - f0[2]) > 0.25 && ac.pose === "stand";

            KIT.drawStickman(slot.cv, {{
              shirt: ac.shirt || "#E59838", hair: ac.hair || "#7A4B2A", mood: ac.mood || "worried",
              pose: walking ? "walk" : (ac.pose || "stand"), prop: ac.prop || "none",
              lookDir: Math.sign(f1[0] - f0[0]), t: t + idx * 1.17,
            }});
            slot.tx.needsUpdate = true;
            slot.mesh.scale.setScalar(sc);
            slot.mesh.position.set(ax, groundY + 1.12 * sc, az);
            slot.mesh.lookAt(cam.position.x, slot.mesh.position.y, cam.position.z);
            slot.shDisc.scale.setScalar(sc);
            slot.shDisc.position.set(ax, groundY + 0.02, az);
          }});

          renderer.render(scene, cam);
          KIT.drawHudOverlay(hud, W, H, TOTAL, CAPS, t);
        }};
      }} catch (_err) {{
        renderAt = function () {{}};
      }}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = {{ pause() {{}}, seek() {{}}, progress() {{ return 0; }} }};
      renderAt(curT);
      readyResolve();
    }})();
  </script>
</body>
</html>
"""
    return doc, events
