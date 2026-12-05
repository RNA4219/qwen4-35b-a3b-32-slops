function buildHimeji(THREE){
var G=new THREE.Group();G.name='Himeji';
var B=16.0;
var matW=new THREE.MeshStandardMaterial({color:0xf0e8da,roughness:0.82,metalness:0.0});
var matS=new THREE.MeshStandardMaterial({color:0x3a3f4a,roughness:0.78,metalness:0.08});
var matSD=new THREE.MeshStandardMaterial({color:0x2a2f38,roughness:0.85,metalness:0.05});
var matG=new THREE.MeshStandardMaterial({color:0xb8a860,roughness:0.3,metalness:0.7});
var matWood=new THREE.MeshStandardMaterial({color:0x2a1f15,roughness:0.9,metalness:0.0});
var matSnow=new THREE.MeshStandardMaterial({color:0xf5f5ff,roughness:0.6,metalness:0.0});
var matWin=new THREE.MeshStandardMaterial({color:0xffd080,roughness:0.4,metalness:0.1,emissive:0xffa030,emissiveIntensity:0.8});
var matPlinth=new THREE.MeshStandardMaterial({color:0x4a4a42,roughness:0.85,metalness:0.05});
var matRed=new THREE.MeshStandardMaterial({color:0x8b1a1a,roughness:0.6,metalness:0.1});
var matGold=new THREE.MeshStandardMaterial({color:0xd4a840,roughness:0.25,metalness:0.8});

var plinthG=new THREE.Group();plinthG.name='Plinth';
var baseGeo=new THREE.BoxGeometry(9.2,1.8,9.2);
var baseM=new THREE.Mesh(baseGeo,matPlinth);baseM.position.set(0,B+0.9,0);plinthG.add(baseM);
for(var py=0;py<6;py++){for(var side=0;side<4;side++){for(var px=0;px<8;px++){
var sw=0.9+Math.random()*0.3,sh=0.25+Math.random()*0.05;
var sg=new THREE.BoxGeometry(sw,sh,0.2);
var sm=new THREE.Mesh(sg,matPlinth);
var ang=side*Math.PI/2;var ox=0,oz=0;
var t=(px-3.5)*1.05;var yy=B+0.15+py*0.28;
if(side===0){sm.position.set(t,yy,4.6);sm.rotation.y=0;}
else if(side===1){sm.position.set(4.6,yy,t);sm.rotation.y=Math.PI/2;}
else if(side===2){sm.position.set(t,yy,-4.6);sm.rotation.y=0;}
else{sm.position.set(-4.6,yy,t);sm.rotation.y=Math.PI/2;}
sm.rotation.z=(py%2===0?0.15:-0.15);
plinthG.add(sm);}}}
var slopeGeo=new THREE.BufferGeometry();
var sv=[];var sn=[];
for(var i=0;i<4;i++){var a=i*Math.PI/2;var ca=Math.cos(a),sa=Math.sin(a);
var r=4.6;var h=1.8;var r2=3.6;
var v0=[ca*r,B,sa*r],v1=[-sa*0.5+r*0.9,B,ca*0.5+r*0.9];
var v2=[ca*r2,B+h,sa*r2],v3=[-sa*0.5+r2*0.9,B+h,ca*0.5+r2*0.9];
sv.push(v0[0],v0[1],v0[2],v1[0],v1[1],v1[2],v2[0],v2[1],v2[2]);
sv.push(v1[0],v1[1],v1[2],v3[0],v3[1],v3[2],v2[0],v2[1],v2[2]);
var nx=ca*0.7,ny=0.7,nz=sa*0.7;
for(var j=0;j<6;j++)sn.push(nx,ny,nz);}
slopeGeo.setAttribute('position',new THREE.Float32BufferAttribute(sv,3));
slopeGeo.setAttribute('normal',new THREE.Float32BufferAttribute(sn,3));
var slopeM=new THREE.Mesh(slopeGeo,matPlinth);plinthG.add(slopeM);
G.add(plinthG);

function makeRoof(w,d,yBase,rise,overhang,name){
var rg=new THREE.Group();rg.name=name||'Roof';
var rw=w+overhang*2,rd=d+overhang*2;
var roofGeo=new THREE.ConeGeometry(0,0,4,1);
roofGeo.dispose();
var verts=[];var norms=[];var uvs=[];
var hw=rw/2,hd=rd/2;
var peak=[0,yBase+rise,0];
var c0=[hw,yBase,hd],c1=[-hw,yBase,hd],c2=[-hw,yBase,-hd],c3=[hw,yBase,-hd];
var faces=[[c0,c1,peak],[c1,c2,peak],[c2,c3,peak],[c3,c0,peak]];
for(var fi=0;fi<4;fi++){var f=faces[fi];
verts.push(f[0][0],f[0][1],f[0][2],f[1][0],f[1][1],f[1][2],f[2][0],f[2][1],f[2][2]);
var ex=f[1][0]-f[0][0],ey=f[1][1]-f[0][1],ez=f[1][2]-f[0][2];
var fx=f[2][0]-f[0][0],fy=f[2][1]-f[0][1],fz=f[2][2]-f[0][2];
var nx2=ey*fz-ez*fy,ny2=ez*fx-ex*fz,nz2=ex*fy-ey*fx;
var len=Math.sqrt(nx2*nx2+ny2*ny2+nz2*nz2)||1;
nx2/=len;ny2/=len;nz2/=len;
norms.push(nx2,ny2,nz2,nx2,ny2,nz2,nx2,ny2,nz2);
uvs.push(0,0,1,0,0.5,1);}
var rGeo=new THREE.BufferGeometry();
rGeo.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));
rGeo.setAttribute('normal',new THREE.Float32BufferAttribute(norms,3));
rGeo.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));
var roofMesh=new THREE.Mesh(rGeo,matS);rg.add(roofMesh);
var ridgeGeo=new THREE.BoxGeometry(rw*0.7,0.08,0.08);
var ridge1=new THREE.Mesh(ridgeGeo,matG);ridge1.position.set(0,yBase+rise*0.15,0);ridge1.rotation.y=Math.PI/4;rg.add(ridge1);
var ridge2=new THREE.Mesh(ridgeGeo,matG);ridge2.position.set(0,yBase+rise*0.15,0);rg.add(ridge2);
var ornGeo=new THREE.CylinderGeometry(0.06,0.04,0.3,6);
var orn1=new THREE.Mesh(ornGeo,matGold);orn1.position.set(hw*0.5,yBase+rise*0.5+0.15,hd*0.5);rg.add(orn1);
var orn2=new THREE.Mesh(ornGeo,matGold);orn2.position.set(-hw*0.5,yBase+rise*0.5+0.15,hd*0.5);rg.add(orn2);
var orn3=new THREE.Mesh(ornGeo,matGold);orn3.position.set(-hw*0.5,yBase+rise*0.5+0.15,-hd*0.5);rg.add(orn3);
var orn4=new THREE.Mesh(ornGeo,matGold);orn4.position.set(hw*0.5,yBase+rise*0.5+0.15,-hd*0.5);rg.add(orn4);
for(var ci=0;ci<4;ci++){
var ca2=Math.PI/4+ci*Math.PI/2;
var cx2=Math.cos(ca2)*hw*0.85,cz2=Math.sin(ca2)*hd*0.85;
var curlGeo=new THREE.CylinderGeometry(0.03,0.01,0.25,5);
var curlM=new THREE.Mesh(curlGeo,matG);
curlM.position.set(cx2,yBase+0.12,cz2);
curlM.rotation.x=0.4*(ci<2?1:-1);curlM.rotation.z=0.3;
rg.add(curlM);}
return rg;}

