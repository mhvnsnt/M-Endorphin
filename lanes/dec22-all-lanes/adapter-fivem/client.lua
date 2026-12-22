-- M-Endorphin Adapter #1 (FiveM) -- data loader skeleton.
-- Loads the proven-guide pack and exposes it to other resources.
-- HONEST SCOPE: this does NOT yet drive ped bones/animation in-game;
-- in-game integration is the named next job (see ../README.md).
-- No vendor/GPL code is included in this resource.
local raw = LoadResourceFile(GetCurrentResourceName(), 'guides_proven.json')
local guides = raw and json.decode(raw) or {}
exports('GetGuides', function() return guides end)
exports('GetGuide', function(key) return guides[key] end)
local n = 0
for _ in pairs(guides) do n = n + 1 end
print(('[m-endorphin-adapter] loaded %d proven guides'):format(n))
