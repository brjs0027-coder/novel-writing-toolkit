// AppKit companion. The parent writes a bounded set of presentation fields
// to stdin. No HTTP requests, click monitors, screen access or model keys.
import Foundation
import AppKit

struct PetStatus: Decodable {
    let actor: String
    let language: String
    let motion: String
    let job: Int
    let disabled: Bool
    let done: Bool
    let command: String
}

let actors = ["GPT", "Claude", "Gemini", "Local"]
let clips = ["blink":1, "idle":36, "cheer":20, "drag":16, "summon":36,
             "pet":18, "snack":29, "rest":36, "read":50, "write":49,
             "wonder":36, "savor":36]

final class Frames {
    let folder: URL
    let cache = NSCache<NSString,NSImage>()
    init(_ path: String) {
        folder = URL(fileURLWithPath:path, isDirectory:true)
        cache.totalCostLimit = 92 * 1024 * 1024
    }

    // Same per-material correction as desktop/Sprites.cs. Original pixels
    // remain on disk. Un-premultiply before classifying translucent edges.
    private func whiteDragon(_ source: CGImage) -> CGImage? {
        let w = source.width, h = source.height
        let flags = CGBitmapInfo.byteOrder32Big.rawValue | CGImageAlphaInfo.premultipliedLast.rawValue
        guard let canvas = CGContext(data:nil, width:w, height:h, bitsPerComponent:8,
                                    bytesPerRow:w*4, space:CGColorSpaceCreateDeviceRGB(),
                                    bitmapInfo:flags), let address = canvas.data else { return nil }
        canvas.draw(source, in:CGRect(x:0,y:0,width:CGFloat(w),height:CGFloat(h)))
        let bytes = address.assumingMemoryBound(to:UInt8.self)
        for i in stride(from:0,to:w*h*4,by:4) {
            let alpha = Double(bytes[i+3])/255
            if alpha <= 0 { continue }
            let r = Double(bytes[i])/alpha, g = Double(bytes[i+1])/alpha, b = Double(bytes[i+2])/alpha
            if g < 45 || r <= g || b-g < -5 { continue }
            let chroma = max(r,g,b) - min(r,g,b)
            let amount = min(1.0,min((g-45)/50,(b-g+5)/8),min((75-chroma)/20,(r-g)/9))
            if amount <= 0 { continue }
            let v = (3*r+3*g+2*b)/8 + 0.12*(r-g)
            let mid = min(1,max(0,(v-130)/82)), light = min(1,max(0,(v-205)/46))
            let ivory = min(255,v+21*mid-19*light)
            let gg = ivory-9+4*mid+4*light
            let bb = ivory+12-6*mid-7*light
            bytes[i] = UInt8(clamping:Int(((r+amount*(ivory-r))*alpha).rounded()))
            bytes[i+1] = UInt8(clamping:Int(((g+amount*(gg-g))*alpha).rounded()))
            bytes[i+2] = UInt8(clamping:Int(((b+amount*(bb-b))*alpha).rounded()))
        }
        return canvas.makeImage()
    }

    func file(_ actor: String, _ clip: String, _ index: Int) -> URL {
        return folder.appendingPathComponent(actor).appendingPathComponent(clip)
            .appendingPathComponent(String(format:"%03d.png",index))
    }

    func image(_ actor: String, _ clip: String, _ index: Int) -> NSImage? {
        guard actors.contains(actor), let n = clips[clip], index >= 0, index < n else { return nil }
        let key = "\(actor)/\(clip)/\(index)" as NSString
        if let image = cache.object(forKey:key) { return image }
        guard let loaded = NSImage(contentsOf:file(actor,clip,index)),
              let raw = loaded.cgImage(forProposedRect:nil,context:nil,hints:nil),
              raw.width == 512, raw.height == 576 else { return nil }
        let pixels = actor == "GPT" ? whiteDragon(raw) ?? raw : raw
        let image = NSImage(cgImage:pixels,size:NSSize(width:256,height:288))
        cache.setObject(image,forKey:key,cost:512*576*4)
        return image
    }

