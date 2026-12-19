-- Pont entre tests/jeu/pilote.py et Flycast : à chaque image, exécute DOSSIER/ordre.lua s'il existe et écrit la réponse.
local D = os.getenv("PSO_PONT")
local f = flycast
local images, attente, n = 0, nil, 0

local function repondre(id, ok, v)
  local h = io.open(D .. "/reponse.tmp", "wb")
  h:write(id, "\n", ok and "ok" or "erreur", "\n", tostring(v == nil and "" or v))
  h:close()
  os.rename(D .. "/reponse.tmp", D .. "/reponse")
end

-- env des ordres : R32(a), W32(a, v), attendre(n, fn) ...
function lire(a, nb)
  local t = {}
  for i = 0, nb - 1, 4 do t[#t + 1] = string.format("%08x", f.memory.read32(a + i) & 0xFFFFFFFF) end
  return table.concat(t)
end

local function pas()
  images = images + 1
  if attente then
    local fini, v = attente.fn(images - attente.debut)
    if fini then local id = attente.id; attente = nil; repondre(id, true, v) end
    return
  end
  local h = io.open(D .. "/ordre.lua", "rb")
  if not h then return end
  local s = h:read("a"); h:close(); os.remove(D .. "/ordre.lua")
  local id = s:match("^%-%-(%d+)")
  local g, e = load(s, "ordre")
  if not g then repondre(id, false, e); return end
  local ok, v, fn = pcall(g)
  if not ok then repondre(id, false, v)
  elseif type(v) == "function" then attente = {fn = v, debut = images, id = id}
  else repondre(id, true, v) end
end

flycast_callbacks = {
  vblank = function()
    local ok, e = pcall(pas)
    if not ok then attente = nil; repondre("0", false, e) end
  end,
}
IMAGES = function() return images end
