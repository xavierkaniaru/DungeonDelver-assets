---------------------------------------------------------------- inventory (gear bag)
-- Every dropped weapon/armor is its own item with rolled stats and an upgrade level
-- (LootData). Left: what your class has equipped. Middle: the bag, filterable. Right: the
-- selected item, compared with what you have on, with Equip / Upgrade / Lock / Sell / Salvage.
-- Select mode picks many items at once for bulk Sell / Salvage. Server: ClassRequest.
local ClassData = require(ReplicatedStorage:WaitForChild("ClassData"))
local LootData = require(ReplicatedStorage:WaitForChild("LootData"))
local HttpService = game:GetService("HttpService")
local ClassRequest = Remotes:WaitForChild("ClassRequest")
local gearButton = hud.MenuBar.GearButton

local TITLE_FONT = gearPanel.RowTemplate.WName.FontFace
local BODY_FONT = gearPanel.RowTemplate.Rarity.FontFace
local PANEL_BG = Color3.fromRGB(26, 22, 32)
local TILE_BG = Color3.fromRGB(44, 38, 54)
local MUTED = Color3.fromRGB(165, 155, 170)
local GOOD = Color3.fromRGB(127, 212, 127)
local BAD = Color3.fromRGB(224, 122, 106)
local DUST_COLOR = Color3.fromRGB(170, 200, 230)
local SELL_COLOR = Color3.fromRGB(170, 130, 50)
local SALVAGE_COLOR = Color3.fromRGB(70, 110, 150)
local NONE_COLOR = Color3.fromRGB(110, 100, 115)

local function make(className, props, parent)
	local i = Instance.new(className)
	for k, v in props do
		i[k] = v
	end
	i.Parent = parent
	return i
end

local function corner(p, r)
	make("UICorner", { CornerRadius = UDim.new(0, r or 8) }, p)
end

local function stroke(p, color, thick)
	return make("UIStroke", { Color = color or IDLE_STROKE, Thickness = thick or 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, p)
end

local function label(props, parent)
	local l = make("TextLabel", {
		BackgroundTransparency = 1,
		FontFace = BODY_FONT,
		TextColor3 = Color3.new(1, 1, 1),
		TextSize = 15,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextWrapped = true,
	}, parent)
	for k, v in props do
		l[k] = v
	end
	return l
end

local function button(text, color, parent, props)
	local b = make("TextButton", {
		BackgroundColor3 = color,
		AutoButtonColor = true,
		FontFace = TITLE_FONT,
		TextColor3 = Color3.new(1, 1, 1),
		TextSize = 16,
		Text = text,
	}, parent)
	corner(b, 8)
	stroke(b, Color3.fromRGB(0, 0, 0), 1).Transparency = 0.6
	for k, v in props or {} do
		b[k] = v
	end
	addHover(b)
	return b
end

---------------------------------------------------------------- layout
gearPanel.Size = UDim2.fromOffset(880, 560)
gearPanel.Header.Title.Text = "Inventory"
gearPanel.List.Visible = false
gearPanel.RowTemplate.Visible = false

local body = make("Frame", { Name = "Inv", BackgroundTransparency = 1, Position = UDim2.fromOffset(16, 76), Size = UDim2.new(1, -32, 1, -92) }, gearPanel)

-- left: equipped
local left = make("Frame", { Name = "Equipped", BackgroundColor3 = PANEL_BG, Size = UDim2.new(0, 180, 1, 0) }, body)
corner(left, 10)
label({ Text = "EQUIPPED", FontFace = TITLE_FONT, TextColor3 = GOLD, TextSize = 18, Position = UDim2.fromOffset(12, 8), Size = UDim2.new(1, -24, 0, 22) }, left)
local classLine = label({ Text = "", TextColor3 = MUTED, TextSize = 13, Position = UDim2.fromOffset(12, 30), Size = UDim2.new(1, -24, 0, 18) }, left)
local slotTiles = {}
for i, slot in LootData.Slots do
	local t = make("TextButton", { Name = slot, Text = "", AutoButtonColor = false, BackgroundColor3 = TILE_BG, Position = UDim2.fromOffset(12, 56 + (i - 1) * 96), Size = UDim2.new(1, -24, 0, 86) }, left)
	corner(t, 8)
	local st = stroke(t, IDLE_STROKE, 2)
	label({ Name = "Slot", Text = string.upper(slot), TextColor3 = MUTED, TextSize = 12, Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 0, 14) }, t)
	local n = label({ Name = "IName", Text = "", FontFace = TITLE_FONT, TextSize = 16, Position = UDim2.fromOffset(10, 22), Size = UDim2.new(1, -20, 0, 38), TextYAlignment = Enum.TextYAlignment.Top }, t)
	local sub = label({ Name = "Sub", Text = "", TextSize = 12, Position = UDim2.fromOffset(10, 62), Size = UDim2.new(1, -20, 0, 16), RichText = true }, t)
	slotTiles[slot] = { Button = t, Stroke = st, Name = n, Sub = sub }
