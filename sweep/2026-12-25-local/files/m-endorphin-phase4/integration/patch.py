import pathlib, re
p = pathlib.Path.home()/"workspace/m-endorphin/playable3d/index.html"
s = p.read_text()
def rep(old,new,cnt=1):
    global s
    assert old in s, "MISSING: "+old[:120]
    s = s.replace(old,new,cnt)

# --- HUD buttons + controls ---
rep(""" <button data-a="strike">STRIKE*</button><button data-a="grapple">GRAPPLE*</button><button data-a="spear">SPEAR</button>
 <button data-a="clothes">CLOTHES-*</button><button data-a="dive">DIVE*</button><button data-a="reversal">REVERSE</button>
 <button data-a="jump">JUMP</button><button data-a="bail">BAIL</button><button data-a="reset">RESET</button>""",
""" <button data-a="strike">STRIKE</button><button data-a="grapple">GRAPPLE</button><button data-a="spear">SPEAR</button>
 <button data-a="clothes">CLOTHESLINE</button><button data-a="lariat">LARIAT</button><button data-a="bigboot">BIG BOOT</button>
 <button data-a="throw">THROW</button><button data-a="rope">ROPE</button><button data-a="reversal">REVERSE</button>
 <button data-a="dive">DIVE*</button><button data-a="bail">BAIL</button><button data-a="reset">RESET</button>""")
rep(""" <b>WASD / ←↑↓→</b> move &nbsp;<b>Shift</b> run &nbsp;<b>Space</b> jump &nbsp;<b>J</b> strike &nbsp;<b>K</b> grapple/grab
 &nbsp;<b>L</b> spear &nbsp;<b>I</b> clothesline &nbsp;<b>O</b> dive / Swanton off ropes &nbsp;<b>R</b> reversal
 &nbsp;<b>B</b> bail &nbsp;<b>T</b> reset match<br>
 <span style="color:#ffb84d">SPEAR + knee reversal = real WWE 2K guides (Spear 4 motion 42596, motion 938 reversal branch).
 * strike/grapple/clothesline/dive = placeholder poses, NOT-YET-REAL animation, pending real 2K guide replacement.</span>""",
""" <b>WASD / ←↑↓→</b> move &nbsp;<b>Shift</b> run &nbsp;<b>J</b> strike &nbsp;<b>K</b> grapple lock-up &nbsp;<b>G</b> throw
 &nbsp;<b>L</b> spear &nbsp;<b>I</b> clothesline &nbsp;<b>H</b> lariat &nbsp;<b>U</b> big boot &nbsp;<b>Y</b> rope setup
 &nbsp;<b>M</b> movement guide &nbsp;<b>N</b> next guide in registry (all 85) &nbsp;<b>R</b> reversal &nbsp;<b>O</b> dive*
 &nbsp;<b>B</b> bail &nbsp;<b>T</b> reset &nbsp;(repeat a move key to cycle its real variants)<br>
 <span style="color:#9fe8b0">Every move above = REAL WWE 2K guide data, file-given name + motion id on the banner, both bodies.</span>
 <span style="color:#ffb84d">* DIVE/Swanton only = NOT-YET-REAL placeholder (0 real guides held, fetch job F3) — never presented as the move.</span>""")
rep('<script src="guides.js"></script>',
 '<script src="guides.js"></script>\n<script src="guides_wave1.js"></script>\n<script src="guides_rope.js"></script>')

# --- guideFrame: singles have no d ---
rep(""" for(const side of['a','d'])for(const j of JOINTS)
  o[side][j]=[lerp(A[side][j][0],B[side][j][0],u),lerp(A[side][j][1],B[side][j][1],u),lerp(A[side][j][2],B[side][j][2],u)];""",
""" for(const side of['a','d']){if(!A[side]){o[side]=null;continue}for(const j of JOINTS)
  o[side][j]=[lerp(A[side][j][0],B[side][j][0],u),lerp(A[side][j][1],B[side][j][1],u),lerp(A[side][j][2],B[side][j][2],u)]}""")