    func verify() -> Bool {
        var count = 0
        for actor in actors {
            for (clip,n) in clips {
                if actor == "Local" && (clip == "wonder" || clip == "savor" || clip == "blink") { continue }
                for frame in 0..<n {
                    let valid = autoreleasepool { self.image(actor,clip,frame) != nil }
                    if !valid {
                        print("Missing image", actor, clip, frame)
                        return false
                    }
                    count += 1
                }
            }
        }
        print("PASS",count,"desktop frames")
        return true
    }
}

final class PetView: NSView {
    let frames: Frames
    var state: PetStatus
    let indicator: NSStatusItem
    var clock: Timer?
    var speed: CGFloat = 1.5
    var clip = "idle", backward = false
    var manual = "", until = 0.0, started = 0.0
    var old: NSImage?, current: NSImage?, next: NSImage?
    var fraction: CGFloat = 0, fade: CGFloat = 1
    var nextIdle = 0.0, lastIdle = ""
    var pausedAt: Double?
    var paused = false, quitting = false, fixedSpot = false
    var picked = false, moving = false, carried = false
    var grab = NSPoint.zero, startPoint = NSPoint.zero
    var actionAt = -100.0, taps = 0, carryUntil = 0.0
    var now: Double { return ProcessInfo.processInfo.systemUptime }
    var menuOwner: String {
        switch state.actor {
        case "GPT": return tr("GPT 龙娘","GPT","GPT 竜娘")
        case "Claude": return tr("Claude 大小姐","Claude","Claude お嬢様")
        case "Gemini": return "Gemini"
        default: return tr("小猫","Kitten","子猫")
        }
    }
    func tr(_ zh: String, _ en: String, _ ja: String) -> String {
        return state.language == "en" ? en : state.language == "ja" ? ja : zh
    }

    init(_ source: Frames, _ initial: PetStatus) {
        frames = source
        state = initial
        indicator = NSStatusBar.system.statusItem(withLength:NSStatusItem.variableLength)
        super.init(frame:NSRect(x:0,y:0,width:384,height:432))
        indicator.button?.title = "✦"
        started = now
        nextIdle = now + Double.random(in:12...18)
        current = frames.image(initial.actor,"idle",0)
    }
    required init?(coder: NSCoder) { fatalError("No archive") }
    override var isOpaque: Bool { return false }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { return true }