function makeWallSection(w,h,d,name){
var wg=new THREE.Group();wg.name=name||'Wall';
var wallGeo=new THREE.BoxGeometry(w,h,d);
var wallM=new THREE.Mesh(wallGeo,matW);wallM.position.set(0,h/2,0);wg.add(wallM);
var edgeGeo=new THREE.BoxGeometry(w+0.05,0.06,d+0.05);
var edgeM=new THREE.Mesh(edgeGeo,matS);edgeM.position.set(0,h,0);wg.add(edgeM);
return wg;}

function makeWindows(wallW,wallH,count,name){
var wg=new THREE.Group();wg.name=name||'Windows';
for(var i=0;i<count;i++){
var wx=(i-(count-1)/2)*(wallW/(count+1));
var wGeo=new THREE.BoxGeometry(0.3,0.4,0.05);
var wM=new THREE.Mesh(wGeo,matWood);wM.position.set(wx,wallH*0.55,wallH>2?0.03:0.03);wg.add(wM);
var rGeo=new THREE.BoxGeometry(0.25,0.35,0.02);
var rM=new THREE.Mesh(rGeo,matWin);rM.position.set(wx,wallH*0.55,0.05);wg.add(rM);
for(var ly=0;ly<3;ly++){
var lGeo=new THREE.BoxGeometry(0.28,0.02,0.03);
var lM=new THREE.Mesh(lGeo,matWood);lM.position.set(wx,wallH*0.4+ly*0.12,0.04);wg.add(lM);}
for(var lx=0;lx<2;lx++){
var llGeo=new THREE.BoxGeometry(0.02,0.38,0.03);
var llM=new THREE.Mesh(llGeo,matWood);llM.position.set(wx-0.08+lx*0.16,wallH*0.55,0.04);wg.add(llM);}}
return wg;}

