"""Tập 7 · Thư viện Chất liệu Sơn Cọ, Khung Phòng 3D & Nhân vật Flat-Ink Stickman (`assets/painted_kit.js`).

Đúng nguyên tắc "1-of-1 Procedural Three.js + Canvas2D" từ video gốc JmR5zS42Bt8:
- Mọi chất liệu, biển hiệu, nhân vật đều vẽ bằng code offline (0 tải model/texture ngoài).
- Cung cấp sẵn hàm dựng phòng 3D kín 3 vách + xà trần (`buildRoom3D`), bàn quầy 3D, đạo cụ cầm tay & nhân vật nét mực để tệp `boi_canh_rieng.js` tự lắp ráp BẤT KỲ bối cảnh câu chuyện nào của người xem.
"""

from __future__ import annotations

PAINTED_KIT_JS = r"""
export function makeWoodTex(baseHex = "#4A3222", darkHex = "#24160D") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = baseHex; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) {
    const y = i * 64;
    g.fillStyle = i % 2 === 0 ? "rgba(255,210,155,0.06)" : "rgba(0,0,0,0.09)";
    g.fillRect(0, y, 512, 64);
    g.strokeStyle = darkHex; g.lineWidth = 4;
    g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke();
    for (let k = 0; k < 12; k++) {
      g.strokeStyle = "rgba(18,9,4,0.15)"; g.lineWidth = 2;
      const gy = y + 8 + ((i * 17 + k * 23) % 48);
      g.beginPath(); g.moveTo((k * 41) % 280, gy); g.lineTo(512, gy + ((k % 3) - 1) * 3); g.stroke();
    }
  }
  return c;
}

export function makePlasterTex(topHex = "#2D253B", botHex = "#171321") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  const grd = g.createLinearGradient(0, 0, 0, 512);
  grd.addColorStop(0, topHex); grd.addColorStop(1, botHex);
  g.fillStyle = grd; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 150; i++) {
    const x = (i * 73) % 512, y = (i * 137) % 512, r = 16 + (i % 38);
    g.fillStyle = i % 2 === 0 ? "rgba(255,224,180,0.035)" : "rgba(0,0,0,0.065)";
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  g.strokeStyle = "rgba(15,10,8,0.45)"; g.lineWidth = 10;
  g.strokeRect(5, 5, 502, 502);
  return c;
}

export function makeTileTex(c1 = "#E8DFD1", c2 = "#C9BBAE") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  const sz = 64;
  for (let r = 0; r < 8; r++) {
    for (let col = 0; col < 8; col++) {
      g.fillStyle = (r + col) % 2 === 0 ? c1 : c2;
      g.fillRect(col * sz, r * sz, sz, sz);
      g.strokeStyle = "#2A211B"; g.lineWidth = 3;
      g.strokeRect(col * sz, r * sz, sz, sz);
    }
  }
  return c;
}

export function makeBrickTex(baseHex = "#B8533C", winHex = "#FFE39F") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = baseHex; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "#331912"; g.lineWidth = 5;
  for (let row = 0; row < 12; row++) {
    const y = row * 42;
    g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke();
    const off = (row % 2) * 48;
    for (let col = 0; col < 6; col++) {
      const x = off + col * 96;
      g.fillStyle = (row + col) % 3 === 0 ? "rgba(255,210,180,0.09)" : "rgba(0,0,0,0.08)";
      g.fillRect(x + 2, y + 2, 92, 38);
      g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 42); g.stroke();
    }
  }
  if (winHex) {
    for (let wy of [76, 236]) {
      for (let wx of [74, 294]) {
        g.fillStyle = "#2A1B15"; g.fillRect(wx - 8, wy - 8, 144, 118);
        g.fillStyle = winHex; g.fillRect(wx, wy, 128, 98);
        g.fillStyle = "rgba(255,255,255,0.32)"; g.fillRect(wx + 8, wy + 8, 46, 82);
        g.strokeStyle = "#1A120E"; g.lineWidth = 8;
        g.strokeRect(wx, wy, 128, 98);
        g.beginPath();
        g.moveTo(wx + 64, wy); g.lineTo(wx + 64, wy + 98);
        g.moveTo(wx, wy + 50); g.lineTo(wx + 128, wy + 50);
        g.stroke();
      }
    }
  }
  g.strokeStyle = "#1A120E"; g.lineWidth = 8; g.strokeRect(4, 4, 504, 504);
  return c;
}

export function makeClockTex(mode = "amber") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  const cx = 256, cy = 256, R = 236;
  const grd = g.createRadialGradient(cx, cy, 20, cx, cy, R);
  if (mode === "indigo") {
    grd.addColorStop(0, "#6685FF"); grd.addColorStop(0.65, "#2B3A8A"); grd.addColorStop(1, "#141A42");
  } else {
    grd.addColorStop(0, "#FFF8E3"); grd.addColorStop(0.68, "#F7D488"); grd.addColorStop(1, "#C98A3B");
  }
  g.fillStyle = grd;
  g.beginPath(); g.arc(cx, cy, R, 0, Math.PI * 2); g.fill();
  const ink = mode === "indigo" ? "#0D1026" : "#2D1E12";
  g.strokeStyle = ink; g.lineWidth = 14;
  g.beginPath(); g.arc(cx, cy, R, 0, Math.PI * 2); g.stroke();
  g.lineWidth = 6;
  g.beginPath(); g.arc(cx, cy, R * 0.72, 0, Math.PI * 2); g.stroke();
  for (let i = 0; i < 12; i++) {
    const a = (i * Math.PI) / 6;
    g.lineWidth = i % 3 === 0 ? 10 : 5;
    g.beginPath();
    g.moveTo(cx + Math.cos(a) * (R * 0.58), cy + Math.sin(a) * (R * 0.58));
    g.lineTo(cx + Math.cos(a) * (R * 0.94), cy + Math.sin(a) * (R * 0.94));
    g.stroke();
  }
  g.lineCap = "round"; g.lineWidth = 12;
  g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + 78, cy - 58); g.stroke();
  g.lineWidth = 9;
  g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx - 18, cy - 142); g.stroke();
  g.fillStyle = ink; g.beginPath(); g.arc(cx, cy, 16, 0, Math.PI * 2); g.fill();
  return c;
}

export function makeStrataTex() {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  const bands = [[0, 110, "#5C7A46"], [110, 240, "#C69262"], [240, 380, "#8F5F3B"], [380, 512, "#4B382D"]];
  bands.forEach(([y0, y1, col]) => {
    g.fillStyle = col; g.fillRect(0, y0, 512, y1 - y0);
    g.strokeStyle = "#221711"; g.lineWidth = 6;
    g.beginPath(); g.moveTo(0, y0); g.lineTo(512, y0); g.stroke();
  });
  for (let i = 0; i < 45; i++) {
    g.fillStyle = i % 2 === 0 ? "rgba(255,235,205,0.22)" : "rgba(25,15,10,0.28)";
    g.beginPath();
    g.ellipse((i * 89) % 490 + 12, 130 + ((i * 67) % 360), 10 + (i % 9), 6 + (i % 5), 0.2, 0, Math.PI * 2);
    g.fill();
  }
  return c;
}

export function makeCrateTex(colorHex = "#E59838") {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = colorHex; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "rgba(255,255,255,0.16)"; g.fillRect(14, 14, 228, 54);
  g.fillStyle = "rgba(0,0,0,0.16)"; g.fillRect(14, 186, 228, 56);
  g.strokeStyle = "#19130E"; g.lineWidth = 12; g.strokeRect(8, 8, 240, 240);
  g.fillStyle = "#FDF6E7"; g.fillRect(46, 94, 164, 52);
  g.strokeRect(46, 94, 164, 52);
  g.fillStyle = "#19130E"; g.fillRect(68, 114, 120, 12);
  return c;
}

export function makeBookshelfTex() {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = "#3A2417"; g.fillRect(0, 0, 512, 512);
  const cols = ["#D95D39", "#E59F3A", "#4E9F8B", "#4A6FA5", "#B55D7A", "#D8C39E"];
  for (let shelf = 0; shelf < 4; shelf++) {
    const yBase = (shelf + 1) * 120;
    g.fillStyle = "#24150C"; g.fillRect(12, yBase - 102, 488, 96);
    let x = 22, idx = shelf * 7;
    while (x < 470) {
      const bw = 22 + ((idx * 13) % 18), bh = 68 + ((idx * 19) % 24);
      g.fillStyle = cols[idx % cols.length];
      g.fillRect(x, yBase - 8 - bh, bw, bh);
      g.strokeStyle = "#160E09"; g.lineWidth = 3;
      g.strokeRect(x, yBase - 8 - bh, bw, bh);
      x += bw + 4; idx++;
    }
    g.fillStyle = "#5C3A24"; g.fillRect(8, yBase - 8, 496, 14);
    g.strokeStyle = "#160E09"; g.lineWidth = 4; g.strokeRect(8, yBase - 8, 496, 14);
  }
  return c;
}

export function makeSignTex(title = "CAFE", sub = "", bgHex = "#231B18", fgHex = "#FFF8E7", accentHex = "#FFC83D") {
  const c = document.createElement("canvas");
  c.width = 512; c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = bgHex; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = accentHex; g.lineWidth = 10; g.strokeRect(14, 14, 484, 228);
  g.strokeStyle = "#14100E"; g.lineWidth = 8; g.strokeRect(6, 6, 500, 244);
  g.fillStyle = fgHex; g.textAlign = "center"; g.textBaseline = "middle";
  g.font = '900 62px "Be Vietnam Pro", Arial, sans-serif';
  g.fillText(title, 256, sub ? 102 : 128, 456);
  if (sub) {
    g.fillStyle = accentHex;
    g.font = '800 40px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText(sub, 256, 178, 456);
  }
  return c;
}

export function makeGlowDotTex() {
  const c = document.createElement("canvas");
  c.width = 64; c.height = 64;
  const g = c.getContext("2d");
  const grd = g.createRadialGradient(32, 32, 2, 32, 32, 30);
  grd.addColorStop(0, "rgba(255,244,196,1)");
  grd.addColorStop(0.45, "rgba(255,198,92,0.65)");
  grd.addColorStop(1, "rgba(255,165,45,0)");
  g.fillStyle = grd; g.fillRect(0, 0, 64, 64);
  return c;
}

/**
 * Dựng khung căn phòng 3D kín 3 mặt tường + sàn + len chân tường + xà gỗ trần (tạo chiều sâu góc tường thật).
 */
export function buildRoom3D(THREE, texFrom, opts = {}) {
  const grp = new THREE.Group();
  const w = opts.width || 8.4, h = opts.height || 6.8, d = opts.depth || 7.6;
  const floorMat = opts.floorMat || new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#543824", "#28170D")) });
  const wallMat = opts.wallMat || new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#362B44", "#1B1526")) });
  const trimMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#2A1A10", "#140B06")) });

  const floor = new THREE.Mesh(new THREE.BoxGeometry(w, 0.2, d), floorMat);
  floor.position.set(0, -0.1, 0); floor.receiveShadow = true;
  const backW = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallMat);
  backW.position.set(0, h / 2, -d / 2); backW.receiveShadow = true;
  const leftW = new THREE.Mesh(new THREE.PlaneGeometry(d, h), wallMat);
  leftW.position.set(-w / 2, h / 2, 0); leftW.rotation.y = Math.PI / 2;
  const rightW = new THREE.Mesh(new THREE.PlaneGeometry(d, h), wallMat);
  rightW.position.set(w / 2, h / 2, 0); rightW.rotation.y = -Math.PI / 2;

  // Len chân tường & xà gỗ tạo đường실 viền kiến trúc hội họa
  const baseBack = new THREE.Mesh(new THREE.BoxGeometry(w, 0.22, 0.12), trimMat);
  baseBack.position.set(0, 0.11, -d / 2 + 0.06);
  const cornerL = new THREE.Mesh(new THREE.BoxGeometry(0.24, h, 0.24), trimMat);
  cornerL.position.set(-w / 2 + 0.12, h / 2, -d / 2 + 0.12);
  const cornerR = new THREE.Mesh(new THREE.BoxGeometry(0.24, h, 0.24), trimMat);
  cornerR.position.set(w / 2 - 0.12, h / 2, -d / 2 + 0.12);
  const beam = new THREE.Mesh(new THREE.BoxGeometry(w, 0.28, 0.32), trimMat);
  beam.position.set(0, h - 1.35, -d / 4);
  grp.add(floor, backW, leftW, rightW, baseBack, cornerL, cornerR, beam);
  return grp;
}

export function makeTable3D(THREE, topMat, legMat, w = 2.9, h = 1.02, d = 1.3) {
  const grp = new THREE.Group();
  const top = new THREE.Mesh(new THREE.BoxGeometry(w, 0.14, d), topMat);
  top.position.y = h; top.castShadow = true; top.receiveShadow = true;
  const apron = new THREE.Mesh(new THREE.BoxGeometry(w * 0.88, h * 0.62, 0.08), topMat);
  apron.position.set(0, h * 0.62, d * 0.42);
  const ox = w * 0.44, oz = d * 0.40;
  [[-ox, -oz], [ox, -oz], [-ox, oz], [ox, oz]].forEach(([lx, lz]) => {
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.14, h, 0.14), legMat);
    leg.position.set(lx, h / 2, lz); leg.castShadow = true;
    grp.add(leg);
  });
  grp.add(top, apron);
  return grp;
}

export function makeCup3D(THREE, radius = 0.16, height = 0.36, cupHex = "#F5EFE6", sleeveHex = "#C97A40") {
  const grp = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 1.12, radius * 0.86, height, 20),
    new THREE.MeshLambertMaterial({ color: cupHex })
  );
  body.position.y = height / 2;
  const sleeve = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 1.06, radius * 0.95, height * 0.42, 20),
    new THREE.MeshLambertMaterial({ color: sleeveHex })
  );
  sleeve.position.y = height * 0.48;
  const lid = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 1.18, radius * 1.16, 0.06, 20),
    new THREE.MeshLambertMaterial({ color: "#221A16" })
  );
  lid.position.y = height + 0.03;
  grp.add(body, sleeve, lid);
  return grp;
}

/**
 * Nhân vật Flat-Ink Stickman 512x768 biểu cảm có đạo cụ cầm tay (phone, cup, paper, coin).
 */
export function drawStickman(canvas, opts = {}) {
  const g = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  g.clearRect(0, 0, W, H);

  const shirt = opts.shirt || "#E59838";
  const hair = opts.hair || "#7A4B2A";
  const mood = opts.mood || "worried";
  const pose = opts.pose || "stand";
  const prop = opts.prop || "none";
  const t = Number(opts.t || 0);
  const bob = pose === "walk" ? Math.abs(Math.sin(t * 7.5)) * 14 : Math.sin(t * 2.8) * 4;

  const cx = 256, headY = 235 - bob;
  const ink = "#161210";
  g.lineJoin = "round"; g.lineCap = "round";

  // Chân nét mực dày
  const swing = pose === "walk" ? Math.sin(t * 7.5) * 38 : 0;
  g.strokeStyle = ink; g.lineWidth = 16;
  g.beginPath(); g.moveTo(cx - 34, 548 - bob); g.lineTo(cx - 42 - swing, 712); g.stroke();
  g.beginPath(); g.moveTo(cx + 34, 548 - bob); g.lineTo(cx + 42 + swing, 712); g.stroke();
  g.lineWidth = 15;
  g.beginPath(); g.moveTo(cx - 42 - swing, 712); g.lineTo(cx - 74 - swing, 714); g.stroke();
  g.beginPath(); g.moveTo(cx + 42 + swing, 712); g.lineTo(cx + 74 + swing, 714); g.stroke();

  // Thân áo hình thang bo góc có mảng bóng cọ sơn
  g.fillStyle = shirt; g.strokeStyle = ink; g.lineWidth = 12;
  g.beginPath();
  g.moveTo(cx - 64, 348 - bob);
  g.quadraticCurveTo(cx, 334 - bob, cx + 64, 348 - bob);
  g.lineTo(cx + 82, 548 - bob);
  g.quadraticCurveTo(cx, 562 - bob, cx - 82, 548 - bob);
  g.closePath();
  g.fill();
  g.save(); g.clip();
  g.fillStyle = "rgba(0,0,0,0.16)";
  g.fillRect(cx + 22, 330 - bob, 80, 240);
  g.restore();
  g.stroke();

  // Nhãn trắng nhỏ trước ngực chuẩn chất Rick's Clips
  g.fillStyle = "#FDF8EE"; g.lineWidth = 6;
  g.beginPath(); g.roundRect(cx - 48, 396 - bob, 44, 24, 6); g.fill(); g.stroke();

  // Đôi tay & đạo cụ theo tư thế diễn xuất
  g.strokeStyle = ink; g.lineWidth = 15;
  let handX = cx + 98, handY = 505 - bob;
  if (pose === "head_clutch") {
    const tr = Math.sin(t * 18) * 3;
    g.beginPath(); g.moveTo(cx - 66, 378 - bob); g.quadraticCurveTo(cx - 145, 300 - bob, cx - 98 + tr, 215 - bob); g.stroke();
    g.beginPath(); g.moveTo(cx + 66, 378 - bob); g.quadraticCurveTo(cx + 145, 300 - bob, cx + 98 - tr, 215 - bob); g.stroke();
  } else if (pose === "stretch_win") {
    const wv = Math.sin(t * 5) * 10;
    g.beginPath(); g.moveTo(cx - 66, 378 - bob); g.quadraticCurveTo(cx - 135, 290 - bob, cx - 118, 195 - bob + wv); g.stroke();
    g.beginPath(); g.moveTo(cx + 66, 378 - bob); g.quadraticCurveTo(cx + 135, 290 - bob, cx + 118, 195 - bob - wv); g.stroke();
    handX = cx + 118; handY = 195 - bob - wv;
  } else if (pose === "point_right") {
    const pt = Math.sin(t * 4.5) * 8;
    g.beginPath(); g.moveTo(cx - 68, 380 - bob); g.quadraticCurveTo(cx - 108, 448 - bob, cx - 92, 512 - bob); g.stroke();
    g.beginPath(); g.moveTo(cx + 66, 376 - bob); g.quadraticCurveTo(cx + 125, 362 - bob, cx + 168, 344 - bob + pt); g.stroke();
    handX = cx + 168; handY = 344 - bob + pt;
  } else if (pose === "hold_prop" || prop !== "none") {
    const hd = Math.sin(t * 3.8) * 6;
    g.beginPath(); g.moveTo(cx - 68, 380 - bob); g.quadraticCurveTo(cx - 110, 446 - bob, cx - 92, 510 - bob); g.stroke();
    g.beginPath(); g.moveTo(cx + 66, 380 - bob); g.quadraticCurveTo(cx + 122, 428 - bob, cx + 118, 392 - bob + hd); g.stroke();
    handX = cx + 122; handY = 386 - bob + hd;
  } else if (pose === "write_desk") {
    const pen = Math.sin(t * 10) * 12;
    g.beginPath(); g.moveTo(cx - 66, 382 - bob); g.quadraticCurveTo(cx - 110, 445 - bob, cx - 45, 472 - bob); g.stroke();
    g.beginPath(); g.moveTo(cx + 66, 382 - bob); g.quadraticCurveTo(cx + 115, 445 - bob, cx + 38 + pen, 476 - bob); g.stroke();
  } else {
    const armSw = pose === "walk" ? -swing * 0.9 : Math.sin(t * 3.2) * 12;
    g.beginPath(); g.moveTo(cx - 68, 378 - bob); g.quadraticCurveTo(cx - 112, 445 - bob, cx - 96 + armSw, 512 - bob); g.stroke();
    g.beginPath(); g.moveTo(cx + 68, 378 - bob); g.quadraticCurveTo(cx + 112, 445 - bob, cx + 96 - armSw, 512 - bob); g.stroke();
  }

  // Vẽ đạo cụ cầm tay nét mực (nếu có)
  if (prop === "phone") {
    g.fillStyle = "#243B6B"; g.strokeStyle = ink; g.lineWidth = 8;
    g.beginPath(); g.roundRect(handX - 18, handY - 46, 42, 68, 8); g.fill(); g.stroke();
    g.fillStyle = "#8BE9FD"; g.fillRect(handX - 10, handY - 36, 26, 46);
  } else if (prop === "cup") {
    g.fillStyle = "#FDF8EE"; g.strokeStyle = ink; g.lineWidth = 8;
    g.beginPath(); g.moveTo(handX - 22, handY - 38); g.lineTo(handX + 22, handY - 38);
    g.lineTo(handX + 16, handY + 22); g.lineTo(handX - 16, handY + 22); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#C97A40"; g.fillRect(handX - 18, handY - 16, 36, 18); g.strokeRect(handX - 18, handY - 16, 36, 18);
  } else if (prop === "paper") {
    g.fillStyle = "#FFFDF7"; g.strokeStyle = ink; g.lineWidth = 7;
    g.beginPath(); g.roundRect(handX - 24, handY - 44, 56, 68, 6); g.fill(); g.stroke();
    g.lineWidth = 5;
    g.beginPath(); g.moveTo(handX - 12, handY - 24); g.lineTo(handX + 20, handY - 24);
    g.moveTo(handX - 12, handY - 8); g.lineTo(handX + 16, handY - 8); g.stroke();
  } else if (prop === "coin") {
    g.fillStyle = "#FFC83D"; g.strokeStyle = ink; g.lineWidth = 8;
    g.beginPath(); g.arc(handX + 6, handY - 14, 24, 0, Math.PI * 2); g.fill(); g.stroke();
  }

  // Chỏm tóc nâu dựng phía trên đỉnh đầu
  g.fillStyle = hair; g.strokeStyle = ink; g.lineWidth = 11;
  g.beginPath();
  g.moveTo(cx - 62, headY - 88);
  g.lineTo(cx - 46, headY - 148);
  g.lineTo(cx - 8, headY - 118);
  g.lineTo(cx + 18, headY - 156);
  g.lineTo(cx + 42, headY - 116);
  g.lineTo(cx + 68, headY - 136);
  g.lineTo(cx + 62, headY - 82);
  g.closePath();
  g.fill(); g.stroke();

  // Đầu tròn màu kem ấm (vẽ lại elip sau g.restore() để không viền nhầm vòng bóng má)
  g.fillStyle = "#FDF3DF"; g.strokeStyle = ink; g.lineWidth = 12;
  g.beginPath(); g.ellipse(cx, headY, 108, 102, 0, 0, Math.PI * 2); g.fill();
  g.save(); g.clip();
  g.fillStyle = "rgba(215,155,95,0.16)";
  g.beginPath(); g.arc(cx + 46, headY + 22, 95, 0, Math.PI * 2); g.fill();
  g.restore();
  g.strokeStyle = ink; g.lineWidth = 12;
  g.beginPath(); g.ellipse(cx, headY, 108, 102, 0, 0, Math.PI * 2); g.stroke();

  // Đôi mắt bầu dục lớn chạm nhau đặc trưng Rick's Clips
  const blink = (t % 3.4) > 3.26;
  const lookX = (opts.lookDir || 0) * 8 + Math.sin(t * 2.1) * 5;
  const lookY = mood === "tired" ? 6 : 0;
  if (blink) {
    g.strokeStyle = ink; g.lineWidth = 9;
    g.beginPath(); g.moveTo(cx - 58, headY - 10); g.lineTo(cx - 6, headY - 10); g.stroke();
    g.beginPath(); g.moveTo(cx + 6, headY - 10); g.lineTo(cx + 58, headY - 10); g.stroke();
  } else {
    g.fillStyle = "#FFFFFF"; g.strokeStyle = ink; g.lineWidth = 8;
    g.beginPath(); g.ellipse(cx - 28, headY - 12, 29, 36, -0.05, 0, Math.PI * 2); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(cx + 28, headY - 12, 29, 36, 0.05, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = ink;
    const pr = mood === "shocked" ? 7 : 9;
    g.beginPath(); g.arc(cx - 24 + lookX, headY - 10 + lookY, pr, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(cx + 24 + lookX, headY - 10 + lookY, pr, 0, Math.PI * 2); g.fill();

    g.strokeStyle = ink; g.lineWidth = 7;
    if (mood === "worried" || mood === "tired") {
      g.beginPath(); g.moveTo(cx - 56, headY - 52); g.lineTo(cx - 12, headY - 62); g.stroke();
      g.beginPath(); g.moveTo(cx + 56, headY - 52); g.lineTo(cx + 12, headY - 62); g.stroke();
      if (mood === "tired") {
        g.lineWidth = 4; g.strokeStyle = "rgba(22,18,16,0.45)";
        g.beginPath(); g.arc(cx - 28, headY + 18, 22, 0.2, Math.PI - 0.2); g.stroke();
        g.beginPath(); g.arc(cx + 28, headY + 18, 22, 0.2, Math.PI - 0.2); g.stroke();
      }
    } else if (mood === "happy" || mood === "smug") {
      g.beginPath(); g.arc(cx - 28, headY - 46, 22, Math.PI + 0.3, -0.3); g.stroke();
      g.beginPath(); g.arc(cx + 28, headY - 46, 22, Math.PI + 0.3, -0.3); g.stroke();
    } else if (mood === "shocked") {
      g.beginPath(); g.moveTo(cx - 54, headY - 64); g.lineTo(cx - 10, headY - 68); g.stroke();
      g.beginPath(); g.moveTo(cx + 54, headY - 64); g.lineTo(cx + 10, headY - 68); g.stroke();
    }
  }

  g.strokeStyle = ink; g.lineWidth = 8; g.fillStyle = "#591C1C";
  if (mood === "happy") {
    g.beginPath(); g.arc(cx, headY + 34, 28, 0.15, Math.PI - 0.15); g.stroke();
  } else if (mood === "smug") {
    g.beginPath(); g.moveTo(cx - 18, headY + 46); g.quadraticCurveTo(cx + 10, headY + 56, cx + 32, headY + 34); g.stroke();
  } else if (mood === "shocked") {
    g.beginPath(); g.ellipse(cx, headY + 48, 16, 22, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  } else if (mood === "worried" || mood === "tired") {
    g.beginPath(); g.arc(cx, headY + 64, 24, Math.PI + 0.25, -0.25); g.stroke();
  } else {
    g.beginPath(); g.moveTo(cx - 18, headY + 48); g.lineTo(cx + 18, headY + 46); g.stroke();
  }
}

export function drawHudOverlay(hud, W, H, TOTAL, CAPS, t) {
  hud.clearRect(0, 0, W, H);
  const vig = hud.createRadialGradient(W * 0.5, H * 0.45, W * 0.34, W * 0.5, H * 0.5, H * 0.62);
  vig.addColorStop(0, "rgba(0,0,0,0)");
  vig.addColorStop(1, "rgba(8,6,14,0.46)");
  hud.fillStyle = vig; hud.fillRect(0, 0, W, H);

  let cap = null;
  for (let i = 0; i < CAPS.length; i++) {
    if (t >= CAPS[i].s && t < CAPS[i].e) { cap = CAPS[i]; break; }
  }
  if (cap && cap.t) {
    const age = Math.max(0, t - cap.s);
    const pop = age < 0.11 ? (0.84 + (age / 0.11) * 0.21) : (age < 0.18 ? (1.05 - ((age - 0.11) / 0.07) * 0.05) : 1.0);
    hud.save();
    hud.translate(W * 0.5, 1368);
    hud.scale(pop, pop);
    hud.font = '900 56px "Be Vietnam Pro", Arial, sans-serif';
    hud.textBaseline = "middle"; hud.lineJoin = "round"; hud.lineCap = "round";

    const fullTxt = cap.t;
    const kw = (cap.kw || "").trim().toLowerCase();
    const words = fullTxt.split(" ");
    const widths = words.map((w) => hud.measureText(w + " ").width);
    const rawW = widths.reduce((a, b) => a + b, 0) - hud.measureText(" ").width;
    const totalW = Math.min(820, rawW);

    const padX = 28, padY = 44;
    hud.fillStyle = "rgba(16, 13, 22, 0.78)";
    hud.strokeStyle = "#120E0C"; hud.lineWidth = 6;
    hud.beginPath(); hud.roundRect(-totalW / 2 - padX, -padY, totalW + padX * 2, padY * 2, 22);
    hud.fill(); hud.stroke();

    const fullLow = fullTxt.toLowerCase();
    const kwStart = kw ? fullLow.indexOf(kw) : -1;
    const kwEnd = kwStart >= 0 ? kwStart + kw.length : -1;
    const scaleFit = rawW > 820 ? (810 / rawW) : 1.0;
    hud.scale(scaleFit, scaleFit);
    let curX = -rawW / 2, charPos = 0;

    words.forEach((w, idx) => {
      const wStart = charPos, wEnd = charPos + w.length;
      const isHl = (kwStart >= 0 && wStart < kwEnd && wEnd > kwStart)
                || (kw && kw.split(" ").includes(w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "")));
      hud.fillStyle = "#120E0C"; hud.fillText(w, curX + 4, 6);
      hud.strokeStyle = "#120E0C"; hud.lineWidth = 11; hud.strokeText(w, curX, 0);
      hud.fillStyle = isHl ? "#FFC83D" : "#FFFDF7"; hud.fillText(w, curX, 0);
      curX += widths[idx]; charPos += w.length + 1;
    });
    hud.restore();
  }

  let iris = 1.0;
  if (t < 0.42) iris = Math.max(0.02, t / 0.42);
  else if (TOTAL - t < 0.42) iris = Math.max(0.0, (TOTAL - t) / 0.42);
  if (iris < 0.999) {
    const easeR = (1 - Math.pow(1 - iris, 3)) * Math.hypot(W, H) * 0.58;
    hud.save();
    hud.fillStyle = "#100D16";
    hud.beginPath(); hud.rect(0, 0, W, H); hud.arc(W * 0.5, H * 0.46, Math.max(1, easeR), 0, Math.PI * 2, true);
    hud.fill("evenodd");
    hud.strokeStyle = "#161210"; hud.lineWidth = 14;
    hud.beginPath(); hud.arc(W * 0.5, H * 0.46, Math.max(1, easeR), 0, Math.PI * 2); hud.stroke();
    hud.restore();
  }
}
"""


def write_painted_kit_js(dst_path) -> None:
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text(PAINTED_KIT_JS.strip() + "\n", encoding="utf-8")
