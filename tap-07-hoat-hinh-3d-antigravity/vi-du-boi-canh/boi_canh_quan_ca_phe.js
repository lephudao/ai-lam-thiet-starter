// Tập 7 · Bối cảnh 3D riêng cho câu chuyện: Hiệu ứng Chim Mồi trong Quán Cà Phê (Decoy Effect).
// Thiết kế mới 100% bằng hình học Three.js + chất liệu sơn cọ Canvas2D offline (chuẩn 1-of-1 Rick's Clips).

export function buildCustomWorlds(THREE, kit) {
  const {
    texFrom, buildRoom3D, makeTable3D, makeCup3D,
    makeWoodTex, makePlasterTex, makeTileTex, makeSignTex, makeBookshelfTex
  } = kit;

  const darkWalnutMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#362115", "#180D07")) });
  const honeyOakMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#6B462B", "#331E10")) });
  const counterTopMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#8A5A36", "#422714")) });
  const brassMat = new THREE.MeshLambertMaterial({ color: "#E5A93C", emissive: "#5A3A08", emissiveIntensity: 0.25 });
  const goldMat = new THREE.MeshLambertMaterial({ color: "#FFC83D", emissive: "#7A520A", emissiveIntensity: 0.32 });
  const inkMat = new THREE.MeshLambertMaterial({ color: "#1A1310" });

  // Bảng menu phấn 3 cột S / M (Mồi) / L cho quầy cà phê
  function makeMenuBoardTex() {
    const c = document.createElement("canvas");
    c.width = 768; c.height = 384;
    const g = c.getContext("2d");
    g.fillStyle = "#1E1916"; g.fillRect(0, 0, 768, 384);
    g.strokeStyle = "#C98A3B"; g.lineWidth = 12; g.strokeRect(14, 14, 740, 356);
    g.strokeStyle = "#120D0B"; g.lineWidth = 8; g.strokeRect(6, 6, 756, 372);

    g.fillStyle = "#FFF8E7"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = '900 44px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("MENU CÀ PHÊ SÁNG", 384, 58);

    const cols = [
      { x: 142, name: "NHỎ (S)", price: "35K", tag: "Vừa đủ", bg: "#2C2420", border: "#8D7B6F", fg: "#EDE4D5" },
      { x: 384, name: "VỪA (M)", price: "55K", tag: "CHIM MỒI", bg: "#3B2219", border: "#E06D44", fg: "#FFD4B8" },
      { x: 626, name: "LỚN (L)", price: "60K", tag: "CHỈ +5K ★", bg: "#3D2E14", border: "#FFC83D", fg: "#FFFDF5" },
    ];
    cols.forEach((col) => {
      g.fillStyle = col.bg;
      g.beginPath(); g.roundRect(col.x - 104, 98, 208, 248, 16); g.fill();
      g.strokeStyle = col.border; g.lineWidth = col.price === "60K" ? 9 : 6;
      g.beginPath(); g.roundRect(col.x - 104, 98, 208, 248, 16); g.stroke();

      g.fillStyle = col.fg;
      g.font = '800 32px "Be Vietnam Pro", Arial, sans-serif';
      g.fillText(col.name, col.x, 144);

      g.fillStyle = col.price === "60K" ? "#FFC83D" : col.fg;
      g.font = '900 64px "Be Vietnam Pro", Arial, sans-serif';
      g.fillText(col.price, col.x, 224);

      g.fillStyle = col.border;
      g.beginPath(); g.roundRect(col.x - 82, 282, 164, 42, 10); g.fill();
      g.fillStyle = "#18120E";
      g.font = '900 24px "Be Vietnam Pro", Arial, sans-serif';
      g.fillText(col.tag, col.x, 304);
    });
    return c;
  }

  // Bảng phân tích bài toán lợi nhuận trong khoang thu ngân
  function makeLedgerBoardTex() {
    const c = document.createElement("canvas");
    c.width = 768; c.height = 360;
    const g = c.getContext("2d");
    g.fillStyle = "#12241F"; g.fillRect(0, 0, 768, 360);
    g.strokeStyle = "#FFC83D"; g.lineWidth = 12; g.strokeRect(14, 14, 740, 332);
    g.strokeStyle = "#09120F"; g.lineWidth = 8; g.strokeRect(6, 6, 756, 348);

    g.fillStyle = "#FFF8E7"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = '900 42px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("BÀI TOÁN LỜI RÒNG CỦA QUÁN", 384, 62);

    g.textAlign = "left";
    g.fillStyle = "#B8E4D4"; g.font = '800 32px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("VỐN THÊM SỮA & BỘT:", 54, 152);
    g.fillStyle = "#4E9F8B"; g.fillRect(435, 126, 86, 50);
    g.strokeStyle = "#09120F"; g.lineWidth = 6; g.strokeRect(435, 126, 86, 50);
    g.fillStyle = "#FFFDF7"; g.font = '900 34px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("3K", 540, 152);

    g.fillStyle = "#FFE6A3"; g.font = '800 32px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("BẠN RÚT VÍ TRẢ THÊM:", 54, 258);
    g.fillStyle = "#FFC83D"; g.fillRect(435, 226, 268, 62);
    g.strokeStyle = "#09120F"; g.lineWidth = 6; g.strokeRect(435, 226, 268, 62);
    g.fillStyle = "#18120E"; g.textAlign = "center"; g.font = '900 42px "Be Vietnam Pro", Arial, sans-serif';
    g.fillText("+25K LỜI!", 569, 258);
    return c;
  }

  // Hàm phụ: đóng khung gỗ cho biển hiệu phẳng hướng mặt +Z (không bao giờ lật ngược chữ)
  function makeFramedBoard(texCanvas, w, h, frameMat) {
    const grp = new THREE.Group();
    const back = new THREE.Mesh(new THREE.BoxGeometry(w + 0.18, h + 0.18, 0.12), frameMat);
    back.castShadow = true;
    const face = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ map: texFrom(texCanvas) })
    );
    face.position.z = 0.068;
    grp.add(back, face);
    return grp;
  }

  // =========================================================================
  // 1. QUẦY PHA CHẾ CÀ PHÊ SÀN GẠCH CARO & BẢNG GIÁ ĐÈN VÀNG (cafe_menu_bar)
  // =========================================================================
  const cafeBarGrp = buildRoom3D(THREE, texFrom, {
    width: 8.8, height: 7.0, depth: 7.6,
    floorMat: new THREE.MeshLambertMaterial({ map: texFrom(makeTileTex("#F2E7D3", "#3E2D23")) }),
    wallMat: new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#593A2A", "#261710")) }),
  });

  const menuBoard = makeFramedBoard(makeMenuBoardTex(), 2.76, 1.38, darkWalnutMat);
  menuBoard.position.set(0.02, 3.42, -3.66);
  cafeBarGrp.add(menuBoard);

  // Quầy máy pha Espresso phía sau & kệ hũ hạt cà phê
  const backBar = makeTable3D(THREE, darkWalnutMat, darkWalnutMat, 3.5, 0.94, 0.82);
  backBar.position.set(0.0, 0, -2.85);
  const espBody = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.62, 0.52), new THREE.MeshLambertMaterial({ color: "#B83B2A" }));
  espBody.position.set(-0.98, 1.32, -2.82); espBody.castShadow = true;
  const espTop = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.42, 0.14, 20), brassMat);
  espTop.position.set(-0.98, 1.68, -2.82);
  const espGauge = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.06, 16), goldMat);
  espGauge.rotation.x = Math.PI / 2; espGauge.position.set(-0.98, 1.38, -2.54);
  cafeBarGrp.add(backBar, espBody, espTop, espGauge);

  for (let j = 0; j < 3; j++) {
    const jar = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.34, 16), new THREE.MeshLambertMaterial({ color: "#D7B38C" }));
    jar.position.set(0.75 + j * 0.36, 1.18, -2.82);
    const jarLid = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.07, 16), darkWalnutMat);
    jarLid.position.set(0.75 + j * 0.36, 1.38, -2.82);
    cafeBarGrp.add(jar, jarLid);
  }

  // Đèn thả trần Edison ánh vàng ấm
  const pendantBulbs = [];
  [-0.95, 0.15, 1.15].forEach((lx) => {
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.35, 8), inkMat);
    cord.position.set(lx, 5.15, -1.55);
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.26, 20), darkWalnutMat);
    shade.position.set(lx, 4.46, -1.55);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 16), new THREE.MeshBasicMaterial({ color: "#FFE59E" }));
    bulb.position.set(lx, 4.32, -1.55);
    const cone = new THREE.Mesh(
      new THREE.ConeGeometry(1.05, 3.4, 20, 1, true),
      new THREE.MeshBasicMaterial({ color: "#FFD27D", transparent: true, opacity: 0.10, side: THREE.DoubleSide, depthWrite: false })
    );
    cone.position.set(lx, 2.65, -1.55);
    cafeBarGrp.add(cord, shade, bulb, cone);
    pendantBulbs.push(bulb);
  });

  // Quầy trưng bày 3 ly S / M / L đặt lệch phải để không che diễn viên đứng tiền cảnh bên trái
  const frontCounter = makeTable3D(THREE, counterTopMat, darkWalnutMat, 1.96, 0.84, 0.92);
  frontCounter.position.set(0.30, 0, -0.68);
  cafeBarGrp.add(frontCounter);

  const cupSpecs = [
    { x: -0.18, r: 0.105, h: 0.22, cup: "#F5EFE6", slv: "#8D6E63", lbl: "S · 35K", bg: "#2B221E", ac: "#D8C3A5" },
    { x: 0.30,  r: 0.145, h: 0.33, cup: "#FFE8C2", slv: "#D95D39", lbl: "M · 55K", bg: "#3D1F16", ac: "#FF8A5B" },
    { x: 0.78,  r: 0.185, h: 0.44, cup: "#FFFDF7", slv: "#E59838", lbl: "L · 60K", bg: "#3B2C10", ac: "#FFC83D" },
  ];
  const barCups = [];
  cupSpecs.forEach((cs) => {
    const cupMesh = makeCup3D(THREE, cs.r, cs.h, cs.cup, cs.slv);
    cupMesh.position.set(cs.x, 0.91, -0.52);
    const tag = new THREE.Mesh(
      new THREE.PlaneGeometry(0.48, 0.25),
      new THREE.MeshBasicMaterial({ map: texFrom(makeSignTex(cs.lbl, "", cs.bg, "#FFF8E7", cs.ac)) })
    );
    tag.position.set(cs.x, 0.62, -0.20);
    cafeBarGrp.add(cupMesh, tag);
    barCups.push(cupMesh);
  });

  // =========================================================================
  // 2. GÓC BÀN GỖ ẤM CỬA SỔ NẮNG — KHÁCH CẦM LY LỚN ĐẮC Ý (cozy_mug_table)
  // =========================================================================
  const cozyTableGrp = buildRoom3D(THREE, texFrom, {
    width: 8.4, height: 6.8, depth: 7.2,
    floorMat: honeyOakMat,
    wallMat: new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#704B34", "#332015")) }),
  });

  // Cửa sổ nắng vàng ấm bên phải & tia nắng xiên
  const winFrame = new THREE.Mesh(new THREE.BoxGeometry(1.72, 2.75, 0.14), darkWalnutMat);
  winFrame.position.set(0.95, 3.22, -3.50);
  const winGlass = new THREE.Mesh(new THREE.PlaneGeometry(1.50, 2.52), new THREE.MeshBasicMaterial({ color: "#FFF0B8" }));
  winGlass.position.set(0.95, 3.22, -3.42);
  const winBarV = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.52, 0.06), darkWalnutMat);
  winBarV.position.set(0.95, 3.22, -3.40);
  const winBarH = new THREE.Mesh(new THREE.BoxGeometry(1.50, 0.08, 0.06), darkWalnutMat);
  winBarH.position.set(0.95, 3.22, -3.40);
  const sunBeam = new THREE.Mesh(
    new THREE.ConeGeometry(2.05, 5.8, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: "#FFE291", transparent: true, opacity: 0.15, side: THREE.DoubleSide, depthWrite: false })
  );
  sunBeam.position.set(0.58, 2.05, -1.45); sunBeam.rotation.set(0.36, 0, 0.34);

  // Tranh treo tường bên trái nằm gọn trong khung 9:16 & kệ sách góc quán
  const wallPoster = makeFramedBoard(
    makeSignTex("THÊM CÓ 5K?", "ẢO GIÁC LỜI TO!", "#281A13", "#FFF8E7", "#FFC83D"),
    1.44, 0.74, darkWalnutMat
  );
  wallPoster.position.set(-0.50, 3.35, -3.44);

  const cafeShelf = new THREE.Mesh(new THREE.BoxGeometry(1.65, 3.5, 0.42), new THREE.MeshLambertMaterial({ map: texFrom(makeBookshelfTex()) }));
  cafeShelf.position.set(-2.65, 1.75, -2.95);

  // Chậu cây xanh trang trí góc quán
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.22, 0.52, 16), new THREE.MeshLambertMaterial({ color: "#B85B38" }));
  pot.position.set(-1.35, 0.26, -2.15);
  const bush1 = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 16), new THREE.MeshLambertMaterial({ color: "#3F7D4C" }));
  bush1.position.set(-1.35, 0.82, -2.15);
  const bush2 = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 16), new THREE.MeshLambertMaterial({ color: "#52995E" }));
  bush2.position.set(-1.18, 1.15, -2.05);

  // Bàn gỗ tròn thấp (cao 0.76 < vai nhân vật) đặt bên phải diễn viên
  const roundTop = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.58, 0.10, 24), counterTopMat);
  roundTop.position.set(0.56, 0.74, 0.22); roundTop.castShadow = true;
  const roundStem = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.14, 0.70, 16), darkWalnutMat);
  roundStem.position.set(0.56, 0.35, 0.22);
  const roundBase = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.40, 0.08, 20), darkWalnutMat);
  roundBase.position.set(0.56, 0.04, 0.22);
  const tableBigCup = makeCup3D(THREE, 0.18, 0.42, "#FFFDF7", "#E59838");
  tableBigCup.position.set(0.52, 0.79, 0.24);
  const receipt = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.02, 0.20), new THREE.MeshBasicMaterial({ color: "#FFFDF7" }));
  receipt.position.set(0.78, 0.80, 0.36); receipt.rotation.y = -0.28;

  cozyTableGrp.add(
    winFrame, winGlass, winBarV, winBarH, sunBeam,
    wallPoster, cafeShelf, pot, bush1, bush2,
    roundTop, roundStem, roundBase, tableBigCup, receipt
  );

  // =========================================================================
  // 3. SÂN KHẤU THỰC NGHIỆM ĐẠI HỌC DUKE 1982 — 3 BỤC CỘT GIÁ (decoy_podium_lab)
  // =========================================================================
  const podiumLabGrp = buildRoom3D(THREE, texFrom, {
    width: 9.0, height: 7.2, depth: 7.8,
    floorMat: new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#3D2719", "#1B1009")) }),
    wallMat: new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#242D52", "#101428")) }),
  });

  const dukeBoard = makeFramedBoard(
    makeSignTex("ĐẠI HỌC DUKE · 1982", "55K MỒI ➔ ĐẨY SANG 60K", "#161B33", "#FFF8E7", "#FFC83D"),
    2.66, 1.32, darkWalnutMat
  );
  dukeBoard.position.set(0.02, 3.52, -3.76);
  podiumLabGrp.add(dukeBoard);

  const podDefs = [
    { x: -0.22, h: 0.64, col: "#4A5878", title: "35K", sub: "CỠ NHỎ", cupR: 0.11, cupH: 0.24, slv: "#8D99AE" },
    { x: 0.28,  h: 0.88, col: "#C85A32", title: "55K", sub: "CHIM MỒI", cupR: 0.15, cupH: 0.34, slv: "#E07A5F" },
    { x: 0.78,  h: 1.06, col: "#D99B26", title: "60K", sub: "MỤC TIÊU ★", cupR: 0.19, cupH: 0.46, slv: "#FFC83D" },
  ];
  let targetCupL = null;
  podDefs.forEach((pd) => {
    const pedBox = new THREE.Mesh(
      new THREE.BoxGeometry(0.46, pd.h, 0.68),
      new THREE.MeshLambertMaterial({ color: pd.col })
    );
    pedBox.position.set(pd.x, pd.h / 2, -1.18); pedBox.castShadow = true; pedBox.receiveShadow = true;
    const cap = new THREE.Mesh(new THREE.BoxGeometry(0.50, 0.08, 0.74), darkWalnutMat);
    cap.position.set(pd.x, pd.h + 0.04, -1.18);
    const plaque = new THREE.Mesh(
      new THREE.PlaneGeometry(0.44, 0.26),
      new THREE.MeshBasicMaterial({ map: texFrom(makeSignTex(pd.title, pd.sub, "#18141F", "#FFF8E7", "#FFC83D")) })
    );
    plaque.position.set(pd.x, Math.max(0.44, pd.h * 0.62), -0.83);
    const pCup = makeCup3D(THREE, pd.cupR, pd.cupH, "#FFFDF7", pd.slv);
    pCup.position.set(pd.x, pd.h + 0.08, -1.18);
    if (pd.title === "60K") targetCupL = pCup;
    podiumLabGrp.add(pedBox, cap, plaque, pCup);
  });

  // Đèn rọi spotlight vàng chiếu thẳng vào bục mục tiêu 60K
  const targetSpot = new THREE.Mesh(
    new THREE.ConeGeometry(1.05, 4.8, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: "#FFE082", transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })
  );
  targetSpot.position.set(0.78, 3.15, -1.18);
  podiumLabGrp.add(targetSpot);

  // =========================================================================
  // 4. KHOANG KÉT THU NGÂN & CỘT XU LỜI RÒNG +25K (cashier_profit_vault)
  // =========================================================================
  const vaultGrp = buildRoom3D(THREE, texFrom, {
    width: 8.6, height: 6.8, depth: 7.4,
    floorMat: new THREE.MeshLambertMaterial({ map: texFrom(makeTileTex("#EAE2D0", "#243831")) }),
    wallMat: new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#1E4037", "#0D1F1A")) }),
  });

  const ledgerBoard = makeFramedBoard(makeLedgerBoardTex(), 2.74, 1.32, darkWalnutMat);
  ledgerBoard.position.set(0.0, 3.44, -3.56);
  vaultGrp.add(ledgerBoard);

  // Bục thu ngân thấp ở chính giữa hậu cảnh + máy tính tiền cổ điển bằng đồng
  const cashStand = makeTable3D(THREE, darkWalnutMat, darkWalnutMat, 1.75, 0.74, 0.92);
  cashStand.position.set(0.0, 0, -1.12);
  const regBase = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.24, 0.62), brassMat);
  regBase.position.set(0.0, 0.93, -1.10); regBase.castShadow = true;
  const regBody = new THREE.Mesh(new THREE.BoxGeometry(0.74, 0.36, 0.44), new THREE.MeshLambertMaterial({ color: "#274C43" }));
  regBody.position.set(0.0, 1.22, -1.15);
  const regFlag = makeFramedBoard(
    makeSignTex("+25.000đ", "LỜI RÒNG", "#142620", "#FFC83D", "#FFC83D"),
    0.66, 0.34, brassMat
  );
  regFlag.position.set(0.0, 1.58, -1.14);
  vaultGrp.add(cashStand, regBase, regBody, regFlag);

  // Các chồng đồng xu vàng 3D xếp bên cạnh két thu ngân
  const coinStacks = [];
  const stackPositions = [
    [-0.62, 0.84, -0.98, 5], [0.62, 0.84, -0.98, 7],
    [-0.18, 0.04, 0.12, 4],  [0.18, 0.04, 0.18, 6],
  ];
  stackPositions.forEach(([sx, sy, sz, count]) => {
    for (let cIdx = 0; cIdx < count; cIdx++) {
      const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.065, 20), goldMat);
      coin.position.set(sx, sy + cIdx * 0.07, sz);
      coin.castShadow = true;
      vaultGrp.add(coin);
      coinStacks.push(coin);
    }
  });

  const vaultGlow = new THREE.Mesh(
    new THREE.ConeGeometry(1.5, 4.5, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: "#FFE082", transparent: true, opacity: 0.13, side: THREE.DoubleSide, depthWrite: false })
  );
  vaultGlow.position.set(0.0, 2.85, -1.10);
  vaultGrp.add(vaultGlow);

  return {
    cafe_menu_bar: {
      group: cafeBarGrp,
      bg: "#21150F", fog: ["#21150F", 0.040],
      amb: ["#FFDAB3", 1.12], point: ["#FFB35C", 4.6, 0.25, 2.6, 0.85], dust: true,
      animate(t) {
        barCups[2].rotation.y = Math.sin(t * 2.2) * 0.12;
      },
    },
    cozy_mug_table: {
      group: cozyTableGrp,
      bg: "#2B1B12", fog: ["#2B1B12", 0.038],
      amb: ["#FFE4B8", 1.25], point: ["#FFD166", 4.5, 0.85, 2.4, 0.95], dust: true,
      animate(t) {
        tableBigCup.position.y = 0.79 + Math.abs(Math.sin(t * 2.6)) * 0.025;
      },
    },
    decoy_podium_lab: {
      group: podiumLabGrp,
      bg: "#101428", fog: ["#101428", 0.042],
      amb: ["#9BB0E8", 1.05], point: ["#FFC857", 4.8, 0.95, 2.8, 0.65], dust: true,
      animate(t) {
        if (targetCupL) targetCupL.rotation.y = t * 0.85;
        targetSpot.material.opacity = 0.14 + Math.sin(t * 3.2) * 0.03;
      },
    },
    cashier_profit_vault: {
      group: vaultGrp,
      bg: "#0D1F1A", fog: ["#0D1F1A", 0.040],
      amb: ["#B8E4D4", 1.10], point: ["#FFD166", 4.7, 0.0, 2.5, 0.85], dust: true,
      animate(t) {
        coinStacks.forEach((cn, idx) => {
          cn.rotation.y = t * 1.2 + idx * 0.3;
        });
      },
    },
  };
}