# --- registry + move table (insert before game state) ---
registry = r'''
/* ---- PHASE 4 GUIDE REGISTRY (ORGANIZATION_PLAN generalized) ----
   Every extracted real WWE 2K guide is playable: guides.js (Spear 4
   42596 + 938 reversal branch) + guides_wave1.js (72) +
   guides_rope.js (11) = 85 guides. Banner name/motion always come
   from the guide's own file-given fields, so a placeholder can
   never wear a real move's name. N cycles the whole registry. */
const GUIDE_REGISTRY={};
for(const src of[window.GUIDES||{},window.GUIDES_WAVE1||{},window.ROPE_GUIDES||{}])
 for(const[k,g]of Object.entries(src)){const fr=g.frames,f0=fr[0],fN=fr[fr.length-1];
  g.key=k;g.paired=!!f0.d;g.dur=fN.t;
  g.sep0=g.paired?Math.hypot(f0.d.pelvis[0]-f0.a.pelvis[0],f0.d.pelvis[2]-f0.a.pelvis[2]):0;
  g.endAy=fN.a.pelvis[1];g.endDy=g.paired?fN.d.pelvis[1]:null;
  GUIDE_REGISTRY[k]=g}
const REG_KEYS=Object.keys(GUIDE_REGISTRY).sort();
window.__guideRegistry=REG_KEYS.map(k=>{const g=GUIDE_REGISTRY[k];
 return{key:k,name:g.name,move_id:g.move_id,family:g.family||null,paired:g.paired,dur:+g.dur.toFixed(2)}});
window.__guideLog=[];
/* headline move table: input -> real variant guides (repeat = cycle) */
const MOVE_TABLE={
 strike:{dmg:7,speed:3.9,variants:['strike_motion42583_BB695FE7','strike_motion42590_3312F90C']},
 clothes:{dmg:12,speed:4.6,variants:['clothesline_motion42556_64EC6B67','clothesline_motion50723_2F14D2D6']},
 lariat:{dmg:12,speed:4.4,variants:['lariat_motion42670_3B39B104','lariat_motion50451_7292019E','lariat_motion50577_8F69C829','lariat_motion50451_7276F19E']},
 bigboot:{dmg:11,speed:3.4,variants:['big_boot_motion42569_26B5202E','big_boot_motion42597_C79B14F2']},
 spear:{dmg:14,speed:5.1,variants:['spear4','spear_motion42552_6C613A25','spear_motion42635_0CC9CB28','spear_motion1284_A455A245']},
 grapple:{dmg:2,speed:2.7,variants:['grapple_lockup_motion100_80B93559','grapple_lockup_motion100_7050E259']},
 throw:{dmg:12,speed:2.7,variants:['grapple_throw_motion50254_6A0FAF0D','grapple_throw_motion50024_D97DBDBF','grapple_throw_motion50501_A0D48ABF']},
 rope:{dmg:10,speed:0,variants:['rope_climb_155','rope_climb_154','reach_grab_top_rope_corner_4852','reach_corner_grab_rope_left_4848','reach_grab_top_rope_near_corner_4763','old_school_rope_walk_33008','rope_grab_135','slingshot_dropkick_42565','slingshot_backbreaker_50411','middle_rope_draped_recovery_250','tbd220_turnbuckle_segment']},
 movement:{dmg:0,speed:0,variants:REG_KEYS.filter(k=>k.startsWith('movement_'))},
};
const variantIdx={};
function nextVariant(act){const v=MOVE_TABLE[act].variants;
 const i=(variantIdx[act]=(variantIdx[act]??-1)+1)%v.length;return v[i]}
'''
rep("/* ---- game state ---- */", registry+"\n/* ---- game state ---- */")

