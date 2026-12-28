--!nocheck
-- Plays one After The Door film inside Roblox Studio: open the place, press Play, record the screen.
-- Everything is built from plain parts, and every frame depends only on the film clock, so lag never shifts the timing.
local FILM = game:GetService("HttpService"):JSONDecode([==[__FILM__]==])
local Lighting = game:GetService("Lighting")
local cam = workspace.CurrentCamera
local V, C, A, rad, sin = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.sin
local AWAY = C(0, 4000, 0)
local HEAD_Y = 4.35 -- height of a standing character's head
local MOON = V(0, 74, -190)

local world = Instance.new("Folder")
world.Name = "Film"
world.Parent = workspace

local function part(size, color, cf, opts)
	opts = opts or {}
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CastShadow = true, false, not opts.neon
	p.Material = opts.neon and Enum.Material.Neon or Enum.Material.SmoothPlastic
	p.Size, p.Color = size, type(color) == "string" and Color3.fromHex(color) or color
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if opts.shape == "Cylinder" then p.Shape = Enum.PartType.Cylinder end -- its axis is X
	if opts.shape == "Egg" then -- a ball that can be stretched
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	end
	p.CFrame = cf or AWAY
	p.Parent = world
	return p
end

local function clamp(x) return math.clamp(x, 0, 1) end
local function smooth(x) x = clamp(x) return x * x * (3 - 2 * x) end

---------------------------------------------------------------- the town
local lampLights = {}
do
	local rng = Random.new(7)
	part(V(400, 1, 500), "#2B4A3A", C(0, -0.6, -120))
	part(V(16, 1, 460), "#343848", C(0, -0.5, -120))
	for _, s in { -1, 1 } do
		part(V(6, 1.3, 460), "#747A8C", C(s * 11, -0.5, -120))
		local walls = { "#B5654A", "#4F7C8C", "#C99A4B", "#7A5C8E", "#5E8F6A", "#B8586B" }
		for i = 0, 11 do
			local w, h, d = 13, rng:NextInteger(11, 19), rng:NextInteger(12, 14)
			local x, z = s * (14.5 + w / 2), 12 - i * 16
			part(V(w, h, d), walls[(i * 2 + (s > 0 and 3 or 0)) % 6 + 1], C(x, h / 2, z))
			part(V(w + 1.6, 1, d + 1.6), "#2A2438", C(x, h + 0.5, z))
			part(V(w - 3, 2.2, d - 3), "#3A3150", C(x, h + 2, z))
			local face = x - s * (w / 2 + 0.05)
			part(V(0.3, 5, 2.8), "#3B2418", C(face, 2.5, z))
			for wy = 4, h - 3, 4.5 do
				for _, wz in { -4, 4 } do
					local lit = rng:NextNumber() < 0.6
					part(V(0.3, 2.6, 2.2), lit and "#FFC766" or "#26304A", C(face, wy + 1, z + wz), { neon = lit })
				end
			end
		end
		for i = 0, 7 do
			local x, z = s * 9, 4 - i * 22
			part(V(0.4, 9, 0.4), "#1D2130", C(x, 4.5, z))
			part(V(1.6, 0.4, 0.4), "#1D2130", C(x - s * 0.7, 9, z))
			local bulb = part(V(1, 0.6, 1), "#FFE2A0", C(x - s * 1.3, 8.6, z), { neon = true })
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromHex("#FFD08A"), 26, 1.6, false
			l.Parent = bulb
			table.insert(lampLights, l)
			part(V(0.7, 4, 0.7), "#4A3324", C(s * 12.5, 2, z - 11))
			part(V(4.4, 4.4, 4.4), "#3F7A52", C(s * 12.5, 5.6, z - 11), { shape = "Egg" })
		end
	end
	for i = 1, 46 do -- the stars they painted on the road
		local at, r = V(rng:NextNumber(-7, 7), 0.03, rng:NextNumber(-70, 14)), rng:NextNumber(0.35, 0.9)
		for k = 0, 1 do
			part(V(r, 0.06, r), "#FFE680", C(at) * A(0, rad(45 * k + i * 17), 0), { neon = true })
		end
	end
end

