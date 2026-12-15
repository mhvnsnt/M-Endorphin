// Playable-lane entry point. Browser-safe (no node imports).
// Usage (playable lane, after importing OpenDMS modules + three):
//   import { guideToScene, positionsToClip, adaptStuntPreset } from
//     '../opendms-wiring/src/guideToOpenDMS.mjs';
//   import { buildWiredTimeline, exportWired } from
//     '../opendms-wiring/src/playable.mjs';
//   const scene = guideToScene(THREE, SKELETON_TREE, guideJson);
//   const { timeline, cache, triggers } = buildWiredTimeline(OD, THREE, scene, 240);
//   const bvh = exportWired(OD, cache).bvhAttacker;
// OD = { physics:{initPhysics,getWorld,stepPhysics}, character:{BiomechanicalCharacter,SKELETON_TREE},
//        behaviors:{DMSBehaviorEngine}, timeline:{TimelineEngine},
//        exportBVH:{exportToBVH}, exportGLB:{exportArmatureToGLB,exportSceneToGLB} }
// In Node, loadOpenDMS() from guideToOpenDMS.mjs builds OD for you.
// Our running/targeting/IK stays on top: approach clips (positionsToClip)
// close the distance; OpenDMS behaviours (tackle proximity, reachHold wrap,
// hitReaction, catchFall, grab coupling) fire from there.
export function buildWiredTimeline(OD, THREE, scene, totalFrames = 240) {
  const world = OD.physics.getWorld();
  const threeScene = new THREE.Scene();
  const chars = {};
  for (const [actorId, st] of Object.entries(scene.staging)) {
    chars[actorId] = new OD.character.BiomechanicalCharacter(
      world, threeScene, st.spawn, actorId === 'actor-1' ? 0 : 1);
  }
  const timeline = new OD.timeline.TimelineEngine(chars['actor-1'],
    new OD.behaviors.DMSBehaviorEngine(chars['actor-1']));
  timeline.registerActor('actor-2', { id: 'actor-2', name: 'Actor 2 (Attacker)',
    character: chars['actor-2'], dmsEngine: new OD.behaviors.DMSBehaviorEngine(chars['actor-2']) });
  timeline.totalFrames = totalFrames;
  for (const clip of Object.values(scene.clips)) timeline.registerCustomAnimation(clip);
  const layers = scene.layers.map((l) => timeline.addLayer({ ...l }));
  return { timeline, chars, layers,
    bake() {
      for (let f = 0; f < totalFrames; f++)
        timeline.stepSingleSimulationFrame(f, OD.physics.stepPhysics);
      return { cache: timeline.simulationCache,
        triggers: layers.filter((l) => l.isTriggered).map((l) => ({
          name: l.name, behavior: l.behavior || l.type, actorId: l.actorId,
          triggerType: l.triggerType, triggeredAtFrame: l.triggeredAtFrame })) };
    } };
}
export function exportWired(OD, cache, chars = null) {
  return {
    bvhDefender: OD.exportBVH.exportToBVH(cache, 60, { actorId: 'actor-1' }),
    bvhAttacker: OD.exportBVH.exportToBVH(cache, 60, { actorId: 'actor-2' }),
    armatureGLB: () => OD.exportGLB.exportArmatureToGLB(cache, 60, { actorId: 'actor-2' }),
    sceneGLB: chars ? () => OD.exportGLB.exportSceneToGLB(
      chars['actor-1'], null, cache, 60, { actor2Character: chars['actor-2'] }) : null,
  };
}
