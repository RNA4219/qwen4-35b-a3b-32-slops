function buildCachtice(THREE) {
  const root = new THREE.Group();
  root.name = 'Cachtice';

  // --- Seeded random ---
  let _s = 11827;
  function R(){ _s=(_s*16807)%2147483647; return(_s-1)/2147483646; }
  function RR(a,b){ return a+(b-a)*R(); }

  // --- Materials ---
  const matStone = new THREE.MeshStandardMaterial({color:0x9E8E76,roughness:0.92,metalness:0.02});
  const matStoneDk = new THREE.MeshStandardMaterial({color:0x7A6E5A,roughness:0.95,metalness:0.01});
  const matStoneLt = new THREE.MeshStandardMaterial({color:0xB8A88E,roughness:0.88,metalness:0.02});
  const matMortar = new THREE.MeshStandardMaterial({color:0x5C5347,roughness:1.0,metalness:0.0});
  const matLichen = new THREE.MeshStandardMaterial({color:0x8A9A50,roughness:0.95,metalness:0.0});
  const matSnow = new THREE.MeshStandardMaterial({color:0xE8EDF2,roughness:0.4,metalness:0.0,transparent:true,opacity:0.92});
  const matIce = new THREE.MeshStandardMaterial({color:0xC8DDEF,roughness:0.15,metalness:0.1,transparent:true,opacity:0.7});
  const matRock = new THREE.MeshStandardMaterial({color:0x6B6055,roughness:0.95,metalness:0.02});
  const matPath = new THREE.MeshStandardMaterial({color:0x7E7568,roughness:0.9,metalness:0.01});
  const matFir = new THREE.MeshStandardMaterial({color:0x2A4A2A,roughness:0.85,metalness:0.0});
  const matFirDk = new THREE.MeshStandardMaterial({color:0x1E3A1E,roughness:0.88,metalness:0.0});
  const matWood = new THREE.MeshStandardMaterial({color:0x5A3E28,roughness:0.85,metalness:0.0});
  const matWoodDk = new THREE.MeshStandardMaterial({color:0x3E2A18,roughness:0.9,metalness:0.0});
  const matMetal = new THREE.MeshStandardMaterial({color:0x3A3A3A,roughness:0.4,metalness:0.7});
  const matMetalBrass = new THREE.MeshStandardMaterial({color:0x8B7330,roughness:0.35,metalness:0.8});
  const matOrnRed = new THREE.MeshStandardMaterial({color:0x8B1A1A,roughness:0.3,metalness:0.15});
  const matOrnGold = new THREE.MeshStandardMaterial({color:0xC4A035,roughness:0.25,metalness:0.4});
  const matOrnJewel = new THREE.MeshStandardMaterial({color:0x1A4A6B,roughness:0.2,metalness:0.2});
  const matGlow = new THREE.MeshStandardMaterial({color:0xFFE4A0,emissive:0xFFD070,emissiveIntensity:2.5,roughness:0.3,metalness:0.0});
  const matGlowWarm = new THREE.MeshStandardMaterial({color:0xFFCC66,emissive:0xFF9930,emissiveIntensity:3.0,roughness:0.2,metalness:0.0});
  const matGlass = new THREE.MeshStandardMaterial({color:0xD4E8F0,roughness:0.05,metalness:0.05,transparent:true,opacity:0.35});
  const matChapelGlow = new THREE.MeshStandardMaterial({color:0xFFE8C0,emissive:0xFFAA40,emissiveIntensity:1.8,roughness:0.3,metalness:0.0});

  // --- Shared geometries ---
  const geoBox = new THREE.BoxGeometry(1,1,1);
  const geoSphere = new THREE.SphereGeometry(1,8,6);
  const geoCone = new THREE.ConeGeometry(1,1,6);
  const geoCyl = new THREE.CylinderGeometry(1,1,1,8);
  const geoCylLow = new THREE.CylinderGeometry(1,1,1,6);
  const geoIco = new THREE.IcosahedronGeometry(1,0);

  // --- Helper: stone course wall segment ---
  function buildStoneCourse(parent, x, y, z, w, h, d, rotY, courses, seed) {
    _s = seed;
    const courseH = h / courses;
    for (let c = 0; c < courses; c++) {
      const cy = y + c * courseH + courseH * 0.5;
      const offset = (c % 2) * 0.3;
      let cx = -w * 0.5 + offset;
      while (cx < w * 0.5) {
        const bw = RR(0.3, 0.7) * (w / 3);
        const bh = courseH * RR(0.85, 0.98);
        const bd = d * RR(0.9, 1.05);
        const mat = R() > 0.6 ? matStoneLt : (R() > 0.3 ? matStone : matStoneDk);
        const m = new THREE.Mesh(geoBox, mat);
        m.scale.set(bw * 0.92, bh, bd);
        m.position.set(cx + bw * 0.5, cy, RR(-0.02, 0.02));
        parent.add(m);
        // Mortar recess behind
        if (R() > 0.5) {
          const mt = new THREE.Mesh(geoBox, matMortar);
          mt.scale.set(bw * 0.9, bh * 0.3, 0.02);
          mt.position.set(cx + bw * 0.5, cy - bh * 0.3, d * 0.45);
          parent.add(mt);
        }
        cx += bw + RR(0.04, 0.1);
      }
    }
  }

  // --- Helper: add lichen patches ---
  function addLichen(parent, cx, cy, cz, count, radius) {
    for (let i = 0; i < count; i++) {
      const m = new THREE.Mesh(geoSphere, matLichen);
      const s = RR(0.04, 0.1);
      m.scale.set(s, s * 0.3, s);
      m.position.set(cx + RR(-radius, radius), cy + RR(-0.3, 0.3), cz + RR(-radius, radius));
      parent.add(m);
    }
  }

  // --- Helper: snow cap on surface ---
  function addSnowCap(parent, cx, cy, cz, w, d) {
    const m = new THREE.Mesh(geoBox, matSnow);
    m.scale.set(w * RR(0.6, 0.95), RR(0.04, 0.1), d * RR(0.5, 0.8));
    m.position.set(cx + RR(-0.1, 0.1), cy, cz);
    m.rotation.z = RR(-0.05, 0.05);
    parent.add(m);
  }

  // --- Helper: icicle ---
  function addIcicle(parent, x, y, z, len) {
    const m = new THREE.Mesh(geoCone, matIce);
    const r = RR(0.02, 0.05);
    m.scale.set(r, len, r);
    m.rotation.x = Math.PI;
    m.position.set(x, y - len * 0.5, z);
    parent.add(m);
  }

  // --- Helper: fir tree with ornaments ---
  function buildFirTree(parent, x, y, z, height, ornaments) {
    const g = new THREE.Group();
    g.name = 'FirTree';
    g.position.set(x, y, z);
    // Trunk
    const trunk = new THREE.Mesh(geoCyl, matWoodDk);
    trunk.scale.set(0.06, height * 0.3, 0.06);
    trunk.position.set(0, height * 0.15, 0);
    g.add(trunk);
    // Layers of branches
    const layers = 5;
    for (let i = 0; i < layers; i++) {
      const t = i / layers;
      const ly = height * 0.25 + t * height * 0.7;
      const lr = (1 - t * 0.7) * height * 0.35;
      const cone = new THREE.Mesh(geoCone, i % 2 === 0 ? matFir : matFirDk);
      cone.scale.set(lr, height * 0.25, lr);
      cone.position.set(0, ly, 0);
      g.add(cone);
    }
    // Star top
    const star = new THREE.Mesh(geoSphere, matOrnGold);
    star.scale.set(0.05, 0.05, 0.05);
    star.position.set(0, height * 0.98, 0);
    g.add(star);
    // Ornaments
    if (ornaments) {
      const ornMats = [matOrnRed, matOrnGold, matOrnJewel];
      for (let i = 0; i < ornaments; i++) {
        const a = (i / ornaments) * Math.PI * 2 + R();
        const t = R() * 0.6 + 0.2;
        const ly = height * 0.3 + t * height * 0.55;
        const lr = (1 - t * 0.5) * height * 0.25;
        const orn = new THREE.Mesh(geoSphere, ornMats[i % 3]);
        const os = RR(0.03, 0.06);
        orn.scale.set(os, os, os);
        orn.position.set(Math.cos(a) * lr, ly, Math.sin(a) * lr);
        g.add(orn);
      }
    }
    parent.add(g);
    return g;
  }

  // --- Helper: lamp post ---
  function buildLampPost(parent, x, y, z, glowMat) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    // Pole
    const pole = new THREE.Mesh(geoCylLow, matMetal);
    pole.scale.set(0.03, 0.8, 0.03);
    pole.position.set(0, 0.4, 0);
    g.add(pole);
    // Housing
    const housing = new THREE.Mesh(geoCylLow, matMetalBrass);
    housing.scale.set(0.06, 0.08, 0.06);
    housing.position.set(0, 0.82, 0);
    g.add(housing);
    // Glass pane
    const glass = new THREE.Mesh(geoCylLow, matGlass);
    glass.scale.set(0.055, 0.12, 0.055);
    glass.position.set(0, 0.9, 0);
    g.add(glass);
    // Flame
    const flame = new THREE.Mesh(geoSphere, glowMat || matGlowWarm);
    flame.scale.set(0.025, 0.04, 0.025);
    flame.position.set(0, 0.88, 0);
    g.add(flame);
    // Cap
    const cap = new THREE.Mesh(geoCone, matMetal);
    cap.scale.set(0.07, 0.05, 0.07);
    cap.position.set(0, 0.98, 0);
    g.add(cap);
    parent.add(g);
  }

  // --- Hillside terrain ---
  const hillside = new THREE.Group();
  hillside.name = 'Hillside';
  // Multi-faceted rock base
  const hillBase = new THREE.Mesh(geoIco, matRock);
  hillBase.scale.set(8, 3.5, 8);
  hillBase.position.set(0, 1.5, 0);
  // Deform vertices slightly for ruggedness
  const posArr = hillBase.geometry.attributes.position;
  const tempGeo = hillBase.geometry.clone();
  const tPos = tempGeo.attributes.position;
  _s = 4422;
  for (let i = 0; i < tPos.count; i++) {
    const vx = tPos.getX(i), vy = tPos.getY(i), vz = tPos.getZ(i);
    const n = RR(0.85, 1.15);
    tPos.setXYZ(i, vx * n, vy * n, vz * n);
  }
  hillBase.geometry = tempGeo;
  hillside.add(hillBase);

  // Extra rock outcrops
  for (let i = 0; i < 12; i++) {
    const rk = new THREE.Mesh(geoIco, R() > 0.5 ? matRock : matStoneDk);
    const s = RR(0.4, 1.2);
    rk.scale.set(s, s * RR(0.5, 0.9), s * RR(0.6, 1.0));
    rk.position.set(RR(-7, 7), RR(0.2, 3.5), RR(-7, 7));
    rk.rotation.set(R(), R(), R());
    hillside.add(rk);
  }
  // Snow drifts on hill
  for (let i = 0; i < 8; i++) {
    const sf = new THREE.Mesh(geoSphere, matSnow);
    const s = RR(0.5, 1.5);
    sf.scale.set(s, s * 0.2, s * RR(0.6, 1.0));
    sf.position.set(RR(-6, 6), RR(2.5, 4.5), RR(-6, 6));
    hillside.add(sf);
  }
  root.add(hillside);

  // --- Stone path up the hill ---
  const pathGroup = new THREE.Group();
  pathGroup.name = 'StonePath';
  _s = 7733;
  for (let i = 0; i < 30; i++) {
    const t = i / 30;
    const px = Math.sin(t * Math.PI * 0.8) * 2 + RR(-0.3, 0.3);
    const py = 2.5 + t * 4.5;
    const pz = -5 + t * 8 + RR(-0.2, 0.2);
    const step = new THREE.Mesh(geoBox, matPath);
    step.scale.set(RR(0.3, 0.6), 0.06, RR(0.2, 0.4));
    step.position.set(px, py, pz);
    step.rotation.y = R() * 0.5;
    pathGroup.add(step);
  }
  root.add(pathGroup);

  // --- Castle walls (curtain wall) ---
  const walls = new THREE.Group();
  walls.name = 'CurtainWalls';

  // Main wall segments with stone courses
  // Front wall (south)
  buildStoneCourse(walls, 0, 3.5, 6, 8, 3.5, 0.6, 0, 8, 1001);
  // Back wall (north)
  buildStoneCourse(walls, 0, 3.5, -6, 7, 3.5, 0.6, 0, 8, 2002);
  // Left wall (west)
  const lwGroup = new THREE.Group();
  lwGroup.position.set(-5, 0, 0);
  lwGroup.rotation.y = Math.PI * 0.5;
  buildStoneCourse(lwGroup, 0, 3.5, 0, 10, 3.5, 0.55, 0, 8, 3003);
  walls.add(lwGroup);
  // Right wall (east) - partially collapsed
  const rwGroup = new THREE.Group();
  rwGroup.position.set(5, 0, 0);
  rwGroup.rotation.y = Math.PI * 0.5;
  buildStoneCourse(rwGroup, 0, 2.5, 0, 5, 2.5, 0.55, 0, 5, 4004);
  // Collapse rubble
  for (let i = 0; i < 6; i++) {
    const rub = new THREE.Mesh(geoBox, R() > 0.5 ? matStone : matStoneDk);
    rub.scale.set(RR(0.3, 0.7), RR(0.2, 0.4), RR(0.2, 0.5));
    rub.position.set(RR(-1, 1), RR(0.1, 0.8), RR(3, 6));
    rub.rotation.set(R(), R(), R());
    rwGroup.add(rub);
  }
  walls.add(rwGroup);

  // Lichen on walls
  addLichen(walls, 0, 5, 6, 8, 3);
  addLichen(walls, -5, 4.5, 0, 6, 2);
  addLichen(walls, 3, 4, -6, 5, 2);

  // Snow caps on wall tops
  addSnowCap(walls, 0, 7.05, 6, 8, 0.6);
  addSnowCap(walls, 0, 7.05, -6, 7, 0.6);
  addSnowCap(walls, -5, 7.05, 0, 0.55, 10);

  // Icicles on walls
  _s = 5500;
  for (let i = 0; i < 10; i++) {
    addIcicle(walls, RR(-4, 4), 7.0, 6.3, RR(0.15, 0.4));
    addIcicle(walls, RR(-4, 4), 7.0, -6.3, RR(0.1, 0.3));
  }
  root.add(walls);

  // --- Collapsed ramparts (asymmetric) ---
  const ramparts = new THREE.Group();
  ramparts.name = 'CollapsedRamparts';
  // Large collapse on east side
  for (let i = 0; i < 15; i++) {
    const blk = new THREE.Mesh(geoBox, [matStone, matStoneDk, matStoneLt][i % 3]);
    blk.scale.set(RR(0.3, 0.9), RR(0.2, 0.5), RR(0.3, 0.7));
    blk.position.set(5 + RR(-0.5, 1.5), RR(0.5, 3.5), RR(-2, 3));
    blk.rotation.set(RR(-0.3, 0.3), R() * Math.PI, RR(-0.2, 0.2));
    ramparts.add(blk);
  }
  // Smaller collapse on northwest
  for (let i = 0; i < 8; i++) {
    const blk = new THREE.Mesh(geoBox, [matStone, matStoneDk][i % 2]);
    blk.scale.set(RR(0.2, 0.5), RR(0.15, 0.3), RR(0.2, 0.4));
    blk.position.set(-4 + RR(-1, 1), RR(0.3, 2.5), -5 + RR(-1, 1));
    blk.rotation.set(RR(-0.4, 0.4), R(), RR(-0.3, 0.3));
    ramparts.add(blk);
  }
  // Snow on rubble
  for (let i = 0; i < 4; i++) {
    const sn = new THREE.Mesh(geoSphere, matSnow);
    sn.scale.set(RR(0.3, 0.6), 0.08, RR(0.3, 0.5));
    sn.position.set(RR(4, 6.5), RR(2.5, 4), RR(-1, 2));
    ramparts.add(sn);
  }
  root.add(ramparts);

  // --- Horseshoe tower remnant ---
  const tower = new THREE.Group();
  tower.name = 'HorseshoeTower';
  tower.position.set(-3, 4.0, -3);
  // Build horseshoe arch shape from segments
  const towerH = 3.5;
  const towerR = 1.2;
  // Walls of tower (partial cylinder approximation with boxes)
  const segs = 12;
  for (let i = 0; i < segs; i++) {
    const angle = (i / segs) * Math.PI * 1.6 - Math.PI * 0.3; // horseshoe = more than 180°
    for (let h = 0; h < 6; h++) {
      const bx = Math.cos(angle) * towerR;
      const bz = Math.sin(angle) * towerR;
      const by = h * (towerH / 6) + towerH / 12;
      const stone = new THREE.Mesh(geoBox, h < 3 ? matStone : matStoneLt);
      stone.scale.set(0.35, towerH / 6 * 0.9, 0.25);
      stone.position.set(bx, by, bz);
      stone.lookAt(0, by, 0);
      tower.add(stone);
    }
  }
  // Horseshoe arch at top
  const archSegs = 8;
  for (let i = 0; i <= archSegs; i++) {
    const a = (i / archSegs) * Math.PI * 1.2 + Math.PI * 0.9;
    const ax = Math.cos(a) * towerR * 0.8;
    const az = Math.sin(a) * towerR * 0.8;
    const ay = towerH + Math.sin((i / archSegs) * Math.PI) * 0.4;
    const ks = new THREE.Mesh(geoBox, matStoneDk);
    ks.scale.set(0.2, 0.2, 0.15);
    ks.position.set(ax, ay, az);
    tower.add(ks);
  }
  // Snow on tower top
  addSnowCap(tower, 0, towerH + 0.3, 0, 2.0, 2.0);
  // Lichen
  addLichen(tower, 0, 2, 0, 5, 1.0);
  root.add(tower);

  // --- Chapel window ---
  const chapel = new THREE.Group();
  chapel.name = 'ChapelWindow';
  chapel.position.set(2, 5.0, 5.8);
  // Window frame (arched)
  const frameW = 0.5, frameH = 0.8;
  // Side jambs
  const lj = new THREE.Mesh(geoBox, matStoneDk);
  lj.scale.set(0.08, frameH, 0.15);
  lj.position.set(-frameW * 0.5, frameH * 0.5, 0);
  chapel.add(lj);
  const rj = new THREE.Mesh(geoBox, matStoneDk);
  rj.scale.set(0.08, frameH, 0.15);
  rj.position.set(frameW * 0.5, frameH * 0.5, 0);
  chapel.add(rj);
  // Arch top (voussoirs)
  for (let i = 0; i <= 6; i++) {
    const a = (i / 6) * Math.PI;
    const vx = Math.cos(a) * frameW * 0.5;
    const vy = frameH + Math.sin(a) * 0.2;
    const vs = new THREE.Mesh(geoBox, matStoneDk);
    vs.scale.set(0.1, 0.08, 0.12);
    vs.position.set(vx, vy, 0);
    vs.rotation.z = a - Math.PI * 0.5;
    chapel.add(vs);
  }
  // Glowing interior (chapel light)
  const cGlow = new THREE.Mesh(geoBox, matChapelGlow);
  cGlow.scale.set(frameW * 0.7, frameH * 0.8, 0.03);
  cGlow.position.set(0, frameH * 0.45, -0.05);
  chapel.add(cGlow);
  // Sill detail
  const sill = new THREE.Mesh(geoBox, matStoneLt);
  sill.scale.set(frameW + 0.15, 0.06, 0.18);
  sill.position.set(0, 0, 0);
  chapel.add(sill);
  // Snow on sill
  const sillSnow = new THREE.Mesh(geoBox, matSnow);
  sillSnow.scale.set(frameW + 0.1, 0.03, 0.12);
  sillSnow.position.set(0, 0.04, 0.02);
  chapel.add(sillSnow);
  root.add(chapel);

  // --- Arched medieval gateway ---
  const gateway = new THREE.Group();
  gateway.name = 'MedievalGateway';
  gateway.position.set(0, 3.5, 6.2);
  // Gateway opening ~1.2 wide, 2.0 tall
  const gwW = 1.2, gwH = 2.0;
  // Left pier
  const lp = new THREE.Mesh(geoBox, matStone);
  lp.scale.set(0.4, gwH + 0.5, 0.7);
  lp.position.set(-gwW * 0.5 - 0.2, (gwH + 0.5) * 0.5, 0);
  gateway.add(lp);
  // Right pier
  const rp = new THREE.Mesh(geoBox, matStone);
  rp.scale.set(0.4, gwH + 0.5, 0.7);
  rp.position.set(gwW * 0.5 + 0.2, (gwH + 0.5) * 0.5, 0);
  gateway.add(rp);
  // Arch voussoirs
  for (let i = 0; i <= 10; i++) {
    const a = (i / 10) * Math.PI;
    const ar = gwW * 0.55;
    const ax = Math.cos(a) * ar;
    const ay = gwH + Math.sin(a) * 0.5;
    const av = new THREE.Mesh(geoBox, i % 2 === 0 ? matStoneDk : matStone);
    av.scale.set(0.15, 0.12, 0.5);
    av.position.set(ax, ay, 0);
    av.rotation.z = a - Math.PI * 0.5;
    gateway.add(av);
  }
  // Wooden gateway doors (partial/open)
  const doorL = new THREE.Mesh(geoBox, matWood);
  doorL.scale.set(gwW * 0.4, gwH * 0.85, 0.06);
  doorL.position.set(-gwW * 0.35, gwH * 0.42, 0.1);
  doorL.rotation.y = 0.4; // partially open
  gateway.add(doorL);
  // Door planks detail
  for (let i = 0; i < 3; i++) {
    const plank = new THREE.Mesh(geoBox, matWoodDk);
    plank.scale.set(gwW * 0.35, 0.04, 0.07);
    plank.position.set(-gwW * 0.35, 0.3 + i * 0.6, 0.13);
    plank.rotation.y = 0.4;
    gateway.add(plank);
  }
  // Iron hinges
  for (let i = 0; i < 2; i++) {
    const hinge = new THREE.Mesh(geoBox, matMetal);
    hinge.scale.set(0.25, 0.04, 0.04);
    hinge.position.set(-gwW * 0.15, 0.5 + i * 1.0, 0.15);
    hinge.rotation.y = 0.4;
    gateway.add(hinge);
  }
  // Keystone
  const keystone = new THREE.Mesh(geoBox, matStoneLt);
  keystone.scale.set(0.18, 0.2, 0.55);
  keystone.position.set(0, gwH + 0.5, 0);
  gateway.add(keystone);
  // Snow on arch top
  const gwSnow = new THREE.Mesh(geoBox, matSnow);
  gwSnow.scale.set(gwW + 0.6, 0.06, 0.5);
  gwSnow.position.set(0, gwH + 0.65, 0);
  gateway.add(gwSnow);
  // Icicles under arch
  for (let i = 0; i < 4; i++) {
    addIcicle(gateway, RR(-0.5, 0.5), gwH + 0.3, 0.2, RR(0.1, 0.25));
  }
  root.add(gateway);

  // --- Corner towers with brick courses ---
  const corners = new THREE.Group();
  corners.name = 'CornerTowers';
  const cornerPositions = [[-5, 0, -6], [5, 0, -6], [-5, 0, 6], [5, 0, 6]];
  _s = 9000;
  cornerPositions.forEach((cp, ci) => {
    const ct = new THREE.Group();
    ct.position.set(cp[0], 3.0, cp[2]);
    // Square tower base
    const tH = ci === 1 ? 3.0 : 4.0; // one partially collapsed
    const courses = Math.floor(tH / 0.4);
    for (let c = 0; c < courses; c++) {
      const cy = c * 0.4 + 0.2;
      const cw = 1.0 - c * 0.02;
      // Four sides
      for (let side = 0; side < 4; side++) {
        const sa = (side / 4) * Math.PI * 2;
        const sx = Math.cos(sa) * cw * 0.5;
        const sz = Math.sin(sa) * cw * 0.5;
        const blk = new THREE.Mesh(geoBox, R() > 0.5 ? matStone : matStoneLt);
        blk.scale.set(RR(0.25, 0.45), 0.35, 0.2);
        blk.position.set(sx, cy, sz);
        blk.lookAt(0, cy, 0);
        ct.add(blk);
      }
    }
    // Snow cap
    if (ci !== 1) {
      addSnowCap(ct, 0, tH + 0.1, 0, 1.2, 1.2);
    }
    corners.add(ct);
  });
  root.add(corners);

  // --- Christmas fir trees ---
  const trees = new THREE.Group();
  trees.name = 'ChristmasTrees';
  buildFirTree(trees, -2, 3.8, 4, 1.8, 6);
  buildFirTree(trees, 3, 4.2, -3, 2.2, 8);
  buildFirTree(trees, -4, 5.0, 1, 1.5, 5);
  buildFirTree(trees, 1, 6.0, -1, 1.3, 4);
  buildFirTree(trees, 4, 3.5, 3, 1.6, 5);
  root.add(trees);

  // --- Lamp posts ---
  const lamps = new THREE.Group();
  lamps.name = 'LampPosts';
  buildLampPost(lamps, -1, 4.0, 5.5, matGlowWarm);
  buildLampPost(lamps, 2, 4.5, 5.0, matGlow);
  buildLampPost(lamps, -3, 5.5, 2, matGlowWarm);
  buildLampPost(lamps, 4, 4.0, -2, matGlow);
  buildLampPost(lamps, 0, 6.5, 0, matGlowWarm);
  root.add(lamps);

  // --- Additional snow drifts on ground level ---
  const groundSnow = new THREE.Group();
  groundSnow.name = 'GroundSnowDrifts';
  for (let i = 0; i < 10; i++) {
    const ds = new THREE.Mesh(geoSphere, matSnow);
    const s = RR(0.6, 1.8);
    ds.scale.set(s, s * 0.15, s * RR(0.5, 0.9));
    ds.position.set(RR(-7, 7), RR(0.1, 0.4), RR(-7, 7));
    groundSnow.add(ds);
  }
  root.add(groundSnow);

  // --- Fine detail: small stones along path edges ---
  const pathEdge = new THREE.Group();
  pathEdge.name = 'PathEdgeStones';
  _s = 6600;
  for (let i = 0; i < 20; i++) {
    const t = i / 20;
    const px = Math.sin(t * Math.PI * 0.8) * 2 + RR(-0.8, 0.8);
    const py = 2.5 + t * 4.5;
    const pz = -5 + t * 8 + RR(-0.5, 0.5);
    const peb = new THREE.Mesh(geoIco, R() > 0.5 ? matPath : matStoneDk);
    const ps = RR(0.05, 0.15);
    peb.scale.set(ps, ps * 0.5, ps);
    peb.position.set(px, py, pz);
    pathEdge.add(peb);
  }
  root.add(pathEdge);

  return root;
}