function makeTier(tierW,tierD,tierH,roofRise,overhang,yOff,name){
var tg=new THREE.Group();tg.name=name;
var wall=makeWallSection(tierW,tierH,tierD,name+'Wall');
wall.position.set(0,yOff,0);tg.add(wall);
var wins=makeWindows(tierW,tierH,Math.max(2,Math.floor(tierW/1.2)),name+'Wins');
wins.position.set(0,yOff,tierD/2+0.01);tg.add(wins);
var wins2=makeWindows(tierW,tierH,Math.max(2,Math.floor(tierW/1.2)),name+'Wins2');
wins2.position.set(0,yOff,-tierD/2-0.01);wins2.rotation.y=Math.PI;tg.add(wins2);
var wins3=makeWindows(tierD,tierH,Math.max(1,Math.floor(tierD/1.5)),name+'WinsS');
wins3.position.set(tierW/2+0.01,yOff,0);wins3.rotation.y=Math.PI/2;tg.add(wins3);
var wins4=makeWindows(tierD,tierH,Math.max(1,Math.floor(tierD/1.5)),name+'WinsN');
wins4.position.set(-tierW/2-0.01,yOff,0);wins4.rotation.y=-Math.PI/2;tg.add(wins4);
var roof=makeRoof(tierW,tierD,yOff+tierH,roofRise,overhang,name+'Roof');
tg.add(roof);
var snowGeo=new THREE.BoxGeometry(tierW+overhang*1.5,0.04,tierD+overhang*1.5);
var snowM=new THREE.Mesh(snowGeo,matSnow);snowM.position.set(0,yOff+tierH+0.02,0);tg.add(snowM);
return tg;}

var keep1=makeTier(5.5,5.0,2.8,1.8,0.9,0,'Tier1');
keep1.position.set(0,B+1.8,0);G.add(keep1);
var keep2=makeTier(4.6,4.2,2.2,1.4,0.8,0,'Tier2');
keep2.position.set(0,B+5.2,0);G.add(keep2);
var keep3=makeTier(3.8,3.5,1.8,1.2,0.7,0,'Tier3');
keep3.position.set(0,B+7.8,0);G.add(keep3);
var keep4=makeTier(3.0,2.8,1.5,1.0,0.6,0,'Tier4');
keep4.position.set(0,B+10.0,0);G.add(keep4);
var keep5=makeTier(2.2,2.0,1.2,0.9,0.5,0,'Tier5');
keep5.position.set(0,B+11.8,0);G.add(keep5);

var spireGeo=new THREE.CylinderGeometry(0.03,0.06,1.2,6);
var spire=new THREE.Mesh(spireGeo,matGold);spire.position.set(0,B+13.5,0);G.add(spire);
var orbGeo=new THREE.SphereGeometry(0.12,8,6);
var orb=new THREE.Mesh(orbGeo,matGold);orb.position.set(0,B+14.1,0);G.add(orb);

var gableShape=new THREE.Shape();
gableShape.moveTo(-0.6,0);gableShape.lineTo(0,0.8);gableShape.lineTo(0.6,0);gableShape.lineTo(-0.6,0);
var gableGeo2=new THREE.ShapeGeometry(gableShape);
for(var gi=0;gi<3;gi++){
var ga=new THREE.Mesh(gableGeo2,matW);
ga.position.set(0,B+5.5+gi*2.5,2.6-gi*0.2);
ga.scale.set(0.7-gi*0.1,0.7-gi*0.1,1);G.add(ga);
var ga2=new THREE.Mesh(gableGeo2,matW);
ga2.position.set(0,B+5.5+gi*2.5,-2.6+gi*0.2);
ga2.rotation.y=Math.PI;
ga2.scale.set(0.7-gi*0.1,0.7-gi*0.1,1);G.add(ga2);}