# --- tryAction: guide actions replace hand-tooled ---
old_try = s[s.index("function tryAction(f,act){"):s.index("function startDive(f){")]
new_try = r'''function tryAction(f,act){const o=f.opp;
 if(act==='reset'){resetMatch();return}
 if(f.state==='ko')return;
 if(act==='reversal'){tryReversal(f);return}
 if(f.busy())return;
 if(act==='jump'&&!f.air){f.vy=3.6;f.air=true;f.stam=clamp(f.stam-4,0,100);return}
 if(act==='bail'){f.setState('bail',2);f.stiff=.07;const fw=f.fwd();
   f.body.addVel([fw[0]*2.2,2.4,fw[1]*2.2],1/60);banner(f.name+' BAILS!','motors loose — ragdoll');return}
 if(act==='dive'){startDive(f);return}
 if(act==='nextguide'){const i=(variantIdx.__reg=(variantIdx.__reg??-1)+1)%REG_KEYS.length;
   playGuideKey(REG_KEYS[i],f);return}
 if(MOVE_TABLE[act]){playGuideKey(MATRIX&&act==='spear'?'spear4':nextVariant(act),f,act);return}
}
/* Play any registry guide: paired guides run in to source separation
   then both bodies perform the guide; singles perform on the actor
   (receiver sell is not in a single-actor source clip, none faked). */
function playGuideKey(key,f,act){const g=GUIDE_REGISTRY[key];if(!g)return false;
 const o=f.opp;
 if(g.paired&&(o.state==='down'||o.state==='ko')){banner(g.name.toUpperCase()+' — NO TARGET','opponent is down');return false}
 f.faceOpp();f.stam=clamp(f.stam-8,0,100);
 const speed=act&&MOVE_TABLE[act]?MOVE_TABLE[act].speed:(key==='spear4'?f.spearSpeed||5.1:4.2);
 if(!g.paired||speed===0||f.dist()<=Math.max(.55,g.sep0)+.15){startGuide(key,f,o,{act});return true}
 f.pendingKey={key,act,speed};f.setState('guideRun',2.4);
 banner(g.name.toUpperCase()+'!',f===P?'closing in — R reverses for CPU':'PRESS R TO REVERSE!');
 return true}
window.__playGuide=(key,who)=>playGuideKey(key,who==='C'?C:P);
'''
s = s.replace(old_try,new_try)

# --- startGuide generalized ---
old_sg = s[s.index("function startGuide(kind,atk,def){"):s.index("function tryReversal(f){")]
new_sg = r'''function startGuide(kind,atk,def,optsIn){ /* any registry key */
 const g=GUIDE_REGISTRY[kind];if(!g)return;
 const fr=g.frames[0];atk.faceOpp();
 const opts=Object.assign({},(kind==='spear4'&&atk.pendingGuide)||{},optsIn||{});
 atk.pendingGuide=null;atk.pendingKey=null;
 const a=atk.angle+(opts.entryAngleDeg||0)*Math.PI/180,F=[Math.cos(a),Math.sin(a)],L=[Math.sin(a),-Math.cos(a)];
 /* paired: defender guide pelvis lands on real defender (J_Opponent
    alignment); single: attacker guide pelvis lands on the actor */
 const anchor=g.paired?fr.d.pelvis:fr.a.pelvis,home=g.paired?def.root:atk.root;
 const origin=[home[0]-(F[0]*anchor[0]-L[0]*anchor[2]),home[1]-(F[1]*anchor[0]-L[1]*anchor[2])];
 const motion=String(g.move_id||'').replace('motion_','motion ');
 if(kind==='rev938')banner('REVERSAL — KNEE!','motion 938 opponent REVERSAL branch of “Spear opp on Apron” — attacker bounces back');
 else banner(g.name.toUpperCase()+'!','real WWE 2K guide · '+motion+(g.paired?' · paired, both bodies':' · single-actor guide')+' · '+(g.family||'rope/setup'));
 PHYS.reset();
 const entry=atk.body.diag(),defEntry=def.body.diag();
 const speed=opts.speed||atk.spearSpeed||5.1;
 const mf=clamp((atk.body.totalMass*speed)/(98*5.1)*(88/def.body.totalMass),.3,2.2);
 guideMove={kind,g,t:0,origin,angle:a,atk,def,opts,speed,mf,act:opts.act||null,
  rate:kind==='spear4'?clamp(speed/5.1,.8,1.5):1,dur:g.dur,
  entrySpeed:entry.speed,entryMomentum:atk.body.totalMass*speed,
  entryKE:.5*atk.body.totalMass*speed*speed,
  defStart:[...defEntry.com],defMom0:defEntry.momVec,defYaw0:defEntry.yaw,defPeakSpeed:0,defPeakOmega:0,atkPeakOmega:0,
  defDrift:opts.defVel?[opts.defVel[0],0,opts.defVel[1]]:[0,0,0]};
 if(opts.defVel)def.body.addVel([opts.defVel[0],opts.defVel[2]||0,opts.defVel[1]],1/60);
 if(opts.turnDeg)def.angle+=opts.turnDeg*Math.PI/180;
 atk.setState('guideAtk',guideMove.dur);
 if(g.paired){def.setState('guideDef',guideMove.dur);def.faceOpp()}
 shake=Math.max(shake,kind==='spear4'?.35:.22)}
'''
s = s.replace(old_sg,new_sg)

