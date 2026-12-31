-- Phase 496 : écrit une ligne à chaque changement d'écran, de curseur ou de bouton. Ne change rien au jeu. Un bouton enfoncé vaut 0 dans getButtons.
local h = assert(io.open(os.getenv("PSO_JOURNAL"), "w"))
local m = flycast.memory
local NOMS = { [0] = "TITRE", [4] = "SELECT GAME MODE", [5] = "DIFFICULTÉ", [6] = "PAS DE FAI", [7] = "AVIS DES FRAIS", [8] = "MOT DE PASSE FAI",
  [9] = "IDENTIFIANT", [10] = "NUMÉRO DE SÉRIE", [12] = "AVIS DU SERVEUR", [13] = "RÈGLES", [14] = "CHOIX DU FAI", [20] = "LICENCE", [24] = "SELECT EPISODE" }
local MODES = { [2] = "menus", [11] = "menus", [15] = "HORS LIGNE", [16] = "EN LIGNE", [31] = "numérotation" }
local BOUTONS = { { 2, "A" }, { 1, "B" }, { 10, "X" }, { 9, "Y" }, { 3, "START" }, { 4, "HAUT" }, { 5, "BAS" }, { 6, "GAUCHE" }, { 7, "DROITE" } }
local image, avant, touches = 0, "", nil

local function mot(a) return m.read32(a) & 0xFFFFFFFF end

local function pas()
  image = image + 1
  local mode, ecran, retour, o = mot(0x8C42D600), mot(0x8C334B78), mot(0x8C42D608), mot(0x8C4F3944)
  local menu = mode == 2 or mode == 11
  local curseur = (menu and (ecran == 4 or ecran == 24) and o > 0x8C010000 and o < 0x8D000000) and mot(o + 0x24) or "-"
  local l = string.format("mode %d (%s)  écran %d (%s)  curseur %s  retour %d  réseau_prêt %d  étage %d", mode, MODES[mode] or "?", ecran,
    menu and NOMS[ecran] or "-", tostring(curseur), retour, mot(0x8C472700), mot(0x8C45C904))
  if l ~= avant then
    h:write(string.format("%s  image %7d  %s\n", os.date("%H:%M:%S"), image, l)); h:flush(); avant = l
  end
  local ok, b = pcall(flycast.input.getButtons, 1)
  if ok and b ~= touches then
    local t = {}
    for _, x in ipairs(BOUTONS) do if (b >> x[1]) & 1 == 0 then t[#t + 1] = x[2] end end
    h:write(string.format("%s  image %7d      boutons : %s\n", os.date("%H:%M:%S"), image, #t > 0 and table.concat(t, " ") or "aucun")); h:flush(); touches = b
  end
end

flycast_callbacks = { vblank = function() local ok, e = pcall(pas); if not ok and e ~= avant then h:write("erreur : " .. tostring(e) .. "\n"); h:flush(); avant = e end end }
