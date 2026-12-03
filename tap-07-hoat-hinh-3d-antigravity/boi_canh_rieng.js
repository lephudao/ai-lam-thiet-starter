// Tập 7 · Tệp dựng Bối cảnh 3D Riêng theo từng câu chuyện (`boi_canh_rieng.js`).
// Khi đổi sang chủ đề mới (quán cà phê, bệnh viện, ngân hàng, lớp học, tàu ngầm...),
// trợ lý AI chỉ cần viết các hàm bối cảnh 3D mới tại đây (100% bằng code, không tải model ngoài).

export function buildCustomWorlds(THREE, kit) {
  const {
    texFrom, buildRoom3D, makeTable3D, makeWoodTex, makePlasterTex,
    makeClockTex, makeBrickTex, makeStrataTex, makeCrateTex, makeBookshelfTex
  } = kit;

  const woodFloorMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#563924", "#26150B")) });
  const darkTimberMat = new THREE.MeshLambertMaterial({ map: texFrom(makeWoodTex("#2D1C12", "#150B06")) });
  const nightWallMat = new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#312742", "#171222")) });
  const indigoWallMat = new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#1F254D", "#10132B")) });
  const warmWallMat = new THREE.MeshLambertMaterial({ map: texFrom(makePlasterTex("#75533C", "#3E2A1D")) });

  // 1. Gác mái đồng hồ khổng lồ lúc 2 giờ sáng (vàng hổ phách ấm - kín 3 vách tường + xà gỗ)
  function makeClockAttic(mode) {
    const grp = buildRoom3D(THREE, texFrom, {
      width: 8.6, height: 7.2, depth: 7.6,
      floorMat: woodFloorMat,
      wallMat: mode === "indigo" ? indigoWallMat : nightWallMat,
    });
    const clockDisc = new THREE.Mesh(
      new THREE.PlaneGeometry(4.5, 4.5),
      new THREE.MeshBasicMaterial({ map: texFrom(makeClockTex(mode)), transparent: true })
    );
    clockDisc.position.set(0.35, 3.65, -3.68);

    // Đôn gỗ & đèn lồng phát sáng góc phải
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.52, 0.14, 24), woodFloorMat);
    ped.position.set(1.38, 1.16, 0.42); ped.castShadow = true;
    const pedLeg = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.22, 1.16, 16), darkTimberMat);
    pedLeg.position.set(1.38, 0.58, 0.42); pedLeg.castShadow = true;
    const lantern = new THREE.Mesh(
      new THREE.SphereGeometry(0.24, 20, 20),
      new THREE.MeshBasicMaterial({ color: mode === "indigo" ? "#FFB366" : "#FFE59E" })
    );
    lantern.position.set(1.38, 1.42, 0.42);

    // Luồng tia sáng thể tích xuyên từ đồng hồ xuống sàn gỗ
    const godRay = new THREE.Mesh(
      new THREE.ConeGeometry(2.4, 6.6, 28, 1, true),
      new THREE.MeshBasicMaterial({
        color: mode === "indigo" ? "#6D8BFF" : "#FFD480",
        transparent: true, opacity: 0.14, side: THREE.DoubleSide, depthWrite: false
      })
    );
    godRay.position.set(0.35, 2.35, -1.65); godRay.rotation.x = 0.42;

    // Chồng giấy tờ dở dang dưới sàn gác mái
    for (let i = 0; i < 3; i++) {
      const stack = new THREE.Mesh(
        new THREE.BoxGeometry(0.46, 0.12 + i * 0.05, 0.36),
        new THREE.MeshLambertMaterial({ color: "#EDE4D3" })
      );
      stack.position.set(-1.55 + i * 0.38, 0.08, 0.65 + (i % 2) * 0.28);
      stack.rotation.y = (i - 1) * 0.25;
      grp.add(stack);
    }
    grp.add(clockDisc, ped, pedLeg, lantern, godRay);
    return grp;
  }

  // 2. Góc phố gạch đỏ & hàng rào thùng việc chắn ngang 3 nhân vật
  const streetGrp = new THREE.Group();
  const road = new THREE.Mesh(new THREE.BoxGeometry(16, 0.2, 12), new THREE.MeshLambertMaterial({ color: "#555E6B" }));
  road.position.y = -0.1; road.receiveShadow = true;
  const sidewalk = new THREE.Mesh(new THREE.BoxGeometry(16, 0.24, 6.2), new THREE.MeshLambertMaterial({ color: "#DFD7C8" }));
  sidewalk.position.set(0, 0.02, -1.1); sidewalk.receiveShadow = true;
  const cafeBldg = new THREE.Mesh(new THREE.BoxGeometry(4.8, 5.6, 2.2), new THREE.MeshLambertMaterial({ map: texFrom(makeBrickTex("#C45B41")) }));
  cafeBldg.position.set(-2.25, 2.8, -3.7);
  const blueBldg = new THREE.Mesh(new THREE.BoxGeometry(4.4, 6.2, 2.2), new THREE.MeshLambertMaterial({ map: texFrom(makeBrickTex("#476982")) }));
  blueBldg.position.set(2.55, 3.1, -4.0);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.21, 2.1, 12), darkTimberMat);
  trunk.position.set(0.35, 1.05, -2.45);
  const crown = new THREE.Mesh(new THREE.SphereGeometry(1.08, 20, 20), new THREE.MeshLambertMaterial({ color: "#4D9058" }));
  crown.position.set(0.35, 2.65, -2.45);
  streetGrp.add(road, sidewalk, cafeBldg, blueBldg, trunk, crown);

  const crateCols = ["#E59838", "#4E9F8B", "#D95D39", "#5C7CFA", "#B55D7A"];
  const crateLayout = [
    [-1.62, 0.36, 1.18], [-1.56, 0.84, 1.16], [-1.58, 1.32, 1.15],
    [-0.64, 0.36, 1.28], [-0.58, 0.84, 1.26],
    [0.62, 0.36, 1.28],  [0.56, 0.84, 1.25],
    [1.60, 0.36, 1.18],  [1.55, 0.84, 1.16],  [1.58, 1.32, 1.15],
  ];
  const crates = [];
  crateLayout.forEach(([cx, cy, cz], i) => {
    const cm = new THREE.Mesh(
      new THREE.BoxGeometry(0.68, 0.46, 0.68),
      new THREE.MeshLambertMaterial({ map: texFrom(makeCrateTex(crateCols[i % crateCols.length])) })
    );
    cm.position.set(cx, cy, cz); cm.rotation.y = (i % 3 - 1) * 0.14; cm.castShadow = true;
    streetGrp.add(cm); crates.push(cm);
  });

  // 3. Mặt cắt 4 tầng địa chất & giếng chạy ngầm dưới lòng phố
  const shaftGrp = new THREE.Group();
  const strataMat = new THREE.MeshLambertMaterial({ map: texFrom(makeStrataTex()) });
  const earthL = new THREE.Mesh(new THREE.BoxGeometry(4.6, 4.8, 2.2), strataMat);
  earthL.position.set(-3.35, -0.45, 0);
  const earthR = new THREE.Mesh(new THREE.BoxGeometry(4.6, 4.8, 2.2), strataMat);
  earthR.position.set(3.35, -0.45, 0);
  const skyPanel = new THREE.Mesh(new THREE.PlaneGeometry(14, 6.5), new THREE.MeshBasicMaterial({ color: "#72A8E8" }));
  skyPanel.position.set(0, 5.1, -1.4);
  const shaftBack = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 5.0), new THREE.MeshLambertMaterial({ color: "#151422" }));
  shaftBack.position.set(0, -0.45, -1.05);
  const shaftFloor = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.28, 2.2), new THREE.MeshLambertMaterial({ color: "#3A2C24" }));
  shaftFloor.position.set(0, -2.86, 0);
  const shaftBeam = new THREE.Mesh(
    new THREE.CylinderGeometry(0.36, 0.96, 4.9, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: "#E0F2FE", transparent: true, opacity: 0.24, side: THREE.DoubleSide, depthWrite: false })
  );
  shaftBeam.position.set(0, -0.35, 0.05);
  const topHouse1 = new THREE.Mesh(new THREE.BoxGeometry(1.95, 2.15, 1.6), new THREE.MeshLambertMaterial({ map: texFrom(makeBrickTex("#C85A44")) }));
  topHouse1.position.set(-2.15, 3.02, -0.2);
  const topHouse2 = new THREE.Mesh(new THREE.BoxGeometry(1.95, 2.45, 1.6), new THREE.MeshLambertMaterial({ map: texFrom(makeBrickTex("#3F6A9E")) }));
  topHouse2.position.set(2.15, 3.17, -0.2);
  const rimL = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.42, 1.7), darkTimberMat);
  rimL.position.set(-1.12, 2.02, 0.1);
  const rimR = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.42, 1.7), darkTimberMat);
  rimR.position.set(1.12, 2.02, 0.1);
  shaftGrp.add(skyPanel, earthL, earthR, shaftBack, shaftFloor, shaftBeam, topHouse1, topHouse2, rimL, rimR);

  // 4. Phòng học gỗ ấm 3 vách kín, kệ sách, bàn có chân & nắng sớm chiếu qua cửa sổ
  const studyGrp = buildRoom3D(THREE, texFrom, {
    width: 8.4, height: 6.8, depth: 7.2,
    floorMat: woodFloorMat,
    wallMat: warmWallMat,
  });
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(2.6, 4.1, 0.55), new THREE.MeshLambertMaterial({ map: texFrom(makeBookshelfTex()) }));
  shelf.position.set(-1.85, 2.05, -3.15); shelf.castShadow = true;
  const sunWin = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 3.3), new THREE.MeshBasicMaterial({ color: "#FFF3C4" }));
  sunWin.position.set(1.75, 3.15, -3.52);
  const sunRay = new THREE.Mesh(
    new THREE.ConeGeometry(2.2, 6.0, 24, 1, true),
    new THREE.MeshBasicMaterial({ color: "#FFE394", transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })
  );
  sunRay.position.set(0.85, 2.0, -1.35); sunRay.rotation.set(0.35, 0, 0.42);
  const desk = makeTable3D(THREE, darkTimberMat, darkTimberMat, 3.0, 1.02, 1.32);
  desk.position.set(0, 0, 0.88);
  const paper = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.03, 0.56), new THREE.MeshBasicMaterial({ color: "#FDF9F0" }));
  paper.position.set(-0.32, 1.11, 0.94); paper.rotation.y = 0.14;
  const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.24, 0.08, 18), darkTimberMat);
  lampBase.position.set(0.92, 1.13, 0.86);
  const lampStem = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.50, 12), darkTimberMat);
  lampStem.position.set(0.92, 1.38, 0.86);
  const lampShade = new THREE.Mesh(
    new THREE.ConeGeometry(0.28, 0.32, 20),
    new THREE.MeshLambertMaterial({ color: "#FFD166", emissive: "#E59838", emissiveIntensity: 0.65 })
  );
  lampShade.position.set(0.86, 1.65, 0.88); lampShade.rotation.z = 0.28;
  studyGrp.add(shelf, sunWin, sunRay, desk, paper, lampBase, lampStem, lampShade);

  return {
    clocktower_amber: {
      group: makeClockAttic("amber"),
      bg: "#1A1423", fog: ["#1A1423", 0.045],
      amb: ["#B89472", 0.95], point: ["#FFA94D", 4.8, 1.35, 1.6, 0.55], dust: true,
    },
    clocktower_indigo: {
      group: makeClockAttic("indigo"),
      bg: "#0F1229", fog: ["#0F1229", 0.048],
      amb: ["#6478E6", 0.88], point: ["#FF8438", 4.4, 1.25, 1.5, 0.6], dust: true,
    },
    street_bottleneck: {
      group: streetGrp,
      bg: "#88C6E6", fog: ["#88C6E6", 0.025],
      amb: ["#FFF8EC", 1.4], point: ["#FFE3A3", 0.8, 0, 3.0, 2.0], dust: false,
      animate(t) { crates.forEach((cm, i) => { cm.rotation.z = Math.sin(t * 3 + i) * 0.022; }); },
    },
    underground_shaft: {
      group: shaftGrp,
      bg: "#1B2848", fog: ["#1B2848", 0.032],
      amb: ["#9BB5E0", 1.15], point: ["#BAE6FD", 3.4, 0, -0.9, 0.9], dust: true,
    },
    study_sunrise: {
      group: studyGrp,
      bg: "#38261D", fog: ["#38261D", 0.04],
      amb: ["#FFE4B5", 1.25], point: ["#FFD166", 4.6, 0.78, 1.88, 0.95], dust: true,
      animate(t) { lampShade.material.emissiveIntensity = 0.62 + Math.sin(t * 3.0) * 0.14; },
    },
  };
}