# --- tryReversal generalized ---
old_tr = s[s.index("function tryReversal(f){"):s.index("/* ---- AI ---- */")]
new_tr = r'''function tryReversal(f){const o=f.opp;
 /* vs a running-in spear/clothesline/lariat or an early spear guide:
    the real motion-938 opponent REVERSAL branch pair */
 if(o.state==='guideRun'&&f.state==='stand'&&f.dist()<2.6&&
    ['spear','clothes','lariat'].includes(o.pendingKey&&o.pendingKey.act)){
   startGuide('rev938',o,f);o.damage(7);return true}
 if(guideMove&&guideMove.def===f&&guideMove.t<Math.min(.5,guideMove.dur*.22)&&
    (guideMove.g.family==='spear'||guideMove.kind==='spear4')){
   const atk=guideMove.atk;guideMove=null;startGuide('rev938',atk,f);atk.damage(7);return true}
 /* vs other early paired guides: real reversal pair, reverser = a */
 if(guideMove&&guideMove.def===f&&guideMove.t<Math.min(.6,guideMove.dur*.25)&&
    guideMove.kind!=='rev938'){
   const atk=guideMove.atk;guideMove=null;
   startGuide('reversal_motion42555_3FACEDF6',f,atk);atk.damage(6);return true}
 if(o.state==='guideRun'&&f.state==='stand'&&f.dist()<1.8){
   o.setState('stumble',.85);f.setState('sell',.35);
   banner('REVERSAL!','ducked it — attacker stumbles past');return true}
 return false}
'''
s = s.replace(old_tr,new_tr)

# --- AI: new actions + reversal windows ---
rep(""" if(o.state==='grappleAtk'&&f.state==='grappleDef'){
   if(demoForceReverse&&o.t>.35){demoForceReverse=false;tryReversal(f);return}
   if(!DEMO&&o.t>.3&&rnd()<.012){tryReversal(f);return}}
 if(o.state==='spearRun'&&f.state==='stand'&&f.dist()<2.1&&!DEMO&&rnd()<.02){tryReversal(f);return}""",
""" if(guideMove&&guideMove.def===f&&guideMove.t<.4){
   if(demoForceReverse){demoForceReverse=false;tryReversal(f);return}
   if(!DEMO&&rnd()<.02){tryReversal(f);return}}
 if(o.state==='guideRun'&&f.state==='stand'&&f.dist()<2.1&&!DEMO&&rnd()<.02){tryReversal(f);return}""")
rep(""" if(f.atkCd<=0&&o.state!=='down'){
   if(d<1.2){const r=rnd();tryAction(f,r<.45?'strike':r<.8?'grapple':'clothes');f.atkCd=1.1+rnd()*1.4}
   else if(d>2.2&&d<4.6&&rnd()<.5){tryAction(f,rnd()<.65?'spear':'clothes');f.atkCd=2.2+rnd()*2}
   else if(d>1.2&&d<2.2&&rnd()<.4){tryAction(f,'clothes');f.atkCd=1.6+rnd()}}""",
""" if(f.atkCd<=0&&o.state!=='down'){
   const pool=d<1.3?['strike','grapple','throw','bigboot','lariat']:
     d<2.4?['clothes','lariat','bigboot','strike']:['spear','clothes','lariat','rope'];
   tryAction(f,pool[(rnd()*pool.length)|0]);f.atkCd=1.6+rnd()*2.2}""")