---------------------------------------------------------------- the moon
local moon = {}
do
	moon.ball = part(V(1, 1, 1), "#EFE6C8", nil, { neon = true, shape = "Egg" })
	moon.craters = {}
	for i, c in { { -.55, .5, .2 }, { .6, .42, .16 }, { -.62, -.42, .14 }, { .5, -.55, .2 }, { .1, .78, .12 }, { -.2, -.8, .1 } } do
		moon.craters[i] = { part(V(1, 1, 1), "#D3C79F", nil, { neon = true, shape = "Egg" }), c }
	end
	moon.white = part(V(1, 1, 1), "#FFFFFF", nil, { neon = true, shape = "Egg" })
	moon.iris = part(V(1, 1, 1), "#2E6FD8", nil, { neon = true, shape = "Egg" })
	moon.pupil = part(V(1, 1, 1), "#0A0A18", nil, { shape = "Egg" })
	moon.lid = part(V(1, 1, 1), "#6B6146", nil, { shape = "Egg" })
	moon.smile = {}
	for i = 1, 15 do moon.smile[i] = part(V(1, 1, 1), "#6B6146", nil, { shape = "Egg" }) end
end

local function poseMoon(m, t, dur, look)
	if not m then
		moon.ball.CFrame = AWAY
		for _, c in moon.craters do c[1].CFrame = AWAY end
		for _, p in { moon.white, moon.iris, moon.pupil, moon.lid } do p.CFrame = AWAY end
		for _, p in moon.smile do p.CFrame = AWAY end
		return
	end
	local R = 34 * m.scale
	local open = m.id == "moon" and 0 or m.id == "moon_opens" and smooth((t / dur - 0.3) / 0.5) or 1
	local blink = open == 1 and (t % 2.7) > 2.55 and 0.1 or 1
	open *= blink
	local base = CFrame.lookAt(MOON, look) -- its front (-Z) faces the camera
	local function on(p, x, y, size, out) -- x, y on the front of the ball, in radii
		local z = math.sqrt(math.max(0, 1 - x * x - y * y))
		p.Size = size * R
		p.CFrame = base * C(-x * R, y * R, -(z + out) * R)
	end
	moon.ball.Size, moon.ball.CFrame = V(2, 2, 2) * R, base
	for _, c in moon.craters do
		on(c[1], c[2][1], c[2][2], V(c[2][3] * 2, c[2][3] * 2, 0.05), 0)
		c[1].CFrame = CFrame.lookAt(c[1].CFrame.Position, base.Position) -- lies flat on the ball
	end
	local gx = 0.05 * sin(t * 1.3) * open
	on(moon.white, 0, 0.12, V(1.15, 0.72 * open + 0.001, 0.12), 0)
	on(moon.iris, gx, 0.12, V(0.52, math.min(0.52, 0.72 * open) + 0.001, 0.12), 0.04)
	on(moon.pupil, gx, 0.12, V(0.24, math.min(0.24, 0.6 * open) + 0.001, 0.12), 0.07)
	on(moon.lid, 0, 0.12, V(1.2, open < 0.12 and 0.05 or 0.001, 0.1), 0.02)
	for i, p in moon.smile do
		if m.id == "moon_happy" then
			local k = (i - 8) / 7 * smooth(t / 0.8)
			on(p, k * 0.42, -0.52 + 0.17 * k * k, V(0.085, 0.085, 0.08), 0.01)
		else
			p.CFrame = AWAY
		end
	end
end

---------------------------------------------------------------- the people
local people = {}