end
local dustLine = label({ Text = "", RichText = true, TextSize = 14, Position = UDim2.new(0, 12, 1, -84), Size = UDim2.new(1, -24, 0, 18) }, left)
local bagLine = label({ Text = "", RichText = true, TextSize = 14, Position = UDim2.new(0, 12, 1, -62), Size = UDim2.new(1, -24, 0, 18) }, left)
label({ Text = "Salvage gear for Ash Dust. Upgrades cost Gold + Dust.", TextColor3 = MUTED, TextSize = 12, Position = UDim2.new(0, 12, 1, -40), Size = UDim2.new(1, -24, 0, 32), TextYAlignment = Enum.TextYAlignment.Top }, left)

-- middle: filters + grid + bulk bar
local mid = make("Frame", { Name = "Bag", BackgroundColor3 = PANEL_BG, Position = UDim2.fromOffset(192, 0), Size = UDim2.new(1, -192 - 272, 1, 0) }, body)
corner(mid, 10)
local filterBar = make("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(10, 8), Size = UDim2.new(1, -20, 0, 30) }, mid)
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, filterBar)
local grid = make("ScrollingFrame", {
	Name = "Grid", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(10, 46), Size = UDim2.new(1, -20, 1, -100),
	ScrollBarThickness = 6, ScrollBarImageColor3 = IDLE_STROKE, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
}, mid)
make("UIGridLayout", { CellSize = UDim2.fromOffset(74, 74), CellPadding = UDim2.fromOffset(7, 7), SortOrder = Enum.SortOrder.LayoutOrder }, grid)
make("UIPadding", { PaddingTop = UDim.new(0, 3), PaddingLeft = UDim.new(0, 3) }, grid)
local emptyText = label({ Text = "No gear here yet. Win dungeon runs to find weapons and armor.", TextColor3 = MUTED, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(20, 120), Size = UDim2.new(1, -40, 0, 50), Visible = false }, mid)
local bulkBar = make("Frame", { BackgroundTransparency = 1, Position = UDim2.new(0, 10, 1, -46), Size = UDim2.new(1, -20, 0, 36) }, mid)
local selectBtn = button("Select", BG2, bulkBar, { Size = UDim2.fromOffset(90, 36) })
local bulkSell = button("Sell", SELL_COLOR, bulkBar, { Position = UDim2.fromOffset(98, 0), Size = UDim2.new(0.5, -53, 1, 0), Visible = false })
local bulkSalvage = button("Salvage", SALVAGE_COLOR, bulkBar, { Position = UDim2.new(0.5, 49, 0, 0), Size = UDim2.new(0.5, -53, 1, 0), Visible = false })
local bulkHint = label({ Text = "Pick items to sell or salvage several at once.", TextColor3 = MUTED, TextSize = 13, Position = UDim2.fromOffset(100, 0), Size = UDim2.new(1, -100, 1, 0) }, bulkBar)