var curvedGableShape=new THREE.Shape();
curvedGableShape.moveTo(-0.5,0);
curvedGableShape.quadraticCurveTo(-0.25,0.7,0,0.85);
curvedGableShape.quadraticCurveTo(0.25,0.7,0.5,0);
curvedGableShape.lineTo(-0.5,0);
var cgGeo=new THREE.ShapeGeometry(curvedGableShape);
for(var ci2=0;ci2<2;ci2++){
var cg=new THREE.Mesh(cgGeo,matW);
cg.position.set(2.2-ci2*0.3,B+7+ci2*3,0);
cg.rotation.y=Math.PI/2;
cg.scale.set(0.8,0.8,1);G.add(cg);
var cg2=new THREE.Mesh(cgGeo,matW);
cg2.position.set(-2.2+ci2*0.3,B+7+ci2*3,0);
cg2.rotation.y=-Math.PI/2;
cg2.scale.set(0.8,0.8,1);G.add(cg2);}

var smallKeep1=new THREE.Group();smallKeep1.name='SmallKeep1';
var sk1w=makeWallSection(2.0,2.5,1.8,'SK1Wall');sk1w.position.set(0,0,0);smallKeep1.add(sk1w);
var sk1r=makeRoof(2.0,1.8,2.5,1.0,0.5,'SK1Roof');smallKeep1.add(sk1r);
var sk1w2=makeWindows(2.0,2.5,2,'SK1W');sk1w2.position.set(0,0,0.91);smallKeep1.add(sk1w2);
smallKeep1.position.set(3.8,B+1.8,3.0);G.add(smallKeep1);

var smallKeep2=new THREE.Group();smallKeep2.name='SmallKeep2';
var sk2w=makeWallSection(1.8,2.2,1.6,'SK2Wall');sk2w.position.set(0,0,0);smallKeep2.add(sk2w);
var sk2r=makeRoof(1.8,1.6,2.2,0.9,0.45,'SK2Roof');smallKeep2.add(sk2r);
var sk2w2=makeWindows(1.8,2.2,2,'SK2W');sk2w2.position.set(0,0,0.81);smallKeep2.add(sk2w2);
smallKeep2.position.set(-3.5,B+1.8,-3.2);G.add(smallKeep2);

var corr1=new THREE.Group();corr1.name='Corridor1';
var cGeo=new THREE.BoxGeometry(2.5,1.2,0.8);
var cM=new THREE.Mesh(cGeo,matW);cM.position.set(0,0.6,0);corr1.add(cM);
var crGeo=new THREE.BoxGeometry(2.7,0.15,1.0);
var crM=new THREE.Mesh(crGeo,matS);crM.position.set(0,1.25,0);corr1.add(crM);
corr1.position.set(2.0,B+1.8,2.5);corr1.rotation.y=Math.PI/6;G.add(corr1);

var corr2=new THREE.Group();corr2.name='Corridor2';
var c2Geo=new THREE.BoxGeometry(2.0,1.2,0.8);
var c2M=new THREE.Mesh(c2Geo,matW);c2M.position.set(0,0.6,0);corr2.add(c2M);
var cr2Geo=new THREE.BoxGeometry(2.2,0.15,1.0);
var cr2M=new THREE.Mesh(cr2Geo,matS);cr2M.position.set(0,1.25,0);corr2.add(cr2M);
corr2.position.set(-2.5,B+1.8,-2.2);corr2.rotation.y=-Math.PI/5;G.add(corr2);

var gate=new THREE.Group();gate.name='Gate';
var gp1=new THREE.Mesh(new THREE.BoxGeometry(0.3,2.5,0.3),matWood);gp1.position.set(-0.7,1.25,0);gate.add(gp1);
var gp2=new THREE.Mesh(new THREE.BoxGeometry(0.3,2.5,0.3),matWood);gp2.position.set(0.7,1.25,0);gate.add(gp2);
var gb=new THREE.Mesh(new THREE.BoxGeometry(1.8,0.2,0.3),matWood);gb.position.set(0,2.4,0);gate.add(gb);
var grf=makeRoof(2.0,0.6,2.5,0.6,0.3,'GateRoof');gate.add(grf);
gate.position.set(0,B+1.8,4.8);G.add(gate);