# --- updateFighter: guideRun replaces strike/grappleAtk/spearRun/clothes cases ---
start=s.index(" case 'strike':{"); end=s.index(" case 'climb':{")
new_cases = r''' case 'guideRun':{pose=runPose(f.phase);pitch=.42;stiff=.92;f.phase+=dt*11;f.faceOpp();
   const pk=f.pendingKey;
   if(!pk){f.setState('stand');break}
   if(o.state==='down'||o.state==='ko'){f.pendingKey=null;f.setState('stumble',.9);
     banner('WHIFFS!','target down — stumble');break}
   const g=GUIDE_REGISTRY[pk.key],trig=Math.max(.55,g.sep0)+.12;
   if(f.dist()<=trig){startGuide(pk.key,f,o,{act:pk.act,speed:pk.speed});break}
   const sp=pk.key==='spear4'?(f.spearSpeed||5.1):pk.speed;
   rootY=.95+((f.pendingGuide&&f.pendingGuide.atkYOff)||0);
   f.root[0]+=fw[0]*sp*dt;f.root[1]+=fw[1]*sp*dt;
   if(f.t>=f.dur){f.pendingKey=null;f.setState('stumble',.9);
     banner(g.name.toUpperCase()+' WHIFFS!','ran past — stumble + catch')}
   break}
'''
s = s[:start]+new_cases+s[end:]

# climb/dive banners: NOT-YET-REAL explicit
rep("banner('SWANTON DIVE!','off the top rope')",
    "banner('DIVE* — NOT-YET-REAL','placeholder only, no real Swanton guide held (fetch job F3)')")
rep("banner('SWANTON CONNECTS! *','both to the mat · *placeholder pose, NOT-YET-REAL animation')",
    "banner('DIVE* CONNECTS — NOT-YET-REAL','placeholder pose, NOT a real 2K Swanton (fetch job F3)')")
rep("banner('TO THE TOP ROPE! *','dive incoming · *placeholder pose, NOT-YET-REAL animation')",
    "banner('TO THE TOP ROPE! *','*placeholder climb+dive, NOT-YET-REAL — real climb = Y rope guides')")
rep("banner('DIVING ATTACK!','')",
    "banner('DIVING ATTACK* — NOT-YET-REAL','placeholder pose, no real dive guide held (fetch job F3)')")

# --- updateGuide: singles + generalized end ---
rep("const atkT=placeGuide(fr.a,gm.origin,gm.angle),defT=placeGuide(fr.d,gm.origin,gm.angle);",
    "const atkT=placeGuide(fr.a,gm.origin,gm.angle),defT=fr.d?placeGuide(fr.d,gm.origin,gm.angle):null;")
rep(""" for(const j of JOINTS){atkT[j][1]+=(o.atkYOff||0);
  atkT[j][0]-=Fx*deflect;atkT[j][2]-=Fz*deflect;
  defT[j][0]+=Fx*carry;defT[j][2]+=Fz*carry;
  defT[j][0]+=gm.defDrift[0]*Math.min(gm.t,.5);defT[j][2]+=gm.defDrift[2]*Math.min(gm.t,.5);
  defT[j][1]+=(o.defYOff||0)*Math.max(0,1-gm.t*1.4)}""",
""" for(const j of JOINTS){atkT[j][1]+=(o.atkYOff||0);
  atkT[j][0]-=Fx*deflect;atkT[j][2]-=Fz*deflect;
  if(defT){defT[j][0]+=Fx*carry;defT[j][2]+=Fz*carry;
  defT[j][0]+=gm.defDrift[0]*Math.min(gm.t,.5);defT[j][2]+=gm.defDrift[2]*Math.min(gm.t,.5);
  defT[j][1]+=(o.defYOff||0)*Math.max(0,1-gm.t*1.4)}}""")
rep(""" else{sa=gm.t<.4?.8:.72;sd=.9}
 gm.atk.body.targets=atkT;gm.def.body.targets=defT;
 {let ea=0,ed=0;for(const j of JOINTS){
   ea+=len(sub(gm.atk.body.p[j],atkT[j]));ed+=len(sub(gm.def.body.p[j],defT[j]))}""",
""" else{sa=.86;sd=.82} /* base-exact both bodies, every guide */
 gm.atk.body.targets=atkT;if(defT)gm.def.body.targets=defT;
 {let ea=0,ed=0;for(const j of JOINTS){
   ea+=len(sub(gm.atk.body.p[j],atkT[j]));if(defT)ed+=len(sub(gm.def.body.p[j],defT[j]))}""")