-- right: details
local right = make("Frame", { Name = "Detail", BackgroundColor3 = PANEL_BG, Position = UDim2.new(1, -260, 0, 0), Size = UDim2.new(0, 260, 1, 0) }, body)
corner(right, 10)
local dStroke = stroke(right, IDLE_STROKE, 2)
local dName = label({ Text = "", FontFace = TITLE_FONT, TextSize = 21, Position = UDim2.fromOffset(14, 10), Size = UDim2.new(1, -28, 0, 50), TextYAlignment = Enum.TextYAlignment.Top }, right)
local dKind = label({ Text = "", RichText = true, TextSize = 13, Position = UDim2.fromOffset(14, 60), Size = UDim2.new(1, -28, 0, 16) }, right)
local dQuality = label({ Text = "", RichText = true, TextSize = 13, Position = UDim2.fromOffset(14, 78), Size = UDim2.new(1, -28, 0, 16) }, right)
local dStats = label({ Text = "", RichText = true, TextSize = 15, LineHeight = 1.15, Position = UDim2.fromOffset(14, 104), Size = UDim2.new(1, -28, 0, 120), TextYAlignment = Enum.TextYAlignment.Top }, right)
local dBlurb = label({ Text = "", TextColor3 = MUTED, TextSize = 13, Font = Enum.Font.SourceSansItalic, Position = UDim2.fromOffset(14, 228), Size = UDim2.new(1, -28, 0, 40), TextYAlignment = Enum.TextYAlignment.Top }, right)
local dEquip = button("Equip", SELECTED, right, { Position = UDim2.new(0, 14, 1, -176), Size = UDim2.new(1, -28, 0, 38) })
local dUpgrade = button("Upgrade", BUY_COLOR, right, { Position = UDim2.new(0, 14, 1, -132), Size = UDim2.new(1, -28, 0, 38), RichText = true })
local dLock = button("Lock", BG2, right, { Position = UDim2.new(0, 14, 1, -88), Size = UDim2.new(0, 70, 0, 34), TextSize = 14 })
local dSell = button("Sell", SELL_COLOR, right, { Position = UDim2.new(0, 90, 1, -88), Size = UDim2.new(0.5, -66, 0, 34), TextSize = 14 })
local dSalvage = button("Salvage", SALVAGE_COLOR, right, { Position = UDim2.new(0.5, 30, 1, -88), Size = UDim2.new(0.5, -44, 0, 34), TextSize = 14 })
local dNote = label({ Text = "", TextColor3 = MUTED, TextSize = 12, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.new(0, 14, 1, -48), Size = UDim2.new(1, -28, 0, 36) }, right)

---------------------------------------------------------------- state
local bag = {} -- uid -> item
local filterSlot = "All" -- All / Weapon / Armor
local filterClass = "Mine" -- Mine / All
local sortBy = "Rarity" -- Rarity / Quality / Newest
local selectedUid = nil -- the item in the details pane (a uid, or "starter:Weapon"/"starter:Armor")
local selectMode = false
local picked = {} -- uid -> true (select mode)
local busy = false
local tiles = {}

local function decodeBag()
	local raw = player:GetAttribute("Gear")
	local ok, t = pcall(function()
		return HttpService:JSONDecode(raw or "{}")
	end)
	bag = {}
	if ok and typeof(t) == "table" then
		for uid, it in t do
			local clean = LootData.CleanItem(it)
			if clean then
				bag[uid] = clean
			end
		end
	end
end

local function currentClass()
	return ClassData.Resolve(player:GetAttribute("Class"))
end

local function equippedUid(slot, classId)
	return player:GetAttribute(slot .. "Uid_" .. (classId or currentClass()))
end

local function isEquippedAnywhere(uid)
	for _, c in ClassData.Classes do
		if equippedUid("Weapon", c.Id) == uid or equippedUid("Armor", c.Id) == uid then
			return true
		end
	end
	return false
end

local function rarityOf(it)
	return LootData.GetRarity(LootData.Get(it.B).Rarity)
end

local function displayName(it)
	local base = LootData.Get(it.B)
	return base.Name .. ((it.L or 0) > 0 and (" +" .. it.L) or "")
end

local function uidNumber(uid)
	return tonumber(uid:match("%d+")) or 0
end

-- stats of whatever is equipped in that slot for that class (starter weapon = all x1, no armor = 0)
local function equippedStats(slot, classId)
	local uid = equippedUid(slot, classId)
	local it = uid and bag[uid]
	return it and LootData.ItemStats(it) or nil
end

local function neutral(statKey)
	local s
	for _, x in LootData.StatNames do
		if x.Key == statKey then
			s = x
		end
	end
	return (s and (s.Flat or s.Percent)) and 0 or 1
end

local function fmt(s, v)
	if s.Flat then
		return "+" .. v
	elseif s.Percent then
		return math.floor(v * 100 + 0.5) .. "%"
	end
	local pct = math.floor((v - 1) * 100 + 0.5)
	return (pct > 0 and "+" or (pct == 0 and "±" or "")) .. pct .. "%"
end

