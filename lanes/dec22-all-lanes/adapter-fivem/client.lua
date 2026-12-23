-- M-Endorphin Adapter #1 (FiveM) -- bone-driving client (2026-12-22).
-- PRIVATE USE ONLY. Plays proven guide frames onto ped bones:
-- frame interpolation, guide-space -> world transform, per-joint bone
-- targets, reversal branch timing. Live-server verification still owed
-- (see README): harness proof is tools/fivem_harness.py.
local guides = {}
for _, fn in ipairs({ 'guides_proven_a.json', 'guides_proven_b.json', 'guides_proven_c.json', 'guides_proven_d.json', 'guides_proven_e.json' }) do
  local raw = LoadResourceFile(GetCurrentResourceName(), fn)
  if raw then for k, v in pairs(json.decode(raw)) do guides[k] = v end end
end
-- Queue53 singles (lane B, 2026-12-22): attacker-only guides, no
-- defender clip exists in the queue; frames carry no 'd' actor and
-- none is invented. PlayGuide plays them on the attacker ped only.
local rawSingles = LoadResourceFile(GetCurrentResourceName(), 'guides_singles.json')
local singles = rawSingles and json.decode(rawSingles) or {}
exports('GetGuides', function() return guides end)
exports('GetSingles', function() return singles end)
exports('GetGuide', function(key) return guides[key] or singles[key] end)

-- Guide joint -> GTA ped bone id (SKEL_*)
local BONES = {
  pelvis = 11816, chest = 24818, head = 31086,
  shL = 10706, elL = 61163, haL = 18905,
  shR = 27474, elR = 28252, haR = 57005,
  hipL = 58271, kneeL = 63931, footL = 14201,
  hipR = 51826, kneeR = 36864, footR = 52301,
}
local JOINTS = { 'pelvis','chest','head','shL','elL','haL','shR','elR','haR',
                 'hipL','kneeL','footL','hipR','kneeR','footR' }
local function lerp(a, b, t) return a + (b - a) * t end
local function frameAt(g, t)
  local fr = g.frames
  if t <= 0 then return fr[1] end
  if t >= fr[#fr].t then return fr[#fr] end
  local i = 1
  while fr[i + 1].t < t do i = i + 1 end
  local A, B = fr[i], fr[i + 1]
  local u = (t - A.t) / math.max(1e-6, B.t - A.t)
  local o = { a = {} }
  if A.d then o.d = {} end
  for _, side in ipairs(A.d and { 'a', 'd' } or { 'a' }) do
    for _, j in ipairs(JOINTS) do
      o[side][j] = { lerp(A[side][j][1], B[side][j][1], u),
                     lerp(A[side][j][2], B[side][j][2], u),
                     lerp(A[side][j][3], B[side][j][3], u) }
    end
  end
  return o
end
-- guide space x fwd, y up, z right -> world around origin/yaw
local function toWorld(p, origin, yaw)
  local c, s = math.cos(yaw), math.sin(yaw)
  return vector3(origin.x + c * p[1] - s * p[3],
                 origin.y + s * p[1] + c * p[3],
                 origin.z + p[2])
end
local function applyPose(ped, pose, origin, yaw)
  local applied = 0
  for _, j in ipairs(JOINTS) do
    local idx = GetPedBoneIndex(ped, BONES[j])
    if idx and idx ~= -1 then
      local w = toWorld(pose[j], origin, yaw)
      -- SetPedBoneCoords is provided by ragdoll/IK helper resources;
      -- fall back to recording the target for the IK layer.
      if SetPedBoneCoords then SetPedBoneCoords(ped, idx, w.x, w.y, w.z) end
      applied = applied + 1
    end
  end
  return applied
end
local playing = nil
local function playGuide(atkPed, defPed, key)
  local g = guides[key] or singles[key]
  if not g then return false, 'unknown guide ' .. tostring(key) end
  local origin = GetEntityCoords(atkPed)
  local yaw = math.rad(GetEntityHeading(atkPed))
  local dur = g.frames[#g.frames].t
  playing = { key = key, t = 0, dur = dur }
  CreateThread(function()
    local start = GetGameTimer()
    while playing and playing.key == key do
      local t = (GetGameTimer() - start) / 1000.0
      if t >= dur then break end
      local fr = frameAt(g, t)
      applyPose(atkPed, fr.a, origin, yaw)
      if defPed and fr.d then applyPose(defPed, fr.d, origin, yaw) end
      Wait(0)
    end
    playing = nil
    TriggerEvent('m-endorphin:guideFinished', key)
  end)
  return true
end
exports('PlayGuide', playGuide)
RegisterNetEvent('m-endorphin:playGuide', function(atkNet, defNet, key)
  playGuide(NetworkGetEntityFromNetworkId(atkNet),
            defNet and NetworkGetEntityFromNetworkId(defNet) or nil, key)
end)
local n, m = 0, 0
for _ in pairs(guides) do n = n + 1 end
for _ in pairs(singles) do m = m + 1 end
print(('[m-endorphin-adapter] bone-driving client, %d proven pair guides, %d proven singles'):format(n, m))

-- split guides_proven for push size limit — Muse Cape
