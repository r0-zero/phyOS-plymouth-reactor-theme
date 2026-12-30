# Assets for the "reactor" theme: the phyOS logo inside rotating HUD rings.
NAME = "reactor"
CYAN = hex_rgb("#3fe8ff")
MAGENTA = hex_rgb("#ff3df0")
ICE = hex_rgb("#e4fbff")


def ring_canvas(size):
    c = canvas(size, size)
    return c, ImageDraw.Draw(c), size * SS // 2


def make(out, logo_path):
    # background: deep navy radial gradient with a faint dot grid
    w, h = 1920, 1080
    rgb = radial_gradient(w, h, w / 2, h * 0.46, (9, 28, 42), (1, 3, 8), 1050, 0.8)
    yy, xx = np.mgrid[0:h, 0:w]
    dots = ((xx % 32 == 16) & (yy % 32 == 16)).astype(np.float32)
    dots = np.asarray(Image.fromarray((dots * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    rgb = rgb + dots[..., None] * np.array(CYAN, np.float32) * 0.22
    dither_save_rgb(rgb, os.path.join(out, "background.png"))

    # outer ticks: 120 marks, every tenth one long
    c, d, m = ring_canvas(640)
    r = 300 * SS
    for i in range(120):
        a = math.radians(i * 3)
        ln = (18 if i % 10 == 0 else 7) * SS
        wd = (3 if i % 10 == 0 else 2) * SS
        x0, y0 = m + math.sin(a) * r, m - math.cos(a) * r
        x1, y1 = m + math.sin(a) * (r - ln), m - math.cos(a) * (r - ln)
        d.line((x0, y0, x1, y1), fill=CYAN + (150 if i % 10 == 0 else 90,), width=wd)
    save(finish(glow(c, 3 * SS, 0.7), 640, 640), os.path.join(out, "ring-ticks.png"))

    # main arcs: three thick segments
    c, d, m = ring_canvas(564)
    for a0, a1 in ((0, 72), (96, 204), (226, 334)):
        arc(d, m, m, 252 * SS, a0, a1, 12 * SS, CYAN + (235,))
        arc(d, m, m, 238 * SS, a0 + 4, a0 + 22, 3 * SS, ICE + (200,))
    save(finish(glow(c, 9 * SS, 1.3), 564, 564), os.path.join(out, "ring-arcs.png"))

    # accent: thin circle with two magenta segments and markers
    c, d, m = ring_canvas(600)
    arc(d, m, m, 276 * SS, 0, 360, 2 * SS, CYAN + (50,))
    for a0 in (40, 220):
        arc(d, m, m, 276 * SS, a0, a0 + 28, 5 * SS, MAGENTA + (255,))
        a = math.radians(a0 + 34)
        x, y = m + math.sin(a) * 276 * SS, m - math.cos(a) * 276 * SS
        d.ellipse((x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS), fill=MAGENTA + (255,))
    save(finish(glow(c, 6 * SS, 1.4), 600, 600), os.path.join(out, "ring-accent.png"))

    # inner dashed ring
    c, d, m = ring_canvas(390)
    for i in range(48):
        arc(d, m, m, 172 * SS, i * 7.5, i * 7.5 + 4.2, 5 * SS, CYAN + (190,))
    save(finish(glow(c, 4 * SS, 1.0), 390, 390), os.path.join(out, "ring-inner.png"))

    # radar sweep: a fading wedge between the inner and main rings
    s = 500 * SS
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    dx, dy = xx - s / 2, yy - s / 2
    rr = np.sqrt(dx * dx + dy * dy) / SS
    ang = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360  # 0 = up, clockwise
    tail = np.clip(1 - (360 - ang) / 110, 0, 1) ** 2.2
    tail[ang < 250] = 0
    band = np.clip((rr - 186) / 16, 0, 1) * np.clip((240 - rr) / 16, 0, 1)
    alpha = tail * band * 120
    arr = np.zeros((s, s, 4), np.uint8)
    arr[..., :3] = CYAN
    arr[..., 3] = alpha.astype(np.uint8)
    save(finish(Image.fromarray(arr), 500, 500), os.path.join(out, "sweep.png"))

    # logo with and without glow halo
    save(tint_logo(logo_path, 150, ICE, None, 0, 40), os.path.join(out, "logo.png"))
    halo = tint_logo(logo_path, 150, CYAN, CYAN, 18, 40)
    save(halo, os.path.join(out, "logo-glow.png"))

    bar_assets(out, CYAN)
    password_assets(out, CYAN, MAGENTA)


SCRIPT = r'''
# phyOS "reactor" Plymouth theme: the phyOS logo inside rotating HUD rings.

Window.SetBackgroundTopColor(0.004, 0.012, 0.03);
Window.SetBackgroundBottomColor(0.004, 0.012, 0.03);

W = Window.GetWidth();
H = Window.GetHeight();
X0 = Window.GetX();
Y0 = Window.GetY();
u = Math.Min(W / 1920, H / 1080);
cx = X0 + W / 2;
cy = Y0 + H * 0.45;

tc.red = 0.89; tc.green = 0.98; tc.blue = 1.0;
dim.red = 0.45; dim.green = 0.75; dim.blue = 0.85;

fun scaled(name) {
    local.img = Image(name);
    return img.Scale(img.GetWidth() * u, img.GetHeight() * u);
}

fun centered(img, z) {
    local.s = Sprite(img);
    s.SetPosition(cx - img.GetWidth() / 2, cy - img.GetHeight() / 2, z);
    return s;
}

bg_image = Image("background.png");
bg = Sprite(bg_image.Scale(W, H));
bg.SetPosition(X0, Y0, -100);

# speed is radians per refresh; every is how many refreshes pass between redraws
rings[0].image = scaled("ring-ticks.png");  rings[0].speed = 0.0012; rings[0].every = 6;
rings[1].image = scaled("ring-arcs.png");   rings[1].speed = -0.008; rings[1].every = 2;
rings[2].image = scaled("ring-accent.png"); rings[2].speed = 0.012;  rings[2].every = 2;
rings[3].image = scaled("ring-inner.png");  rings[3].speed = -0.004; rings[3].every = 4;
rings[4].image = scaled("sweep.png");       rings[4].speed = 0.025;  rings[4].every = 2;
for (i = 0; i < 5; i++) {
    rings[i].sprite = centered(rings[i].image, 10 + i);
    rings[i].angle = i * 1.3;
}

glow_sprite = centered(scaled("logo-glow.png"), 20);
logo_sprite = centered(scaled("logo.png"), 21);

bar_y = cy + 360 * u;
track_image = scaled("track.png");
track = Sprite(track_image);
track.SetPosition(cx - track_image.GetWidth() / 2, bar_y, 30);
bar_image = scaled("bar.png");
bar = Sprite();
bar.SetZ(31);
bar_pad = 12 * u;
bar_inner = bar_image.GetWidth() - 2 * bar_pad;
progress_shown = -1;

fun set_progress(p) {
    if (p < 0.005)
        p = 0.005;
    if (Math.Abs(p - progress_shown) < 0.004)
        return;
    progress_shown = p;
    bar.SetImage(bar_image.Scale(bar_inner * p + 2 * bar_pad, bar_image.GetHeight()));
    bar.SetPosition(cx - bar_inner / 2 - bar_pad, bar_y - bar_image.GetHeight() / 2 + 1, 31);
}
set_progress(0);

if (Plymouth.GetMode() != "boot") {
    track.SetOpacity(0);
    bar.SetOpacity(0);
}

prompt_y = bar_y - 20 * u;
msg_y = bar_y + 112 * u;

fun theme_prompt_active(on) {
    if (on) {
        track.SetOpacity(0);
        bar.SetOpacity(0);
    } else if (Plymouth.GetMode() == "boot") {
        track.SetOpacity(1);
        bar.SetOpacity(1);
    }
}

fun progress_callback(duration, progress) {
    set_progress(progress);
}
Plymouth.SetBootProgressFunction(progress_callback);

frame = 0;
fun refresh() {
    frame++;
    local.pulse = 0.5 + 0.5 * Math.Sin(frame * 0.06);
    glow_sprite.SetOpacity(0.35 + 0.65 * pulse);
    for (i = 0; i < 5; i++) {
        if (frame % rings[i].every == 0) {
            rings[i].angle += rings[i].speed * rings[i].every;
            rings[i].sprite.SetImage(rings[i].image.Rotate(rings[i].angle));
        }
    }
}
Plymouth.SetRefreshFunction(refresh);
'''

TITLE = "phyOS Reactor"
DESCRIPTION = "phyOS logo inside rotating cyan and magenta HUD rings"