rep("for(const j of JOINTS){gm.atk.body.motorK[j]=sa;gm.def.body.motorK[j]=sd}",
    "for(const j of JOINTS){gm.atk.body.motorK[j]=sa;if(defT)gm.def.body.motorK[j]=sd}")
# generalized end-of-guide
old_end = s[s.index("   else{atk.setState('stumble',1);const fw=def.fwd();atk.vel=[fw[0]*2.4,fw[1]*2.4];"):s.index("/* ---- input ---- */")]
new_end = r'''   else if(kind==='rev938'){atk.setState('stumble',1);const fw=def.fwd();atk.vel=[fw[0]*2.4,fw[1]*2.4];
     def.setState('stand');banner('KNEE REVERSAL WORKS!','attacker bounced back, stumbling')}
   else{/* end states read from the source guide's own final pelvis
     heights; damage from the move table; physics knockback from
     measured momentum transfer */
     const endState=(f,y)=>{if(f.state==='ko')return;
       if(y<.4)f.setState('down',2.2);else if(y<.75)f.setState('getup',.9);else f.setState('stand')};
     const dmg=gm.act&&MOVE_TABLE[gm.act]?MOVE_TABLE[gm.act].dmg:8;
     if(gm.g.paired&&dmg)def.damage(dmg);
     endState(atk,gm.g.endAy);if(gm.g.paired)endState(def,gm.g.endDy);
     banner(gm.g.name.toUpperCase()+(gm.g.paired?' CONNECTS!':' — DONE'),
       'real guide '+String(gm.g.move_id).replace('motion_','motion ')+
       ' · tracking err atk '+((gm.errMaxA||0)*100).toFixed(0)+'cm'+
       (gm.g.paired?' / def '+((gm.errMaxD||0)*100).toFixed(0)+'cm · dmg '+dmg:' · single-actor'))}
   window.__guideLog.push({key:kind,name:gm.g.name,move_id:gm.g.move_id,
     paired:gm.g.paired,dur:+gm.dur.toFixed(2),
     errMaxA:+(gm.errMaxA||0).toFixed(3),errMaxD:+(gm.errMaxD||0).toFixed(3)});
 }
}
/* ---- input ---- */
'''
s = s.replace(old_end,new_end)

# --- keymap + prompt window ---
rep("""const KEYMAP={KeyJ:'strike',KeyK:'grapple',KeyL:'spear',KeyI:'clothes',KeyO:'dive',
 KeyR:'reversal',KeyB:'bail',KeyT:'reset',Space:'jump'};""",
"""const KEYMAP={KeyJ:'strike',KeyK:'grapple',KeyG:'throw',KeyL:'spear',KeyI:'clothes',
 KeyH:'lariat',KeyU:'bigboot',KeyY:'rope',KeyM:'movement',KeyN:'nextguide',KeyO:'dive',
 KeyR:'reversal',KeyB:'bail',KeyT:'reset',Space:'jump'};""")
rep(""" const revWindow=(C.state==='grappleAtk'&&P.state==='grappleDef')||
   (C.state==='spearRun'&&P.dist()<2.6);""",
""" const revWindow=(C.state==='guideRun'&&P.dist()<2.6)||
   (guideMove&&guideMove.def===P&&guideMove.t<.6);""")
rep("banner('FIGHT!','J strike · K grapple · L spear · O dive off the ropes')",
    "banner('FIGHT!','J strike · K grapple · G throw · L spear · I clothesline · H lariat · U big boot · Y rope')")
# camera hot states
s=s.replace("'strike','grappleAtk','grappleDef','clothes',\n   'spearRun','dive','climb','down','ko','getup'",
            "'guideRun','guideAtk','guideDef','dive','climb','down','ko','getup'")
s=s.replace("['strike','grappleAtk','grappleDef','clothes','spearRun','dive',\n   'climb','down','ko','getup']",
            "['guideRun','guideAtk','guideDef','dive','climb','down','ko','getup']")

