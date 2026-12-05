function buildInvertedPyramid(THREE) {
  const group = new THREE.Group();
  group.name = 'Inverted Pyramid';

  // --- Material palette ---
  const limestone = new THREE.MeshStandardMaterial({
    color: 0xE8DCC8, roughness: 0.82, metalness: 0.02,
    flatShading: false
  });
  const limestoneWarm = new THREE.MeshStandardMaterial({
    color: 0xF2E4C4, roughness: 0.75, metalness: 0.01
  });
  const limestoneCool = new THREE.MeshStandardMaterial({
    color: 0xD9CDB8, roughness: 0.88, metalness: 0.03
  });
  const gilded = new THREE.MeshStandardMaterial({
    color: 0xD4A843, roughness: 0.35, metalness: 0.85,
    emissive: 0x3A2800, emissiveIntensity: 0.15
  });
  const darkWire = new THREE.MeshStandardMaterial({
    color: 0x1A1A1A, roughness: 0.6, metalness: 0.4
  });
  const lanternRed = new THREE.MeshStandardMaterial({
    color: 0xCC2200, roughness: 0.55, metalness: 0.05,
    emissive: 0xFF4400, emissiveIntensity: 0.4
  });
  const lanternOrange = new THREE.MeshStandardMaterial({
    color: 0xDD6600, roughness: 0.5, metalness: 0.05,
    emissive: 0xFF6600, emissiveIntensity: 0.35
  });
  const frostMat = new THREE.MeshStandardMaterial({
    color: 0xD8E8F0, roughness: 0.3, metalness: 0.1,
    transparent: true, opacity: 0.7
  });
  const crystalMat = new THREE.MeshStandardMaterial({
    color: 0xE0F0FF, roughness: 0.15, metalness: 0.2,
    transparent: true, opacity: 0.55
  });
  const causewayMat = new THREE.MeshStandardMaterial({
    color: 0xC8B898, roughness: 0.9, metalness: 0.01
  });
  const carvedBand = new THREE.MeshStandardMaterial({
    color: 0xCDB88A, roughness: 0.7, metalness: 0.05
  });

  // --- Shared geometries ---
  const blockGeo = new THREE.BoxGeometry(1, 0.35, 0.6, 2, 1, 2);
  const blockGeoSmall = new THREE.BoxGeometry(0.5, 0.28, 0.45, 1, 1, 1);
  const wireGeo = new THREE.CylinderGeometry(0.018, 0.018, 1, 4);
  const lanternGeo = new THREE.SphereGeometry(0.09, 6, 5);
  const frostGeo = new THREE.OctahedronGeometry(0.06, 0);
  const crystalGeo = new THREE.ConeGeometry(0.03, 0.12, 5);
  const bandGeo = new THREE.BoxGeometry(1, 0.08, 0.04);
  const gildedPipeGeo = new THREE.CylinderGeometry(0.035, 0.035, 1, 6);
  const chipGeo = new THREE.TetrahedronGeometry(0.04, 0);

  // Pseudo-random with seed for reproducibility
  let seed = 42;
  function rng() {
    seed = (seed * 16807 + 0) % 2147483647;
    return (seed & 0x7fffffff) / 0x7fffffff;
  }
  function rngRange(a, b) { return a + rng() * (b - a); }

  // --- Pyramid parameters ---
  const apexY = 6.4;
  const topY = 16.0;
  const topHalf = 6.9; // 13.8 / 2
  const height = topY - apexY; // 9.6
  const courses = 48;
  const courseH = height / courses;

  // For a square inverted pyramid, at height t (0=apex, 1=top),
  // the half-width = t * topHalf
  // Each face is a triangle in plan. We lay horizontal courses of blocks.

  // Helper: create a row of blocks along one face edge
  function createCourseBlocks(faceIndex, t, courseY) {
    const halfW = t * topHalf;
    const faces = [
      { dir: [0, 0, 1], right: [1, 0, 0], normal: [0, 0.868, 0.497] },
      { dir: [0, 0, -1], right: [1, 0, 0], normal: [0, 0.868, -0.497] },
      { dir: [1, 0, 0], right: [0, 0, -1], normal: [0.868, 0, -0.497] },
      { dir: [-1, 0, 0], right: [0, 0, 1], normal: [-0.868, 0, -0.497] }
    ];
    const f = faces[faceIndex];
    const edgeLen = halfW * 2;
    if (edgeLen < 0.15) return;

    const blockWidth = 0.55 + rng() * 0.15;
    const numBlocks = Math.max(1, Math.floor(edgeLen / (blockWidth + 0.06)));
    const actualSpacing = edgeLen / numBlocks;

    for (let i = 0; i < numBlocks; i++) {
      const frac = (i + 0.5) / numBlocks - 0.5;
      const offset = frac * edgeLen;

      const bw = actualSpacing * 0.88 + rng() * 0.04;
      const bh = courseH * 0.75 + rng() * 0.03;
      const bd = 0.25 + rng() * 0.1;

      const geo = new THREE.BoxGeometry(bw, bh, bd, 1, 1, 1);
      const mat = rng() > 0.5 ? limestone : (rng() > 0.5 ? limestoneWarm : limestoneCool);
      const mesh = new THREE.Mesh(geo, mat);

      // Position on face
      const px = f.dir[0] * halfW + f.right[0] * offset;
      const py = courseY + courseH * 0.5;
      const pz = f.dir[2] * halfW + f.right[2] * offset;

      mesh.position.set(px, py, pz);

      // Rotate to face outward - tilt matching the slope
      const slopeAngle = Math.atan2(halfW, height);
      mesh.lookAt(
        px + f.normal[0],
        py + f.normal[1],
        pz + f.normal[2]
      );

      // Small random offset for realism
      mesh.position.x += rngRange(-0.01, 0.01);
      mesh.position.y += rngRange(-0.005, 0.005);
      mesh.position.z += rngRange(-0.01, 0.01);

      group.add(mesh);

      // Occasional chipped block
      if (rng() > 0.88) {
        const chip = new THREE.Mesh(chipGeo, limestoneCool);
        chip.position.set(
          px + rngRange(-0.1, 0.1),
          py + rngRange(-0.05, 0.05),
          pz + rngRange(-0.1, 0.1)
        );
        chip.rotation.set(rng() * 6, rng() * 6, rng() * 6);
        chip.scale.setScalar(0.5 + rng() * 0.5);
        group.add(chip);
      }
    }
  }

  // --- Build pyramid courses ---
  for (let c = 0; c < courses; c++) {
    const t = (c + 1) / courses;
    const courseY = apexY + c * courseH;

    for (let face = 0; face < 4; face++) {
      createCourseBlocks(face, t, courseY);
    }
  }

  // --- Carved relief bands on faces ---
  const bandHeights = [0.3, 0.55, 0.78];
  for (let bh = 0; bh < bandHeights.length; bh++) {
    const t = bandHeights[bh];
    const halfW = t * topHalf;
    const courseY = apexY + t * height;
    const edgeLen = halfW * 2;

    const facePositions = [
      { pos: [0, courseY, halfW], rot: [0, 0, 0], scale: [edgeLen, 1, 1] },
      { pos: [0, courseY, -halfW], rot: [0, Math.PI, 0], scale: [edgeLen, 1, 1] },
      { pos: [halfW, courseY, 0], rot: [0, Math.PI / 2, 0], scale: [edgeLen, 1, 1] },
      { pos: [-halfW, courseY, 0], rot: [0, -Math.PI / 2, 0], scale: [edgeLen, 1, 1] }
    ];

    for (const fp of facePositions) {
      const band = new THREE.Mesh(bandGeo, carvedBand);
      band.position.set(fp.pos[0], fp.pos[1], fp.pos[2]);
      band.rotation.set(fp.rot[0], fp.rot[1], fp.rot[2]);
      band.scale.set(fp.scale[0], 1, 1);
      group.add(band);

      // Add small repeated motif blocks on band
      const motifCount = Math.floor(edgeLen / 0.8);
      for (let m = 0; m < motifCount; m++) {
        const mfrac = (m + 0.5) / motifCount - 0.5;
        const moff = mfrac * edgeLen;
        const motif = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.06, 0.03), gilded);
        // Offset along face
        const faces2 = [
          { dir: [0, 0, 1], right: [1, 0, 0] },
          { dir: [0, 0, -1], right: [-1, 0, 0] },
          { dir: [1, 0, 0], right: [0, 0, 1] },
          { dir: [-1, 0, 0], right: [0, 0, -1] }
        ];
        const f2 = faces2[bh < facePositions.length ? bh % 4 : 0];
        // Use face index from loop
        const fi = facePositions.indexOf(fp);
        const fd = faces2[fi];
        motif.position.set(
          fd.dir[0] * halfW + fd.right[0] * moff,
          courseY,
          fd.dir[2] * halfW + fd.right[2] * moff
        );
        group.add(motif);
      }
    }
  }

  // --- Gilded edge piping (4 edges from apex to top corners) ---
  const corners = [
    [topHalf, topY, topHalf],
    [topHalf, topY, -topHalf],
    [-topHalf, topY, topHalf],
    [-topHalf, topY, -topHalf]
  ];

  for (let ci = 0; ci < 4; ci++) {
    const cx = corners[ci][0];
    const cz = corners[ci][2];
    const edgeLen = Math.sqrt(cx * cx + height * height + cz * cz);
    const pipe = new THREE.Mesh(gildedPipeGeo, gilded);
    pipe.scale.set(1, edgeLen, 1);
    pipe.position.set(cx * 0.5, apexY + height * 0.5, cz * 0.5);
    pipe.lookAt(cx, topY, cz);
    pipe.rotateX(Math.PI / 2);
    group.add(pipe);
  }

  // --- Top plateau (stone square at y=16.0) ---
  const plateauGeo = new THREE.BoxGeometry(13.8, 0.4, 13.8, 4, 1, 4);
  const plateau = new THREE.Mesh(plateauGeo, limestone);
  plateau.position.set(0, topY + 0.2, 0);
  group.add(plateau);

  // Plateau edge detail - stone lip
  const lipGeos = [
    { pos: [0, topY + 0.45, 6.9], scale: [13.8, 0.12, 0.2] },
    { pos: [0, topY + 0.45, -6.9], scale: [13.8, 0.12, 0.2] },
    { pos: [6.9, topY + 0.45, 0], scale: [0.2, 0.12, 13.8] },
    { pos: [-6.9, topY + 0.45, 0], scale: [0.2, 0.12, 13.8] }
  ];
  for (const lp of lipGeos) {
    const lip = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), limestoneWarm);
    lip.position.set(lp.pos[0], lp.pos[1], lp.pos[2]);
    lip.scale.set(lp.scale[0], lp.scale[1], lp.scale[2]);
    group.add(lip);
  }

  // --- Stone causeway on plateau ---
  const causewayGeo = new THREE.BoxGeometry(2.0, 0.15, 8.0, 2, 1, 6);
  const causeway = new THREE.Mesh(causewayGeo, causewayMat);
  causeway.position.set(0, topY + 0.48, 0);
  group.add(causeway);

  // Causeway paving stones
  for (let cz = 0; cz < 12; cz++) {
    for (let cx = 0; cx < 3; cx++) {
      const stone = new THREE.Mesh(blockGeoSmall, causewayMat);
      stone.position.set(
        -0.55 + cx * 0.55 + rngRange(-0.03, 0.03),
        topY + 0.58,
        -3.5 + cz * 0.65 + rngRange(-0.03, 0.03)
      );
      stone.rotation.y = rngRange(-0.05, 0.05);
      stone.scale.set(0.8 + rng() * 0.3, 0.6, 0.7 + rng() * 0.3);
      group.add(stone);
    }
  }

  // --- Lantern strings draped along edges ---
  function addLanternString(startPoint, endPoint, sagAmount, numLanterns) {
    const segments = numLanterns * 2;
    const points = [];

    for (let i = 0; i <= segments; i++) {
      const t = i / segments;
      const x = startPoint[0] + (endPoint[0] - startPoint[0]) * t;
      const y = startPoint[1] + (endPoint[1] - startPoint[1]) * t - Math.sin(t * Math.PI) * sagAmount;
      const z = startPoint[2] + (endPoint[2] - startPoint[2]) * t;
      points.push(new THREE.Vector3(x, y, z));
    }

    // Create wire as connected cylinders
    for (let i = 0; i < points.length - 1; i++) {
      const p1 = points[i];
      const p2 = points[i + 1];
      const mid = new THREE.Vector3().addVectors(p1, p2).multiplyScalar(0.5);
      const len = p1.distanceTo(p2);

      const wireSeg = new THREE.Mesh(wireGeo, darkWire);
      wireSeg.position.copy(mid);
      wireSeg.scale.set(1, len, 1);
      wireSeg.lookAt(p2);
      wireSeg.rotateX(Math.PI / 2);
      group.add(wireSeg);
    }

    // Attach lanterns at intervals
    for (let i = 1; i < numLanterns; i++) {
      const t = i / numLanterns;
      const idx = Math.floor(t * segments);
      if (idx >= points.length) continue;
      const p = points[idx];

      const lanternMat = i % 2 === 0 ? lanternRed : lanternOrange;
      const lantern = new THREE.Mesh(lanternGeo, lanternMat);
      lantern.position.set(p.x, p.y - 0.1, p.z);
      lantern.scale.set(1, 1.3, 1);
      group.add(lantern);

      // Small point light for each lantern
      const light = new THREE.PointLight(
        i % 2 === 0 ? 0xFF4400 : 0xFF6600,
        0.3, 2.0, 2
      );
      light.position.copy(lantern.position);
      group.add(light);
    }
  }

  // Drape lanterns along top plateau edges
  const edgeY = topY + 0.5;
  const eH = topHalf - 0.3;
  addLanternString([-eH, edgeY, eH], [eH, edgeY, eH], 0.3, 8);
  addLanternString([-eH, edgeY, -eH], [eH, edgeY, -eH], 0.3, 8);
  addLanternString([-eH, edgeY, -eH], [-eH, edgeY, eH], 0.25, 6);
  addLanternString([eH, edgeY, -eH], [eH, edgeY, eH], 0.25, 6);

  // Drape along some pyramid edges
  addLanternString([0, apexY + 0.5, 0], [topHalf - 0.5, topY - 0.3, topHalf - 0.5], 0.2, 5);
  addLanternString([0, apexY + 0.5, 0], [-topHalf + 0.5, topY - 0.3, topHalf - 0.5], 0.2, 5);

  // --- Frost and crystals around the ledge ---
  for (let i = 0; i < 60; i++) {
    const angle = rng() * Math.PI * 2;
    const radius = topHalf - 0.1 + rng() * 0.4;
    const fx = Math.cos(angle) * radius;
    const fz = Math.sin(angle) * radius;
    const fy = topY + 0.1 + rng() * 0.3;

    if (rng() > 0.5) {
      const frost = new THREE.Mesh(frostGeo, frostMat);
      frost.position.set(fx, fy, fz);
      frost.rotation.set(rng() * 3, rng() * 3, rng() * 3);
      frost.scale.setScalar(0.5 + rng() * 1.0);
      group.add(frost);
    } else {
      const crystal = new THREE.Mesh(crystalGeo, crystalMat);
      crystal.position.set(fx, fy + 0.05, fz);
      crystal.rotation.set(rngRange(-0.3, 0.3), rng() * 6, rngRange(-0.3, 0.3));
      crystal.scale.setScalar(0.6 + rng() * 0.8);
      group.add(crystal);
    }
  }

  // --- Apex connection point (joins Čachtice ruin below) ---
  const apexCap = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.25, 1),
    gilded
  );
  apexCap.position.set(0, apexY, 0);
  group.add(apexCap);

  // Small connector ring at apex
  const ringGeo = new THREE.TorusGeometry(0.3, 0.04, 8, 12);
  const ring = new THREE.Mesh(ringGeo, gilded);
  ring.position.set(0, apexY + 0.1, 0);
  ring.rotation.x = Math.PI / 2;
  group.add(ring);

  return group;
}