local function build(c) -- every piece hangs on one joint: root, head, armL, armR, legL, legR
	local P = { pieces = {}, spec = c }
	local function add(joint, size, color, cf, opts)
		local p = part(size, color, nil, opts)
		table.insert(P.pieces, { p = p, joint = joint, cf = cf, size = size })
		return P.pieces[#P.pieces]
	end
	local function wears(w) return table.find(c.wear, w) ~= nil end
	local shirt, pants = c.shirt ~= "" and c.shirt or c.outfit, c.pants ~= "" and c.pants or "#2B3A55"
	local shoes = c.shoes ~= "" and c.shoes or "#222222"
	add("root", V(1.7, 1.75, 1), shirt, C(0, 2.35, 0))
	add("root", V(1.72, 0.3, 1.02), pants, C(0, 1.5, 0))
	for _, s in { -1, 1 } do
		local arm, leg = s < 0 and "armL" or "armR", s < 0 and "legL" or "legR"
		add(arm, V(0.55, 0.8, 0.6), shirt, C(0, -0.3, 0))
		add(arm, V(0.5, 0.75, 0.55), c.long_sleeves and shirt or c.skin, C(0, -1.05, 0))
		add(arm, V(0.55, 0.35, 0.6), c.skin, C(0, -1.55, 0))
		add(leg, V(0.72, 1.2, 0.8), pants, C(0, -0.6, 0))
		add(leg, V(0.78, 0.35, 1.05), shoes, C(0, -1.3, -0.12))
	end
	local H = { P = P }
	add("head", V(1.9, 1.75, 1.7), c.skin, C(0, 0.85, 0))
	P.eyes, P.whites = {}, {}
	for _, s in { -1, 1 } do
		table.insert(P.whites, add("head", V(0.56, 0.62, 0.1), "#FFFFFF", C(s * 0.42, 0.9, -0.85), { shape = "Egg" }))
		table.insert(P.eyes, add("head", V(0.3, 0.42, 0.1), c.eye, C(s * 0.42, 0.9, -0.9), { shape = "Egg" }))
		table.insert(P.eyes, add("head", V(0.09, 0.1, 0.04), "#FFFFFF", C(s * 0.42 - 0.06, 1, -0.95), { neon = true }))
	end
	P.brows = { add("head", V(0.5, 0.1, 0.08), c.hair, C(-0.42, 1.34, -0.88)), add("head", V(0.5, 0.1, 0.08), c.hair, C(0.42, 1.34, -0.88)) }
	P.mouth = add("head", V(0.5, 0.1, 0.08), "#5A1F24", C(0, 0.35, -0.85))
	P.grin = { add("head", V(0.12, 0.22, 0.08), "#5A1F24", C(-0.4, 0.45, -0.85)), add("head", V(0.12, 0.22, 0.08), "#5A1F24", C(0.4, 0.45, -0.85)) }
	-- hair
	local hat = c.accessory == "hard_hat"
	if not hat then add("head", V(2, 0.45, 1.8), c.hair, C(0, 1.75, 0.02)) end
	add("head", V(2, 1.2, 0.35), c.hair, C(0, 1.25, 0.8))
	if c.hair_style == "long" then
		add("head", V(2.05, 2.1, 0.4), c.hair, C(0, 0.55, 0.85))
		for _, s in { -1, 1 } do add("head", V(0.25, 1.9, 0.9), c.hair, C(s * 0.98, 0.7, 0.35)) end
	elseif c.hair_style == "bun" and not hat then
		add("head", V(0.95, 0.9, 0.95), c.hair, C(0, 2.2, 0.45), { shape = "Egg" })
	elseif c.hair_style == "curly" and not hat then
		for i = 0, 7 do
			local a = i / 8 * math.pi * 2
			add("head", V(0.85, 0.75, 0.85), c.hair, C(math.cos(a) * 0.65, 1.95, math.sin(a) * 0.55 + 0.05), { shape = "Egg" })
		end
	end
	if hat then -- the town's wide hat
		add("head", V(0.2, 4.1, 4.1), "#C9A25E", C(0, 1.72, 0) * A(0, 0, rad(90)), { shape = "Cylinder" })
		add("head", V(0.95, 2.1, 2.1), "#C9A25E", C(0, 2.25, 0) * A(0, 0, rad(90)), { shape = "Cylinder" })
		add("head", V(0.25, 2.2, 2.2), c.accent, C(0, 1.95, 0) * A(0, 0, rad(90)), { shape = "Cylinder" })
	elseif c.accessory == "cap" then
		add("head", V(2.05, 0.6, 1.85), c.accent, C(0, 1.85, 0))
		add("head", V(1.6, 0.14, 0.9), c.accent, C(0, 1.6, -1.2))
	end
	if wears("scarf") then
		add("root", V(1.95, 0.45, 1.3), c.accent, C(0, 3.12, 0))
		add("root", V(0.5, 1.2, 0.16), c.accent, C(0.45, 2.55, -0.58))
	end
	if wears("backpack") then add("root", V(1.4, 1.5, 0.6), c.accent, C(0, 2.4, 0.8)) end
	return P
end

local function key(c) return c.name .. "|" .. c.accessory .. "|" .. c.shirt end
for _, s in FILM.shots do
	for _, c in s.cast do
		people[key(c)] = people[key(c)] or build(c)
	end
end

local function pose(P, root, info, t, dur, seed, headPitch, headYaw)
	local a, e = info.action, info.expression
	local phase = t * (a == "run" and 15 or 7.5) + seed
	local swing = (a == "walk" and 0.55 or a == "run" and 1.05 or 0) * sin(phase)
	local breathe = 0.03 * sin(t * 2.2 + seed)
	local bob = (a == "walk" and 0.08 or a == "run" and 0.2 or 0) * math.abs(sin(phase))
	local lean = a == "run" and rad(-12) or a == "recoil" and rad(14) * smooth(t / 0.25) or 0
	local armL, armR, zL, zR = -swing + breathe, swing - breathe, 0.06, 0.06
	if a == "talk" then
		armR = 0.7 + 0.35 * sin(t * 5 + seed)
		armL = 0.25 + 0.25 * sin(t * 4.1 + seed)
		headPitch += 0.05 * sin(t * 9)
	elseif a == "point" then
		armR = 1.45 * smooth(t / 0.3)
	elseif a == "recoil" then
		armL, armR = 1.3 * smooth(t / 0.25), 1.3 * smooth(t / 0.25)
	elseif a == "power" then -- wave
		zR, armR = 2.75 * smooth(t / 0.35) + 0.32 * sin(t * 9 + seed), 0
	elseif a == "look_around" then
		headYaw += 0.75 * sin(t * 2.6)
	end
	root = root * C(0, bob, 0) * A(lean, 0, 0)
	local J = {
		root = root * C(0, breathe, 0),
		head = root * C(0, 3.3 + breathe, 0) * A(headPitch, headYaw, 0),
		armL = root * C(-1.13, 3.05, 0) * A(armL, 0, -zL),
		armR = root * C(1.13, 3.05, 0) * A(armR, 0, zR),
		legL = root * C(-0.44, 1.5, 0) * A(swing, 0, 0),
		legR = root * C(0.44, 1.5, 0) * A(-swing, 0, 0),
	}
	local wide = (e == "scared" or e == "shocked") and 1.25 or 1
	local blink = ((t + seed + 0.7) % 2.9) > 2.78 and 0.12 or 1
	local gaze = math.clamp(headPitch * 0.3, -0.13, 0.13)
	for _, w in P.whites do w.p.Size = V(w.size.X * wide, w.size.Y * wide * blink, w.size.Z) end
	for _, w in P.eyes do w.p.Size = V(w.size.X, w.size.Y * blink, w.size.Z) w.home = w.home or w.cf w.cf = C(0, gaze, 0) * w.home end
	local tilt = e == "angry" and -0.35 or (e == "sad" or e == "scared") and 0.3 or 0
	local up = (e == "shocked" or e == "scared") and 0.16 or 0
	for i, b in P.brows do
		local s = i == 1 and -1 or 1
		b.cf = C(s * 0.42, 1.34 + up, -0.88) * A(0, 0, -s * tilt)
	end
	local mw, mh = 0.5, 0.1
	if e == "happy" then mw, mh = 0.75, 0.24 elseif e == "shocked" then mw, mh = 0.42, 0.5 elseif e == "scared" then mw, mh = 0.6, 0.2 end
	if a == "talk" then mh += 0.22 * math.abs(sin(t * 11)) end
	P.mouth.p.Size = V(mw, mh, 0.08)
	for _, g in P.grin do g.p.Size = e == "happy" and g.size or V(0.05, 0.05, 0.05) g.cf = C(g.cf.Position.X, e == "happy" and 0.47 or 0.35, e == "happy" and -0.85 or 0) end
	for _, q in P.pieces do q.p.CFrame = J[q.joint] * q.cf end
end

---------------------------------------------------------------- light
local cc, bloom, sky = Instance.new("ColorCorrectionEffect"), Instance.new("BloomEffect"), Instance.new("Sky")
sky.CelestialBodiesShown, sky.StarCount = false, 3000
bloom.Intensity, bloom.Size, bloom.Threshold = 0.35, 20, 1.6
for _, x in { cc, bloom, sky } do x.Parent = Lighting end
Lighting.ClockTime, Lighting.ExposureCompensation = 0, 0.35
local fillPart = part(V(0.2, 0.2, 0.2), "#FFFFFF")
fillPart.Transparency = 1
local fill = Instance.new("PointLight")
fill.Range, fill.Shadows, fill.Parent = 34, false, fillPart
local LIGHTS = { -- ambient, fill colour, fill strength, picture tint
	night_blue = { "#6C78B0", "#E6EAFF", 1.1, "#EEF1FF" },
	horror_dark = { "#6A4A78", "#FFB0A8", 1.0, "#FFDCE0" },
	portal_glow = { "#8A90C8", "#FFF2CC", 1.4, "#FFF8E8" },
	golden_hour = { "#A08A80", "#FFE0B0", 1.4, "#FFF0DC" },
}

---------------------------------------------------------------- the screen: only the 9:16 middle is the film
local gui = Instance.new("ScreenGui")
gui.IgnoreGuiInset, gui.ResetOnSpawn, gui.DisplayOrder = true, false, 1000
local MAGENTA = Color3.fromRGB(255, 0, 255) -- the finishing step finds the picture by this colour
local function box()
	local f = Instance.new("Frame")
	f.BorderSizePixel, f.BackgroundColor3, f.Parent = 0, MAGENTA, gui
	return f
end
local left, right, flash = box(), box(), box()
flash.Size, flash.ZIndex = UDim2.fromScale(1, 1), 5
local label = Instance.new("TextLabel")
label.Size, label.BackgroundTransparency, label.ZIndex = UDim2.fromScale(1, 1), 1, 6
label.TextScaled, label.TextColor3, label.Font = false, Color3.new(1, 1, 1), Enum.Font.GothamBold
label.TextSize, label.Parent = 40, gui
gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)