    @objc private func timerTick(_ timer: Timer) { tick() }
    func begin() {
        let redraw = Timer(timeInterval:1.0/30,target:self,selector:#selector(timerTick(_:)),userInfo:nil,repeats:true)
        clock = redraw
        RunLoop.main.add(redraw,forMode:.common)
        NotificationCenter.default.addObserver(self,selector:#selector(monitorsChanged(_:)),
            name:NSApplication.didChangeScreenParametersNotification,object:nil)
        resize(150)
        receive(state)
        tick()
    }

    @objc private func monitorsChanged(_ event: Notification) {
        if let panel = window { place(panel.frame.origin,using:panel.screen ?? screenHere()) }
    }
    func screenHere() -> NSScreen? {
        let cursor = NSEvent.mouseLocation
        return NSScreen.screens.first { $0.frame.contains(cursor) } ?? NSScreen.main
    }
    func place(_ origin: NSPoint, using display: NSScreen?) {
        guard let panel = window, let area = display?.visibleFrame else { return }
        let size = panel.frame.size
        let x = max(area.minX,min(origin.x,area.maxX-size.width))
        let y = max(area.minY,min(origin.y,area.maxY-size.height))
        panel.setFrameOrigin(NSPoint(x:x,y:y))
    }
    func rescue() {
        guard let display = screenHere() else { return }
        let area = display.visibleFrame
        place(NSPoint(x:area.maxX-bounds.width-12,y:area.minY+8),using:display)
    }
    func resize(_ percent: Int) {
        guard let panel = window else { return }
        let display = panel.screen ?? screenHere()
        let foot = NSPoint(x:panel.frame.midX,y:panel.frame.minY)
        speed = CGFloat(percent)/100.0
        panel.setContentSize(NSSize(width:256*speed,height:288*speed))
        place(NSPoint(x:foot.x-bounds.width/2,y:foot.y),using:display)
    }

    func receive(_ incoming: PetStatus) {
        guard !quitting else { return }
        if incoming.command == "recall" { farewell(); return }
        let previous = state
        state = incoming
        let changed = incoming.actor != previous.actor
        if changed {
            frames.cache.removeAllObjects()
            current = frames.image(incoming.actor,"idle",0)
            old = nil; next = nil; fade = 1; clip = "idle"; backward = false
            started = now; nextIdle = now + 15; pausedAt = paused ? now : nil
            actionAt = -100; taps = 0
            needsDisplay = true
        }
        if changed || state.motion != previous.motion { manual = ""; until = 0 }
        indicator.isVisible = !state.disabled
        if state.disabled {
            picked = false; moving = false; carried = false
            window?.orderOut(nil)
            return
        }
        if window?.isVisible == false { window?.orderFrontRegardless() }
        if incoming.command == "drag" && !fixedSpot {
            let point = NSEvent.mouseLocation
            grab = NSPoint(x:bounds.width/2,y:bounds.height*0.58)
            place(NSPoint(x:point.x-grab.x,y:point.y-grab.y),using:screenHere())
            carried = !fixedSpot && (NSEvent.pressedMouseButtons & 1) == 1
            carryUntil = now + 45
            moving = carried
        } else if incoming.command == "rescue" {
            carried = false; moving = false; picked = false; rescue()
        }
        if !changed && !paused && incoming.done && incoming.job > 0 &&
            (incoming.job != previous.job || !previous.done) {
            preview("cheer")
            actionAt = now
        }
        buildMenu()
    }

    func preview(_ action: String) {
        if state.motion != "idle" || paused || quitting { return }
        manual = action
        until = now + (onDesk(action) ? 5.6 : Double(clips[action] ?? 24)/12)
        nextIdle = until + Double.random(in:12...18)
    }
    func onDesk(_ action: String) -> Bool { return action == "read" || action == "write" }
    func follow() {
        let point = NSEvent.mouseLocation
        place(NSPoint(x:point.x-grab.x,y:point.y-grab.y),using:screenHere())
    }
    func switchTo(_ name: String, reverse: Bool = false) {
        old = current
        started = now
        clip = name
        backward = reverse
        fade = 0
    }
    func advance(_ target: String, time: Double) {
        let desk = onDesk(target)
        if clip == "summon" && target != "drag" {
            if desk == backward {
                started = time - max(0,35.0/24 - (time-started))
                backward.toggle()
            }
            if time-started >= 1.5 { switchTo(target) }
        } else if target != "drag" && onDesk(clip) != desk {
            switchTo("summon",reverse:!desk)
        } else if clip != target {
            switchTo(target)
        }
        let total = clips[clip] ?? 36
        let elapsed = max(0,time-started)
        let position = elapsed * (clip == "summon" ? 24 : 12)
        let whole = Int(position)
        var index = whole % total
        var neighbor = (index+1) % total
        if clip == "summon" {
            neighbor = min(index+1,total-1)
            if backward { index = total-1-index; neighbor = total-1-neighbor }
        }
        fraction = CGFloat(position-Double(whole))
        fade = min(1,CGFloat(elapsed/0.16))
        if fade >= 1 { old = nil }
        current = frames.image(state.actor,clip,index) ?? frames.image(state.actor,"idle",0)
        next = frames.image(state.actor,clip,neighbor) ?? current
    }
    func tick() {
        if state.disabled { return }
        let time = now
        if carried {
            if (NSEvent.pressedMouseButtons & 1) == 0 || time > carryUntil {
                moving = false; carried = false; preview("pet")
            } else { follow() }
        }
        // Transparent margins do not eat clicks while working on another app.
        if let panel = window, !picked && !carried {
            let local = panel.convertPoint(fromScreen:NSEvent.mouseLocation)
            let inside = bounds.insetBy(dx:bounds.width*0.115,dy:bounds.height*0.035).contains(local)
            if panel.ignoresMouseEvents == inside { panel.ignoresMouseEvents = !inside }
        }
        if paused { return }
        if time >= until { manual = "" }
        if !quitting && !moving && state.motion == "idle" && manual.isEmpty && time >= nextIdle {
            let options = state.actor == "Local" ? ["pet","rest"] : ["wonder","savor","pet","wonder","savor","snack"]
            let choice = options.filter { $0 != lastIdle }.randomElement() ?? "pet"
            lastIdle = choice
            preview(choice)
        }
        let action = quitting ? "pet" : moving ? "drag" : state.motion != "idle" ? state.motion : manual.isEmpty ? "idle" : manual
        advance(action,time:time)
        needsDisplay = true
    }

    override func draw(_ dirtyRect: NSRect) {
        guard let context = NSGraphicsContext.current else { return }
        context.cgContext.clear(bounds)
        context.imageInterpolation = .high
        func layer(_ image: NSImage?, _ weight: CGFloat) {
            if weight < 0.001 { return }
            image?.draw(in:bounds,from:.zero,operation:.plusLighter,fraction:weight,respectFlipped:false,hints:nil)
        }
        let mix: CGFloat = old == nil ? 1 : fade
        layer(old,1-mix)
        layer(current,mix*(1-fraction))
        layer(next,mix*fraction)
        let age = (pausedAt ?? now) - actionAt
        if age < 0 || age > 1.2 { return }
        let accent: NSColor
        switch state.actor {
        case "GPT": accent = NSColor(calibratedRed:0.36,green:0.65,blue:0.96,alpha:1)
        case "Claude": accent = NSColor(calibratedRed:0.96,green:0.49,blue:0.30,alpha:1)
        default: accent = NSColor(calibratedRed:0.66,green:0.44,blue:0.92,alpha:1)
        }
        for n in 0..<8 {
            let t = (age-Double(n)*0.04)/0.9
            if t <= 0 || t >= 1 { continue }
            let alpha = CGFloat(sin(t * .pi))
            let side: CGFloat = n % 2 == 0 ? 1 : -1
            let x = bounds.midX + side*speed*(60 + CGFloat(n%3)*10 + 17*alpha)
            let y = speed*(105 + CGFloat(n%4)*15 + 85*CGFloat(t))
            let mark = (n % 3 == 1 ? "♥" : n % 3 == 2 ? "✦" : state.actor == "GPT" ? "◆" : "★") as NSString
            let color = n % 3 == 1 ? NSColor(calibratedRed:0.94,green:0.47,blue:0.55,alpha:1) : accent
            mark.draw(at:NSPoint(x:x,y:y),withAttributes:[
                .font:NSFont.systemFont(ofSize:max(1,15*speed*alpha)),
                .foregroundColor:color.withAlphaComponent(alpha)
            ])
        }
    }

    override func mouseDown(with event: NSEvent) {
        if event.modifierFlags.contains(.control) { rightMouseDown(with:event); return }
        picked = true
        grab = event.locationInWindow
        startPoint = NSEvent.mouseLocation
    }
    override func mouseDragged(with event: NSEvent) {
        guard picked && !fixedSpot else { return }
        let p = NSEvent.mouseLocation
        if abs(p.x-startPoint.x) + abs(p.y-startPoint.y) > 5 { moving = true }
        if moving { follow() }
    }
    override func mouseUp(with event: NSEvent) {
        guard picked else { return }
        let moved = moving
        picked = false; moving = false
        if paused { return }
        if moved { preview("pet"); return }
        taps = now-actionAt < 1.2 ? taps+1 : 1
        actionAt = now
        preview(taps >= 3 ? "cheer" : "pet")
        if taps >= 3 { taps = 0 }
    }
    override func rightMouseDown(with event: NSEvent) {
        if !quitting { NSMenu.popUpContextMenu(buildMenu(),with:event,for:self) }
    }
    @discardableResult func buildMenu() -> NSMenu {
        let menu = NSMenu()
        menu.autoenablesItems = false
        let title = menu.addItem(withTitle:"✦  "+menuOwner,action:nil,keyEquivalent:"")
        title.isEnabled = false
        func item(_ label: String, _ command: String, _ checked: Bool = false, _ enabled: Bool = true) {
            let row = menu.addItem(withTitle:label,action:#selector(choose(_:)),keyEquivalent:"")
            row.target = self
            row.representedObject = command
            row.state = checked ? .on : .off
            row.isEnabled = enabled
        }
        item(tr("打开写作室","Writing Room","執筆室"),"studio")
        item(tr("玩一会儿 · 网页","Play in browser","ブラウザで遊ぶ"),"play")
        menu.addItem(.separator())
        let canPreview = state.motion == "idle" && !paused
        item(tr("变出书桌","Summon desk","机を出す"),"write",false,canPreview)
        item(tr("翻书思考","Read","読書"),"read",false,canPreview)
        item(tr("打招呼","Wave","挨拶"),"pet",false,canPreview)
        item(tr("小点心","Snack","おやつ"),"snack",false,canPreview)
        item(tr("打盹","Nap","お昼寝"),"rest",false,canPreview)
        item(tr("庆祝","Celebrate","お祝い"),"cheer",false,canPreview)
        menu.addItem(.separator())
        let levels = NSMenu()
        for pct in [65,80,100,125,150,175] {
            let opt = levels.addItem(withTitle:"\(pct)%",action:#selector(choose(_:)),keyEquivalent:"")
            opt.target = self
            opt.representedObject = String(pct)
            opt.state = Int((speed*100).rounded()) == pct ? .on : .off
        }
        let size = menu.addItem(withTitle:tr("大小","Size","サイズ"),action:nil,keyEquivalent:"")
        size.submenu = levels
        item(tr("锁定位置","Lock position","位置を固定"),"lock",fixedSpot)
        item(paused ? tr("继续动作","Resume","再開") : tr("暂停动作","Pause","一時停止"),"pause")
        item(tr("移回右下角","Return to corner","右下に戻す"),"rescue")
        menu.addItem(.separator())
        item(tr("收回网页","Return to browser","ブラウザへ戻す"),"quit")
        indicator.menu = menu
        return menu
    }

    @objc private func choose(_ item: NSMenuItem) {
        guard let id = item.representedObject as? String, !quitting else { return }
        switch id {
        case "lock": fixedSpot.toggle()
        case "studio","play":
            let address = "http://127.0.0.1:18746/" + (id == "play" ? "?pet=play" : "")
            if let url = URL(string:address), NSWorkspace.shared.open(url), id == "play" {
                // The browser game takes over this character after the process exits.
                window?.orderOut(nil)
                NSApp.terminate(nil)
            }
        case "pause":
            if let at = pausedAt {
                let lost = now-at
                started += lost; until += lost; nextIdle += lost; actionAt += lost
                pausedAt = nil
            } else { pausedAt = now; taps = 0 }
            paused.toggle()
        case "rescue": rescue()
        case "quit": farewell()
        default:
            if let pct = Int(id) { resize(pct) }
            else if clips[id] != nil { preview(id) }
        }
        buildMenu()
    }

    func farewell() {
        guard !quitting else { return }
        if state.disabled { NSApp.terminate(nil); return }
        quitting = true; paused = false; picked = false; carried = false
        let duration = onDesk(clip) || clip == "summon" ? 2.85 : 1.35
        DispatchQueue.main.asyncAfter(deadline:.now()+duration) {
            NSApp.terminate(nil)
        }
    }
}

let args = CommandLine.arguments
guard args.count >= 2 else { exit(2) }
let frames = Frames(args[1])
if args.count == 3 && args[2] == "--verify" {
    _ = NSApplication.shared
    exit(frames.verify() ? 0 : 1)
}
func inputStatus() -> PetStatus? {
    guard let line = readLine(), line.utf8.count <= 512,
          let event = try? JSONDecoder().decode(PetStatus.self,from:Data(line.utf8)),
          actors.contains(event.actor), ["idle","read","write"].contains(event.motion) else { return nil }
    return event
}
guard let first = inputStatus() else { exit(2) }
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
guard frames.image(first.actor,"idle",0) != nil else { exit(3) }
let panel = NSPanel(contentRect:NSRect(x:0,y:0,width:384,height:432),
                    styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:false)
let view = PetView(frames,first)
panel.isReleasedWhenClosed = false
panel.isFloatingPanel = true
panel.hidesOnDeactivate = false
panel.isOpaque = false
panel.backgroundColor = .clear
panel.hasShadow = false
panel.level = .floating
panel.collectionBehavior = [.canJoinAllSpaces,.fullScreenAuxiliary]
panel.contentView = view
view.begin()
FileHandle.standardOutput.write(Data("READY\n".utf8))
DispatchQueue.global(qos:.utility).async {
    while let event = inputStatus() {
        DispatchQueue.main.async { view.receive(event) }
    }
    DispatchQueue.main.async {
        if !view.quitting { NSApp.terminate(nil) }
    }
}
app.run()