local function statsText(stats, compare, base)
	local lines = {}
	for _, s in LootData.StatNames do
		local v = stats[s.Key]
		if v ~= nil then
			local line = ('<font color="#D8D0DC">%s</font>  <b>%s</b>'):format(s.Label, fmt(s, v))
			local c = compare and compare[s.Key]
			if c == nil and compare ~= false then
				c = neutral(s.Key)
			end
			if c and compare ~= false then
				local d = v - c
				local tol = s.Flat and 0.5 or 0.0005
				if math.abs(d) > tol then
					local txt = s.Flat and (math.floor(math.abs(d) + 0.5)) or (math.floor(math.abs(d) * 100 + 0.5) .. "%")
					line ..= ('  <font color="#%s">%s%s</font>'):format((d > 0 and GOOD or BAD):ToHex(), d > 0 and "▲" or "▼", txt)
				end
			end
			table.insert(lines, line)
		end
	end
	return table.concat(lines, "\n")
end

---------------------------------------------------------------- requests
local function request(action, arg, extra)
	if busy then
		return
	end
	busy = true
	local ok, msg = ClassRequest:InvokeServer(action, arg, extra)
	busy = false
	if msg then
		showToast(msg, ok)
	end
	return ok
end

---------------------------------------------------------------- render
local renderDetail
local renderAll

local function setFilterButtons()
	for _, b in filterBar:GetChildren() do
		if b:IsA("TextButton") then
			local on = b:GetAttribute("Group") == "Slot" and b:GetAttribute("Value") == filterSlot
				or b:GetAttribute("Group") == "Class" and b:GetAttribute("Value") == filterClass
			b.BackgroundColor3 = on and SELECTED or BG2
			if b:GetAttribute("Group") == "Sort" then
				b.Text = "Sort: " .. sortBy
			end
		end
	end
end

local function filterButton(text, group, value, width, order)
	local b = button(text, BG2, filterBar, { Size = UDim2.fromOffset(width, 30), TextSize = 14, LayoutOrder = order })
	b:SetAttribute("Group", group)
	b:SetAttribute("Value", value)
	b.MouseButton1Click:Connect(function()
		if group == "Slot" then
			filterSlot = value
		elseif group == "Class" then
			filterClass = filterClass == "Mine" and "All" or "Mine"
			b:SetAttribute("Value", "Mine")
			b.Text = filterClass == "Mine" and "My class" or "All classes"
		elseif group == "Sort" then
			sortBy = ({ Rarity = "Quality", Quality = "Newest", Newest = "Rarity" })[sortBy]
		end
		renderAll()
	end)
	return b
end
filterButton("All", "Slot", "All", 44, 1)
filterButton("Weapons", "Slot", "Weapon", 76, 2)
filterButton("Armor", "Slot", "Armor", 60, 3)
filterButton("My class", "Class", "Mine", 86, 4)
filterButton("Sort: Rarity", "Sort", "", 110, 5)

local function makeTile(uid, it, order)
	local base = LootData.Get(it.B)
	local r = rarityOf(it)
	local t = make("TextButton", { Name = uid, Text = "", AutoButtonColor = false, BackgroundColor3 = TILE_BG, LayoutOrder = order }, grid)
	corner(t, 8)
	local st = stroke(t, r.Color, 2)
	make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), r.Color:Lerp(Color3.new(0.3, 0.3, 0.3), 0.6)) }, t)
	-- slot glyph + short name
	label({ Text = base.Slot == "Armor" and "🛡" or "⚔", TextXAlignment = Enum.TextXAlignment.Center, TextSize = 22, Position = UDim2.fromOffset(0, 6), Size = UDim2.new(1, 0, 0, 26) }, t)
	label({ Text = base.Name, TextXAlignment = Enum.TextXAlignment.Center, TextSize = 11, TextScaled = false, Position = UDim2.fromOffset(3, 34), Size = UDim2.new(1, -6, 0, 30), TextYAlignment = Enum.TextYAlignment.Top, TextTruncate = Enum.TextTruncate.AtEnd }, t)
	if (it.L or 0) > 0 then
		label({ Text = "+" .. it.L, TextColor3 = GOLD, FontFace = TITLE_FONT, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right, Position = UDim2.new(1, -30, 0, 2), Size = UDim2.fromOffset(26, 16) }, t)
	end
	if it.K then
		label({ Text = "🔒", TextSize = 12, Position = UDim2.fromOffset(4, 2), Size = UDim2.fromOffset(16, 16) }, t)
	end
	if isEquippedAnywhere(uid) then
		local e = label({ Text = "E", TextColor3 = Color3.new(0.1, 0.08, 0.05), FontFace = TITLE_FONT, TextSize = 12, TextXAlignment = Enum.TextXAlignment.Center, BackgroundTransparency = 0, BackgroundColor3 = GOLD, Position = UDim2.new(0, 3, 1, -19), Size = UDim2.fromOffset(16, 16) }, t)
		corner(e, 8)
	end
	if base.Class ~= currentClass() then
		t.BackgroundTransparency = 0.45
	end
	local check = label({ Name = "Check", Text = "✓", TextColor3 = Color3.new(1, 1, 1), FontFace = TITLE_FONT, TextSize = 26, TextXAlignment = Enum.TextXAlignment.Center, BackgroundTransparency = 0.35, BackgroundColor3 = SELECTED, Size = UDim2.fromScale(1, 1), Visible = picked[uid] == true }, t)
	corner(check, 8)
	if uid == selectedUid and not selectMode then
		st.Color = Color3.new(1, 1, 1)
		st.Thickness = 3
	end
	t.MouseButton1Click:Connect(function()
		if selectMode then
			picked[uid] = not picked[uid] or nil
			check.Visible = picked[uid] == true
			renderDetail()
		else
			selectedUid = uid
			renderAll()
		end
	end)
	tiles[uid] = t