---------------------------------------------------------------- one frame
local FOV = 46
local DIST = { wide = 20, medium = 10, close = 6.6, extreme_close = 4.8, low_angle = 11, over_shoulder = 10, insert = 6, pov = 8, aerial = 30 }

local function drawFrame(t)
	local s = FILM.shots[#FILM.shots]
	for _, x in FILM.shots do
		if t < x.e then s = x break end
	end
	local shot, lt, dur = s.shot, math.max(0, t - s.s), s.e - s.s
	local k, c = clamp(lt / dur), shot.camera
	local atMoon = string.sub(c.subject, 1, 4) == "moon"
	-- places
	local front, back, where = {}, {}, {}
	for i, ch in shot.characters do table.insert(ch.behind and back or front, i) end
	for row, list in { front, back } do
		for n, i in list do
			local gap = row == 1 and 3.1 or 5.4
			where[i] = V((n - (#list + 1) / 2) * gap + (row == 2 and #list == 1 and #front % 2 == 1 and 2 or 0), 0, row == 1 and 0 or -7)
		end
	end
	-- camera
	local d = DIST[c.type]
	if c.type == "medium" and #front > 1 then d = 9 + 2.6 * #front end
	local z = ({ push_in = 1.08 - 0.16 * smooth(k), pull_out = 0.92 + 0.2 * smooth(k), crash_zoom = 1.45 - 0.45 * smooth(lt / 0.35) - 0.05 * k })[c.move] or (1.03 - 0.05 * k)
	local eye, aim
	local moving = 0
	for _, ch in shot.characters do
		if ch.action == "run" then moving = 11 elseif ch.action == "walk" and moving == 0 then moving = 3.2 end
	end
	if atMoon then
		if #shot.characters > 0 then
			eye = V(0, 2.2, (#front > 1 and 27 or 13) * z)
			aim = eye + V(0, 0.27, -1) * 50 -- the people stay in the lower half, the moon fills the top
		else
			local far = ({ wide = 1, medium = 0.78, close = 0.62, extreme_close = 0.5 })[c.type] or 1
			eye = MOON:Lerp(V(0, 6, 10), 1) + (MOON - V(0, 6, 10)) * (1 - far * z) * 0.75
			aim = MOON - V(0, 3, 0)
			if c.type == "wide" then aim = MOON - V(0, 24, 0) end
		end
	elseif c.type == "aerial" then
		eye, aim = V(3 * k, 30 * z, 6), V(0, 0, -7)
	else
		local at = 1
		for i, ch in shot.characters do if ch.name == c.subject then at = i end end
		local p = where[at] or V(0, 0, 0)
		local solo = #front == 1 or c.type == "close" or c.type == "extreme_close"
		local x = solo and p.X or 0
		local y = c.type == "wide" and 3 or c.type == "medium" and 3.1 or HEAD_Y - 0.45
		d *= z
		eye, aim = V(x + 0.8 * sin(k * 1.2 - 0.6), y + (c.type == "low_angle" and -2 or 0.5), d), V(x, y, 0)
	end
	if table.find(shot.effects, "shake") or c.move == "shake" then
		eye += V(sin(lt * 47), sin(lt * 39 + 1), 0) * 0.09
	end
	-- people: walking carries them and the camera down the road together
	local travel = V(0, 0, 0)
	if moving > 0 then travel = V(0, 0, atMoon and -moving * lt * 0.35 or moving * (lt - dur)) end
	if not (atMoon) then eye += travel aim += travel end
	local used = {}
	for i, ch in shot.characters do
		local P = people[key(s.cast[i])]
		used[P] = true
		local pos = where[i] + ((ch.action == "walk" or ch.action == "run" or not atMoon) and travel or V(0, 0, 0))
		local yaw, pitch, hy = math.pi, ch.expression == "sad" and -0.5 or 0, 0
		if atMoon then
			yaw = 0
			pitch = 0.3
		elseif string.sub(ch.look_at, 1, 4) == "moon" then
			pitch = 0.5
		elseif ch.look_at ~= "" then
			for j, o in shot.characters do
				if o.name == ch.look_at then
					local side = where[j].X > where[i].X and 1 or -1
					yaw += side * rad(42)
					hy = side * 0.25
				end
			end
		end
		pose(P, C(pos) * A(0, yaw, 0), ch, lt, dur, i * 1.7, pitch, hy)
	end
	for _, P in people do
		if not used[P] then
			for _, q in P.pieces do q.p.CFrame = AWAY end
		end
	end
	poseMoon(s.monsters[1], lt, dur, eye)
	-- light and lens
	local L = LIGHTS[shot.lighting] or LIGHTS.night_blue
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromHex(L[1]), Color3.fromHex(L[1])
	fill.Color, fill.Brightness, cc.TintColor = Color3.fromHex(L[2]), L[3], Color3.fromHex(L[4])
	fillPart.CFrame = C(eye + V(2, 2.5, -1))
	local flicker = shot.lighting == "horror_dark" and (sin(t * 31) > 0.6 and 0.4 or 1) or 1
	for _, l in lampLights do l.Brightness = 1.6 * flicker end
	local vp = cam.ViewportSize
	local h = math.min(vp.Y, vp.X * 16 / 9)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = math.deg(2 * math.atan(math.tan(rad(FOV / 2)) * vp.Y / h))
	cam.CFrame = CFrame.lookAt(eye, aim)
	local bar = math.max(0, math.floor((vp.X - h * 9 / 16) / 2))
	left.Size, right.Size = UDim2.new(0, bar, 1, 0), UDim2.new(0, bar, 1, 0)
	right.Position = UDim2.new(1, -bar, 0, 0)
end

if FILM_TEST then FILM_TEST(drawFrame, FILM) return end

local WAIT = 8
for _, s in FILM.shots do drawFrame(s.s) end -- touch every shot once so nothing pops in later
local t0 = os.clock() + WAIT
game:GetService("RunService"):BindToRenderStep("Film", Enum.RenderPriority.Last.Value, function()
	local t = os.clock() - t0
	drawFrame(math.clamp(t, 0, FILM.seconds - 0.001))
	flash.Visible = t < 0 or t > FILM.seconds
	label.Visible = flash.Visible
	label.Text = t < -1 and "Start your screen recording now\n" .. math.ceil(-t - 1) or t > FILM.seconds and "Done. Stop the recording and send it to Claude." or ""
end)