# --- demo director: queue through same action system ---
start=s.index("/* ---- demo director"); end=s.index("/* ---- sim step ---- */")
demo = r'''/* ---- demo director: scripted inputs through the same action
   system a player uses; queue advances on guide completion ---- */
let demoT=0,demoStep=0,demoPhase='wait',demoWait=1.2,demoMarks=null;
const DEMO_QUEUE=[
 {banner:['DEMO MATCH','real WWE 2K guides only — file-given name + motion on every banner']},
 {act:'strike',who:'P'},                 /* Running Forearm Smash 3 */
 {act:'clothes',who:'P'},                /* Clothesline 14 */
 {act:'bigboot',who:'C'},                /* Big Boot 10 */
 {act:'lariat',who:'P'},                 /* Running Lariat */
 {act:'grapple',who:'P'},                /* Waist Lock Grab & Lockup */
 {act:'throw',who:'P'},                  /* Hip Toss 1 */
 {act:'spear',who:'P'},                  /* Spear 4 + physics */
 {act:'spear',who:'C',reverse:true},     /* CPU spear -> 938 reversal */
 {key:'rope_climb_155',who:'P'},         /* Five Star Rope Climb */
 {key:'old_school_rope_walk_33008',who:'P'}, /* Old School rope walk */
 {key:'slingshot_dropkick_42565',who:'P'},   /* apron slingshot single */
 {key:'movement_motion63_13811027',who:'P'}, /* movement single, id only */
 {act:'dive',who:'P',rope:true},         /* NOT-YET-REAL labelled */
 {banner:['DEMO COMPLETE','85 real guides in registry (N cycles all) · dive* NOT-YET-REAL fetch F3']},
];
function demoUpdate(dt){demoT+=dt;
 const item=DEMO_QUEUE[demoStep];if(!item){P.move=[0,0];return}
 const busy=guideMove||['guideRun','guideAtk','guideDef','down','getup','dive','climb','stumble','sell','bail'].includes(P.state)||
   ['guideRun','guideAtk','guideDef','down','getup','dive','climb','stumble','sell','bail'].includes(C.state);
 if(demoPhase==='wait'){demoWait-=dt;P.move=[0,0];
   if(demoWait<=0&&!busy){demoPhase='position';
     demoMarks=item.rope?{P:[-3.1,0],C:[.6,0]}:{P:[-1.7,0],C:[.9,0]};
     P.hp=C.hp=100}return}
 if(demoPhase==='position'){
   let done=true;
   for(const[f,m]of[[P,demoMarks.P],[C,demoMarks.C]]){
     const dx=m[0]-f.root[0],dz=m[1]-f.root[1],d=Math.hypot(dx,dz);
     if(d>.3){done=false;f.move=[dx/d,dz/d];f.run=d>1.5}else f.move=[0,0]}
   if(done&&!busy){demoPhase='fire'}return}
 if(demoPhase==='fire'){
   if(item.banner)banner(item.banner[0],item.banner[1]);
   else if(item.key)playGuideKey(item.key,item.who==='C'?C:P);
   else tryAction(item.who==='C'?C:P,item.act);
   if(item.reverse)setTimeout(()=>{},0),demoForceReverse=true;
   demoPhase='run';demoWait=0;return}
 if(demoPhase==='run'){demoWait+=dt;
   if(item.reverse&&guideMove&&guideMove.def===P&&guideMove.t>.05){
     demoForceReverse=false;tryReversal(P)}
   if((!busy&&demoWait>1)||demoWait>16){demoStep++;demoPhase='wait';demoWait=.7}}
}
'''
s = s[:start]+demo+s[end:]
# AI demo target logic conflicts: in DEMO, aiThink returns via demoAITarget; make CPU follow demo marks instead
rep(""" if(DEMO){if(demoAITarget){const dx=demoAITarget[0]-f.root[0],dz=demoAITarget[1]-f.root[1],d=Math.hypot(dx,dz);
    if(d>.25){f.move=[dx/d,dz/d];f.run=d>1.6}}return}""",
""" if(DEMO)return; /* demo director drives both fighters' marks */""")
# __state add guideLog + registry count
rep("guide:guideMove?guideMove.kind:null,lastGuide:window.__lastGuide||null,",
    "guide:guideMove?guideMove.kind:null,lastGuide:window.__lastGuide||null,guideLog:window.__guideLog,registry:REG_KEYS.length,demoStep,")
p.write_text(s)
print("patched", len(s))