var xmasG=new THREE.Group();xmasG.name='ChristmasDecor';
var treeGeo=new THREE.ConeGeometry(0.3,1.0,6);
var treeM=new THREE.Mesh(treeGeo,matRed);treeM.position.set(1.5,B+2.3,3.5);xmasG.add(treeM);
var treeG2=new THREE.ConeGeometry(0.2,0.6,6);
var tree2=new THREE.Mesh(treeG2,matRed);tree2.position.set(-1.2,B+2.1,3.8);xmasG.add(tree2);
var starGeo=new THREE.OctahedronGeometry(0.08,0);
var starM=new THREE.Mesh(starGeo,matGold);starM.position.set(1.5,B+2.9,3.5);xmasG.add(starM);
var star2=new THREE.Mesh(starGeo,matGold);star2.position.set(-1.2,B+2.5,3.8);xmasG.add(star2);
for(var li=0;li<12;li++){
var lGeo2=new THREE.SphereGeometry(0.04,4,4);
var lMat=li%3===0?new THREE.MeshStandardMaterial({color:0xff2020,emissive:0xff1010,emissiveIntensity:0.6,roughness:0.3}):
li%3===1?new THREE.MeshStandardMaterial({color:0x20ff40,emissive:0x10cc30,emissiveIntensity:0.5,roughness:0.3}):
new THREE.MeshStandardMaterial({color:0xffcc00,emissive:0xffaa00,emissiveIntensity:0.5,roughness:0.3});
var lM2=new THREE.Mesh(lGeo2,lMat);
var la=li*Math.PI*2/12;
lM2.position.set(Math.cos(la)*2.8,B+4.5+Math.sin(li*0.8)*0.3,Math.sin(la)*2.8);
xmasG.add(lM2);}
for(var wi=0;wi<8;wi++){
var wChainGeo=new THREE.BoxGeometry(0.02,0.02,0.6);
var wChainM=new THREE.Mesh(wChainGeo,matGold);
var wa=wi*Math.PI/4;
wChainM.position.set(Math.cos(wa)*3.2,B+6.0,Math.sin(wa)*3.2);
wChainM.rotation.y=wa;xmasG.add(wChainM);
var bulbGeo=new THREE.SphereGeometry(0.035,4,4);
for(var bi=0;bi<3;bi++){
var bMat=bi%2===0?matWin:matRed;
var bulb=new THREE.Mesh(bulbGeo,bMat);
bulb.position.set(Math.cos(wa)*3.2,B+5.9+bi*0.15,Math.sin(wa)*3.2+bi*0.2-0.2);
bulb.rotation.y=wa;xmasG.add(bulb);}}
G.add(xmasG);

var snowAccG=new THREE.Group();snowAccG.name='SnowAccents';
for(var si=0;si<15;si++){
var sa=Math.random()*Math.PI*2;var sr=2+Math.random()*3;
var sGeo2=new THREE.SphereGeometry(0.05+Math.random()*0.08,4,3);
var sM=new THREE.Mesh(sGeo2,matSnow);
sM.position.set(Math.cos(sa)*sr,B+1.85+Math.random()*0.1,Math.sin(sa)*sr);
sM.scale.y=0.3;snowAccG.add(sM);}
for(var ri=0;ri<8;ri++){
var ra=ri*Math.PI/4;var rr=3.5;
var rsGeo=new THREE.BoxGeometry(0.6,0.03,0.15);
var rsM=new THREE.Mesh(rsGeo,matSnow);
rsM.position.set(Math.cos(ra)*rr,B+3.8+ri*0.8,Math.sin(ra)*rr);
rsM.rotation.y=ra;snowAccG.add(rsM);}
G.add(snowAccG);

var roofDetailG=new THREE.Group();roofDetailG.name='RoofTileDetail';
for(var t=0;t<5;t++){
var tw=[5.5,4.6,3.8,3.0,2.2][t];
var ty=[B+1.8+2.8,B+5.2+2.2,B+7.8+1.8,B+10.0+1.5,B+11.8+1.2][t];
var oh=[0.9,0.8,0.7,0.6,0.5][t];
var tileRows=Math.floor(tw/0.4);
for(var tr=0;tr<tileRows;tr++){
var tx=(tr-(tileRows-1)/2)*0.4;
var tGeo3=new THREE.BoxGeometry(0.06,0.04,tw+oh);
var tM3=new THREE.Mesh(tGeo3,matSD);
tM3.position.set(tx,ty-0.5,0);
tM3.rotation.x=0.3;tM3.rotation.y=Math.PI/2;
roofDetailG.add(tM3);}}
G.add(roofDetailG);

return G;}