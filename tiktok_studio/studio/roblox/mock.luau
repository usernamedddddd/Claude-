-- The small part of Roblox that player.luau uses, so its frames can be checked without Studio (see preview.py).
local function vec(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, VM) end
VM = {
	__add = function(a, b) return vec(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end,
	__sub = function(a, b) return vec(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end,
	__mul = function(a, b)
		if type(a) == "number" then a, b = b, a end
		if type(b) == "number" then return vec(a.X * b, a.Y * b, a.Z * b) end
		return vec(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
	end,
	__index = { Lerp = function(a, b, t) return a + (b - a) * t end },
}
Vector3 = { new = vec }
local function unit(v) local m = math.sqrt(v.X ^ 2 + v.Y ^ 2 + v.Z ^ 2) return vec(v.X / m, v.Y / m, v.Z / m) end
local function cross(a, b) return vec(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end
local CM = {}
local function cf(p, r) return setmetatable({ p = p, Position = p, r = r }, CM) end
local function rot(r, v)
	return vec(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z)
end
local function mm(a, b)
	local o = {}
	for i = 0, 2 do for j = 1, 3 do o[i * 3 + j] = a[i * 3 + 1] * b[j] + a[i * 3 + 2] * b[3 + j] + a[i * 3 + 3] * b[6 + j] end end
	return o
end
CM.__mul = function(a, b) return cf(a.p + rot(a.r, b.p), mm(a.r, b.r)) end
CM.__add = function(a, v) return cf(a.p + v, a.r) end
local I = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }
CFrame = {
	new = function(x, y, z) return cf(type(x) == "table" and x or vec(x, y, z), I) end,
	Angles = function(x, y, z)
		local s, c = math.sin, math.cos
		return cf(vec(), mm(mm({ 1, 0, 0, 0, c(x), -s(x), 0, s(x), c(x) }, { c(y), 0, s(y), 0, 1, 0, -s(y), 0, c(y) }), { c(z), -s(z), 0, s(z), c(z), 0, 0, 0, 1 }))
	end,
	lookAt = function(a, b)
		local z = unit(a - b)
		local x = unit(cross(vec(0, 1, 0), z))
		local y = cross(z, x)
		return cf(a, { x.X, y.X, z.X, x.Y, y.Y, z.Y, x.Z, y.Z, z.Z })
	end,
}
Color3 = {
	new = function(r, g, b) return { r, g, b } end,
	fromRGB = function(r, g, b) return { r / 255, g / 255, b / 255 } end,
	fromHex = function(h)
		h = string.gsub(h, "#", "")
		return { tonumber(string.sub(h, 1, 2), 16) / 255, tonumber(string.sub(h, 3, 4), 16) / 255, tonumber(string.sub(h, 5, 6), 16) / 255 }
	end,
}
UDim2 = { new = function() return {} end, fromScale = function() return {} end }
Enum = setmetatable({}, { __index = function() return setmetatable({}, { __index = function(_, k) return setmetatable({ Name = k }, { __index = function() return 0 end }) end }) end })
local seed = 1
Random = { new = function()
	local o = {}
	function o:NextNumber(a, b) seed = (seed * 16807) % 2147483647 local u = seed / 2147483647 return a and a + (b - a) * u or u end
	function o:NextInteger(a, b) return math.floor(o:NextNumber(a, b + 1)) end
	return o
end }
PARTS = {}
Instance = { new = function(kind)
	local o = { kind = kind, WaitForChild = function(s) return s end }
	if kind == "Part" then table.insert(PARTS, o) end
	if kind == "SpecialMesh" then return setmetatable({}, { __newindex = function(s, k, v) if k == "Parent" then v.egg = true else rawset(s, k, v) end end }) end
	return o
end }
CAMERA = { ViewportSize = { X = 1920, Y = 1080 } }
workspace = { CurrentCamera = CAMERA }
local services = { Lighting = {}, HttpService = { JSONDecode = function() return FILM_DATA end } }
game = { GetService = function(_, n) services[n] = services[n] or setmetatable({}, { __index = function(_, k) return services.any end }) return services[n] end }
services.any = { WaitForChild = function(s) return s end }
FILM_TEST = function(draw)
	local function n(...) local o = {} for i, x in { ... } do o[i] = string.format("%.4f", x) end return table.concat(o, ",") end
	for _, t in TIMES do
		draw(t)
		local out = {}
		local function m(c) return n(c.p.X, c.p.Y, c.p.Z, unpack(c.r)) end
		for _, p in PARTS do
			if p.CFrame.p.Y < 3000 and p.Transparency ~= 1 then
				local shape = p.egg and 1 or p.Shape and 2 or 0
				table.insert(out, `[{m(p.CFrame)},{n(p.Size.X, p.Size.Y, p.Size.Z)},{n(unpack(p.Color))},{shape},{p.Material.Name == "Neon" and 1 or 0}]`)
			end
		end
		print(`\{"t":{t},"fov":{CAMERA.FieldOfView},"cam":[{m(CAMERA.CFrame)}],"parts":[{table.concat(out, ",")}]\}`)
	end
end