end

local function sortedBag()
	local list = {}
	local mine = currentClass()
	for uid, it in bag do
		local base = LootData.Get(it.B)
		if (filterSlot == "All" or base.Slot == filterSlot) and (filterClass == "All" or base.Class == mine) then
			table.insert(list, uid)
		end
	end
	table.sort(list, function(a, b)
		local A, B = bag[a], bag[b]
		if sortBy == "Newest" then
			return uidNumber(a) > uidNumber(b)
		end
		local ra, rb = rarityOf(A).Order, rarityOf(B).Order
		local qa, qb = LootData.Quality(A), LootData.Quality(B)
		if sortBy == "Quality" and qa ~= qb then
			return qa > qb
		end
		if ra ~= rb then
			return ra > rb
		end
		if (A.L or 0) ~= (B.L or 0) then
			return (A.L or 0) > (B.L or 0)
		end
		if qa ~= qb then
			return qa > qb
		end
		return uidNumber(a) > uidNumber(b)
	end)
	return list
end

local function renderSlots()
	local classId = currentClass()
	local class = ClassData.Get(classId)
	classLine.Text = class.Name
	for slot, s in slotTiles do
		local uid = equippedUid(slot, classId)
		local it = uid and bag[uid]
		if it then
			local r = rarityOf(it)
			s.Name.Text = displayName(it)
			s.Name.TextColor3 = r.Color
			s.Sub.Text = ('<font color="#%s">%s</font>  ·  %d%% roll'):format(r.Color:ToHex(), r.Id, LootData.Quality(it))
			s.Stroke.Color = r.Color
		else
			s.Name.Text = slot == "Armor" and "No armor" or class.Weapon
			s.Name.TextColor3 = MUTED
			s.Sub.Text = slot == "Armor" and "Nothing worn" or "Starter weapon"
			s.Stroke.Color = IDLE_STROKE
		end
		local sel = selectedUid == (it and uid or ("starter:" .. slot))
		s.Stroke.Thickness = sel and 3 or 2
		if sel then
			s.Stroke.Color = Color3.new(1, 1, 1)
		end
	end
	local count = 0
	for _ in bag do
		count += 1
	end
	dustLine.Text = ('<font color="#%s">Ash Dust</font>  <b>%d</b>'):format(DUST_COLOR:ToHex(), player:GetAttribute("Dust") or 0)
	local full = count >= LootData.BagSize
	bagLine.Text = ('<font color="#%s">Bag</font>  <b>%d / %d</b>%s'):format(MUTED:ToHex(), count, LootData.BagSize, full and '  <font color="#E07A6A">FULL</font>' or "")
	gearPanel.Header.Subtitle.Text = full and "Your bag is full: new drops are salvaged into Ash Dust automatically."
		or "Every drop rolls its own stats. Compare, upgrade, and clear out what you don't need."
end

local function setEnabled(b, on, text)
	b.Active = on
	b.AutoButtonColor = on
	b.BackgroundTransparency = on and 0 or 0.55
	b.TextTransparency = on and 0 or 0.35
	if text then
		b.Text = text
	end
end

renderDetail = function()
	-- bulk bar
	local n, gold, dust = 0, 0, 0
	for uid in picked do
		local it = bag[uid]
		if it and not it.K and not isEquippedAnywhere(uid) then
			n += 1
			gold += LootData.SellPrice(it)
			dust += LootData.SalvageValue(it)
		end
	end
	selectBtn.Text = selectMode and "Done" or "Select"
	selectBtn.BackgroundColor3 = selectMode and SELECTED or BG2
	bulkSell.Visible, bulkSalvage.Visible, bulkHint.Visible = selectMode, selectMode, not selectMode
	setEnabled(bulkSell, n > 0, n > 0 and ("Sell %d · %dg"):format(n, gold) or "Sell")
	setEnabled(bulkSalvage, n > 0, n > 0 and ("Salvage %d · %d dust"):format(n, dust) or "Salvage")

	local classId = currentClass()
	local class = ClassData.Get(classId)
	local starterSlot = selectedUid and selectedUid:match("^starter:(%a+)$")
	local it = selectedUid and bag[selectedUid]
	for _, b in { dEquip, dUpgrade, dLock, dSell, dSalvage } do
		b.Visible = it ~= nil
	end
	dNote.Text = ""
	if starterSlot then
		dStroke.Color = IDLE_STROKE
		dName.TextColor3 = MUTED
		dName.Text = starterSlot == "Armor" and "No armor" or class.Weapon
		dKind.Text = starterSlot == "Armor" and "Nothing worn" or ("Starter " .. class.Name .. " weapon")
		dQuality.Text = ""
		dStats.Text = starterSlot == "Armor" and "No protection." or "Balanced: every stat at its base value."
		dBlurb.Text = ""
		dEquip.Visible = true
		local on = equippedUid(starterSlot) == nil
		setEnabled(dEquip, not on, on and "Equipped" or (starterSlot == "Armor" and "Take armor off" or "Use starter weapon"))
		return
	end
	if not it then
		dStroke.Color = IDLE_STROKE
		dName.TextColor3 = MUTED
		dName.Text = "Select an item"
		dKind.Text = ""
		dQuality.Text = ""
		dStats.Text = "Click any gear in your bag to see its stats compared with what you have on."
		dBlurb.Text = ""
		return
	end
	local base = LootData.Get(it.B)
	local r = rarityOf(it)
	local stats = LootData.ItemStats(it)
	local equippedHere = equippedUid(base.Slot, base.Class) == selectedUid
	local q = LootData.Quality(it)
	local maxL = LootData.MaxLevel[base.Rarity] or 0
	dStroke.Color = r.Color
	dName.TextColor3 = r.Color
	dName.Text = displayName(it)
	dKind.Text = ('<font color="#%s"><b>%s</b></font>  %s %s'):format(r.Color:ToHex(), string.upper(r.Id), base.Class, string.lower(base.Slot))
	local qColor = q >= 75 and GOOD or (q <= 30 and BAD or Color3.fromRGB(230, 220, 200))
	dQuality.Text = ('Roll <font color="#%s"><b>%d%%</b></font>   ·   Level <b>%d / %d</b>'):format(qColor:ToHex(), q, it.L or 0, maxL)
	-- compare with what this item's class has on in that slot (nothing to compare when it's on)
	local compare = equippedHere and false or (equippedStats(base.Slot, base.Class) or nil)
	if compare == nil and not equippedHere and base.Slot == "Armor" then
		compare = { Defense = 0, Health = 0 }
	end
	dStats.Text = statsText(stats, compare, base) .. (equippedHere and "" or '\n<font size="12" color="#A59BAA">▲▼ vs. what you have on</font>')
	dBlurb.Text = base.Blurb or ""

	-- buttons
	local mine = base.Class == classId
	if equippedHere then
		setEnabled(dEquip, base.Slot == "Armor" or true, base.Slot == "Armor" and "Unequip" or "Unequip (use starter)")
	else
		setEnabled(dEquip, mine, mine and "Equip" or (base.Class .. " only"))
	end
	local g, d = LootData.UpgradeCost(it)
	if g then
		local afford = goldValue.Value >= g and (player:GetAttribute("Dust") or 0) >= d
		setEnabled(dUpgrade, afford, ("Upgrade to +%d  ·  %dg  %d dust"):format((it.L or 0) + 1, g, d))
	else
		setEnabled(dUpgrade, false, "Max level")
	end
	dLock.Text = it.K and "Unlock" or "Lock"
	dLock.BackgroundColor3 = it.K and GOLD or BG2
	local canDispose = not it.K and not isEquippedAnywhere(selectedUid)
	setEnabled(dSell, canDispose, "Sell " .. LootData.SellPrice(it) .. "g")
	setEnabled(dSalvage, canDispose, "Salvage " .. LootData.SalvageValue(it))
	if it.K then
		dNote.Text = "Locked: can't be sold or salvaged."
	elseif isEquippedAnywhere(selectedUid) then
		dNote.Text = "Equipped items can't be sold or salvaged."
	elseif g then
		dNote.Text = ("Each level: +%d%% damage / heal / defense / health."):format(LootData.LevelBonus * 100)
	end
end

renderAll = function()
	decodeBag()
	if selectedUid and not selectedUid:match("^starter:") and not bag[selectedUid] then
		selectedUid = nil
	end
	for uid in picked do
		if not bag[uid] then
			picked[uid] = nil
		end
	end
	for _, t in tiles do
		t:Destroy()
	end
	table.clear(tiles)
	local list = sortedBag()
	for i, uid in list do
		makeTile(uid, bag[uid], i)
	end
	emptyText.Visible = #list == 0
	emptyText.Text = next(bag) == nil and "No gear yet. Win dungeon runs to find weapons and armor." or "Nothing matches these filters."
	setFilterButtons()
	renderSlots()
	renderDetail()
end

---------------------------------------------------------------- actions
for slot, s in slotTiles do
	s.Button.MouseButton1Click:Connect(function()
		local uid = equippedUid(slot)
		selectedUid = (uid and bag[uid]) and uid or ("starter:" .. slot)
		selectMode = false
		table.clear(picked)
		renderAll()
	end)
end

selectBtn.MouseButton1Click:Connect(function()
	selectMode = not selectMode
	table.clear(picked)
	renderAll()
end)

local function bulk(action)
	local list = {}
	for uid in picked do
		table.insert(list, uid)
	end
	if #list > 0 and request(action, list) then
		table.clear(picked)
		selectMode = false
	end
	renderAll()
end
bulkSell.MouseButton1Click:Connect(function()
	bulk("SellGear")
end)
bulkSalvage.MouseButton1Click:Connect(function()
	bulk("SalvageGear")
end)

dEquip.MouseButton1Click:Connect(function()
	if not dEquip.Active then
		return
	end
	local starterSlot = selectedUid and selectedUid:match("^starter:(%a+)$")
	local it = selectedUid and bag[selectedUid]
	if starterSlot then
		request("UnequipSlot", starterSlot)
	elseif it then
		local base = LootData.Get(it.B)
		if equippedUid(base.Slot, base.Class) == selectedUid then
			request("UnequipSlot", base.Slot)
		else
			request("EquipGear", selectedUid)
		end
	end
end)
dUpgrade.MouseButton1Click:Connect(function()
	if dUpgrade.Active and selectedUid then
		request("UpgradeGear", selectedUid)
	end
end)
dLock.MouseButton1Click:Connect(function()
	local it = selectedUid and bag[selectedUid]
	if it then
		request("LockGear", selectedUid, not it.K)
	end
end)
dSell.MouseButton1Click:Connect(function()
	if dSell.Active and selectedUid then
		request("SellGear", { selectedUid })
	end
end)
dSalvage.MouseButton1Click:Connect(function()
	if dSalvage.Active and selectedUid then
		request("SalvageGear", { selectedUid })
	end
end)

-- live updates (coalesced: several attributes change together)
local pending = false
local function queueRender()
	if pending then
		return
	end
	pending = true
	task.defer(function()
		pending = false
		if gearPanel.Visible then
			renderAll()
		end
	end)
end
for _, a in { "Gear", "Dust", "Class" } do
	player:GetAttributeChangedSignal(a):Connect(queueRender)
end
for _, c in ClassData.Classes do
	player:GetAttributeChangedSignal("WeaponUid_" .. c.Id):Connect(queueRender)
	player:GetAttributeChangedSignal("ArmorUid_" .. c.Id):Connect(queueRender)
end
goldValue.Changed:Connect(queueRender)

Icons.Set(gearButton.Icon, "sword")
addHover(gearButton)
gearButton.MouseButton1Click:Connect(function()
	selectMode = false
	table.clear(picked)
	renderAll()
	showPanel(gearPanel)
end)

