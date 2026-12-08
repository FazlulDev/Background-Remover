
import base64
import streamlit as st
from pathlib import Path
from rembg import remove, new_session
from PIL import Image
from io import BytesIO

# ==========================================
# 1. KONFIGURASI APLIKASI
# ==========================================

LOGO_PATH = Path(__file__).parent / "assets" / "logo.png"

if LOGO_PATH.exists():
    LOGO_DATA_URI = "data:image/png;base64," + base64.b64encode(
        LOGO_PATH.read_bytes()
    ).decode("ascii")
else:
    LOGO_DATA_URI = ""

st.set_page_config(
    page_title="BGR — Background Remover",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "✂",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. TEMA (GELAP / TERANG)
# ==========================================

THEME_SCRIPT = """
<script>
(function () {
    var win = window.parent;
    var doc = win.document;
    var root = doc.documentElement;

    try {
        var saved = win.localStorage.getItem("bgr-theme");
        if (saved === "dark" || saved === "light") {
            root.setAttribute("data-theme", saved);
        }
    } catch (error) {}

    function effectiveTheme() {
        var attr = root.getAttribute("data-theme");
        if (attr === "dark" || attr === "light") return attr;
        return win.matchMedia("(prefers-color-scheme: dark)").matches
            ? "dark"
            : "light";
    }

    function applyThemeAttrs() {
        var button = doc.querySelector("[data-theme-toggle]");
        if (!button) return;
        var isDark = effectiveTheme() === "dark";
        var label = isDark ? "Aktifkan tema terang" : "Aktifkan tema gelap";
        var pressed = isDark ? "true" : "false";
        if (button.getAttribute("aria-label") !== label) {
            button.setAttribute("aria-label", label);
        }
        if (button.getAttribute("aria-pressed") !== pressed) {
            button.setAttribute("aria-pressed", pressed);
        }
        if (button.getAttribute("title") !== label) {
            button.setAttribute("title", label);
        }
    }

    var syncScheduled = false;

    function scheduleSync() {
        if (syncScheduled) return;
        syncScheduled = true;
        win.requestAnimationFrame(function () {
            syncScheduled = false;
            applyThemeAttrs();
        });
    }

    if (!win.__bgrThemeBound) {
        win.__bgrThemeBound = true;
        doc.addEventListener("click", function (event) {
            var button = event.target.closest
                ? event.target.closest("[data-theme-toggle]")
                : null;
            if (!button) return;
            var next = effectiveTheme() === "dark" ? "light" : "dark";
            root.setAttribute("data-theme", next);
            try { win.localStorage.setItem("bgr-theme", next); } catch (error) {}
            applyThemeAttrs();
        });
        var observer = new win.MutationObserver(scheduleSync);
        observer.observe(doc.body, { childList: true, subtree: true });
        win.__bgrThemeObserver = observer;
    }

    scheduleSync();
})();
</script>
"""

st.iframe(THEME_SCRIPT, height=1)

# ==========================================
# 3. DESIGN TOKEN + CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');

:root, :root[data-theme="light"] {
    --bg: #f4f8f5;
    --panel: #ffffff;
    --text: #101713;
    --muted: #55635b;
    --line: #d5e0d9;
    --accent: #0b7a3b;
    --accent-contrast: #ffffff;
    --glow: rgba(11, 122, 59, 0.08);
    --panel-gradient: linear-gradient(
        180deg,
        rgba(11, 122, 59, 0.05),
        rgba(11, 122, 59, 0) 70%
    );
    --checker-a: #e3ebe5;
    --checker-b: #f8fbf9;
    --wave-1: #cdecd9;
    --wave-2: #a9e0c0;
    --outline-text: rgba(16, 23, 19, 0.35);
    color-scheme: light;
}

@media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) {
        --bg: #101211;
        --panel: #181c1a;
        --text: #f1f5f2;
        --muted: #8d9892;
        --line: #2a312d;
        --accent: #4dff8f;
        --accent-contrast: #06130b;
        --glow: rgba(77, 255, 143, 0.12);
        --panel-gradient: linear-gradient(
            180deg,
            rgba(77, 255, 143, 0.05),
            rgba(77, 255, 143, 0) 70%
        );
        --checker-a: #1b211e;
        --checker-b: #252c28;
        --wave-1: #14301f;
        --wave-2: #1c4429;
        --outline-text: rgba(241, 245, 242, 0.32);
        color-scheme: dark;
    }
}

:root[data-theme="dark"] {
    --bg: #101211;
    --panel: #181c1a;
    --text: #f1f5f2;
    --muted: #8d9892;
    --line: #2a312d;
    --accent: #4dff8f;
    --accent-contrast: #06130b;
    --glow: rgba(77, 255, 143, 0.12);
    --panel-gradient: linear-gradient(
        180deg,
        rgba(77, 255, 143, 0.05),
        rgba(77, 255, 143, 0) 70%
    );
    --checker-a: #1b211e;
    --checker-b: #252c28;
    --wave-1: #14301f;
    --wave-2: #1c4429;
    --outline-text: rgba(241, 245, 242, 0.32);
    color-scheme: dark;
}

html, body, .stApp {
    font-family: 'Instrument Sans', ui-sans-serif, system-ui, sans-serif;
}

header[data-testid="stHeader"],
#MainMenu, footer {
    display: none !important;
}

.stApp {
    background-color: var(--bg);
    background-image:
        radial-gradient(1000px 520px at 12% -8%, var(--glow), transparent 62%),
        radial-gradient(760px 420px at 88% 2%, var(--glow), transparent 58%);
    color: var(--text);
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 0;
    max-width: 1120px;
}

a:focus-visible,
button:focus-visible,
summary:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
    border-radius: 8px;
}

/* ---------- Navbar ---------- */

.bgr-nav {
    position: sticky;
    top: 12px;
    z-index: 60;
    display: flex;
    align-items: center;
    gap: 20px;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 10px 16px;
    margin-bottom: 30px;
}

.bgr-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 700;
    font-size: 17px;
    letter-spacing: -0.02em;
    color: var(--text);
    text-decoration: none;
}

.bgr-logo-img {
    display: block;
    height: 30px;
    width: auto;
    flex-shrink: 0;
}

.bgr-nav-links {
    display: flex;
    gap: 4px;
    margin-left: auto;
}

.bgr-nav-links a {
    color: var(--muted);
    text-decoration: none;
    font-size: 14px;
    font-weight: 500;
    padding: 8px 12px;
    border-radius: 8px;
    transition: color 0.15s ease, background-color 0.15s ease;
}

.bgr-nav-links a:hover {
    color: var(--text);
    background: var(--panel-gradient);
}

.theme-toggle {
    flex-shrink: 0;
    width: 38px;
    height: 38px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 8px;
    color: var(--text);
    cursor: pointer;
    transition: border-color 0.15s ease;
}

.theme-toggle:hover {
    border-color: var(--accent);
}

.theme-toggle .icon-sun { display: none; }
.theme-toggle .icon-moon { display: block; }

@media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) .theme-toggle .icon-sun {
        display: block;
    }
    :root:not([data-theme="light"]) .theme-toggle .icon-moon {
        display: none;
    }
}

:root[data-theme="dark"] .theme-toggle .icon-sun { display: block; }
:root[data-theme="dark"] .theme-toggle .icon-moon { display: none; }
:root[data-theme="light"] .theme-toggle .icon-sun { display: none; }
:root[data-theme="light"] .theme-toggle .icon-moon { display: block; }

/* ---------- Hero ---------- */

.hero {
    padding: 34px 0 6px;
    text-align: center;
}

.hero-eyebrow {
    color: var(--accent);
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 16px;
}

.hero h1 {
    font-size: clamp(40px, 6.2vw, 68px);
    font-weight: 500;
    letter-spacing: -0.045em;
    line-height: 1.04;
    margin: 0 0 18px;
    color: var(--text);
}

.hero-accent {
    color: var(--accent);
}

.hero-sub {
    max-width: 560px;
    margin: 0 auto 30px;
    color: var(--muted);
    font-size: 17px;
    line-height: 1.65;
}

.chips {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
    margin-top: 14px;
}

.chip {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 12.5px;
    font-weight: 500;
    color: var(--muted);
}

.note {
    text-align: center;
    color: var(--muted);
    font-size: 14px;
    margin-top: 16px;
}

.anchor-target {
    display: block;
    position: relative;
    top: -90px;
    height: 0;
    visibility: hidden;
}

/* ---------- Uploader ---------- */

[data-testid="stFileUploader"] label [data-testid="stMarkdownContainer"] p {
    color: var(--text);
    font-weight: 600;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: var(--panel);
    background-image: var(--panel-gradient);
    border: 1.5px dashed var(--line);
    border-radius: 16px;
    padding: 34px 24px;
    transition: border-color 0.15s ease, background-color 0.15s ease,
        box-shadow 0.15s ease;
}

[data-testid="stFileUploaderDropzone"]:hover,
[data-testid="stFileUploaderDropzone"]:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--glow);
}

[data-testid="stFileUploaderDropzoneInstructions"] {
    color: var(--muted);
}

[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--muted);
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderFile"] button {
    background: var(--bg);
    border: 1px solid var(--line);
    border-radius: 8px;
    color: var(--text);
}

[data-testid="stFileUploaderFile"] {
    background: var(--bg);
    border: 1px solid var(--line);
    border-radius: 10px;
    color: var(--text);
}

/* ---------- Tombol ---------- */

.stButton button,
[data-testid="stDownloadButton"] button {
    border-radius: 8px !important;
    min-height: 46px;
    font-family: inherit;
    font-weight: 600;
    border: 1px solid var(--line);
    background: var(--panel);
    color: var(--text);
}

.stButton button:hover,
[data-testid="stDownloadButton"] button:hover {
    border-color: var(--accent);
    color: var(--text);
}

.stButton button[kind="primary"] {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--accent-contrast);
}

.stButton button[kind="primary"]:hover {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--accent-contrast);
    filter: brightness(1.06);
}

/* ---------- Preview & status ---------- */

.section-title {
    font-size: clamp(26px, 3vw, 34px);
    font-weight: 500;
    letter-spacing: -0.03em;
    color: var(--text);
    margin: 8px 0 18px;
}

.preview-label {
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 4px 0 10px;
}

[data-testid="stImage"] img {
    border-radius: 12px;
    border: 1px solid var(--line);
}

[data-testid="stCaptionContainer"],
.stCaption {
    color: var(--muted) !important;
}

[data-testid="stAlert"] {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    color: var(--text);
}

[data-testid="stAlert"] p {
    color: var(--text);
}

[data-testid="stSpinner"] p {
    color: var(--muted);
}

/* ---------- Marquee ---------- */

.marquee {
    overflow: hidden;
    margin: 42px 0 6px;
    padding: 14px 0;
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
    -webkit-mask-image: linear-gradient(
        90deg, transparent, #000 6%, #000 94%, transparent
    );
    mask-image: linear-gradient(
        90deg, transparent, #000 6%, #000 94%, transparent
    );
}

.marquee-track {
    display: flex;
    width: max-content;
    animation: marquee-scroll 26s linear infinite;
}

.marquee-track span {
    padding-right: 56px;
    white-space: nowrap;
    font-size: clamp(30px, 4.2vw, 46px);
    font-weight: 500;
    letter-spacing: -0.03em;
    color: transparent;
    -webkit-text-stroke: 1px var(--outline-text);
}

.marquee-track .dot {
    color: var(--accent);
    -webkit-text-stroke: 0;
}

@keyframes marquee-scroll {
    from { transform: translateX(0); }
    to { transform: translateX(-50%); }
}

/* ---------- Cara kerja ---------- */

.steps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin: 18px 0 8px;
}

.step {
    background: var(--panel);
    background-image: var(--panel-gradient);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 24px 20px;
}

.step-num {
    color: var(--accent);
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.16em;
}

.step-title {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--text);
    margin: 10px 0 6px;
}

.step-desc {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.6;
}

/* ---------- Gelombang ---------- */

.wave-band {
    height: 130px;
    margin: 44px 0 10px;
    border-radius: 16px;
    overflow: hidden;
}

.wave-band svg {
    display: block;
    width: 100%;
    height: 100%;
}

.wave {
    animation: wave-drift 10s ease-in-out infinite alternate;
}

.wave-back {
    fill: var(--wave-1);
}

.wave-front {
    fill: var(--wave-2);
    animation-duration: 13s;
    animation-direction: alternate-reverse;
}

@keyframes wave-drift {
    from { transform: translateX(-40px); }
    to { transform: translateX(40px); }
}

/* ---------- FAQ ---------- */

details.faq {
    background: var(--panel);
    background-image: var(--panel-gradient);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 0 18px;
    margin-bottom: 10px;
}

details.faq summary {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    padding: 16px 0;
    cursor: pointer;
    list-style: none;
    font-weight: 600;
    font-size: 15.5px;
    color: var(--text);
}

details.faq summary::-webkit-details-marker {
    display: none;
}

details.faq summary::after {
    content: "+";
    color: var(--accent);
    font-weight: 600;
    font-size: 18px;
}

details.faq[open] summary::after {
    content: "\2212";
}

details.faq p {
    color: var(--muted);
    font-size: 14.5px;
    line-height: 1.65;
    margin: 0 0 16px;
}

/* ---------- Footer ---------- */

.bgr-footer {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 10px;
    border-top: 1px solid var(--line);
    margin-top: 44px;
    padding: 24px 0 30px;
    color: var(--muted);
    font-size: 13.5px;
}

/* ---------- Responsif ---------- */

@media (max-width: 760px) {
    .steps { grid-template-columns: 1fr; }
    .bgr-nav-links { display: none; }
    .theme-toggle { margin-left: auto; }
}

@media (max-width: 420px) {
    .block-container {
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }
    .bgr-nav { padding: 8px 12px; }
    .step { padding: 18px 16px; }
    .hero h1 { letter-spacing: -0.04em; }
}

@media (prefers-reduced-motion: reduce) {
    .marquee-track { animation: none; }
    .wave { animation: none; }
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 4. SESSION STATE
# ==========================================

if "original_image" not in st.session_state:
    st.session_state.original_image = None

if "processed_image" not in st.session_state:
    st.session_state.processed_image = None

# ==========================================
# 5. FUNGSI BACKGROUND REMOVAL
# ==========================================

MAX_DIMENSION = 2048


def resize_image(image):

    if max(image.size) <= MAX_DIMENSION:
        return image

    scale = MAX_DIMENSION / max(image.size)
    new_size = (
        round(image.width * scale),
        round(image.height * scale)
    )

    return image.resize(new_size, Image.LANCZOS)


@st.cache_resource(show_spinner=False)
def get_session():

    return new_session("u2net")


@st.cache_data(show_spinner=False)
def remove_background(image_bytes):

    return remove(image_bytes, session=get_session())


# ==========================================
# 5b. FRAME VISUAL (SCANNER & PEMBANDING)
# ==========================================

PREVIEW_MAX_DISPLAY = 1200
PREVIEW_MAX_WIDTH = 900


def make_display_image(image, max_dim=PREVIEW_MAX_DISPLAY):

    if max(image.size) <= max_dim:
        return image

    scale = max_dim / max(image.size)
    new_size = (
        round(image.width * scale),
        round(image.height * scale)
    )

    return image.resize(new_size, Image.LANCZOS)


def image_to_data_uri(image):

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    return (
        "data:image/png;base64,"
        + base64.b64encode(buffer.getvalue()).decode("ascii")
    )


PREVIEW_FRAME_CSS = """
:root {
    --panel: #ffffff;
    --text: #101713;
    --muted: #55635b;
    --line: #d5e0d9;
    --accent: #0b7a3b;
    --glow: rgba(11, 122, 59, 0.18);
    --checker-a: #e3ebe5;
    --checker-b: #f8fbf9;
}
html, body {
    margin: 0;
    padding: 0;
    background: transparent;
}
.stage {
    width: 100%;
    display: flex;
    justify-content: center;
}
.frame-box {
    position: relative;
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid var(--line);
    width: min(100%, __MAXW__px);
    aspect-ratio: __W__ / __H__;
    user-select: none;
    -webkit-user-select: none;
    touch-action: pan-y;
}
.frame-box:focus-within {
    outline: 3px solid var(--accent);
    outline-offset: 2px;
}
"""

SCANNER_CSS = """
.scan {
    background: var(--panel);
}
.scan img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}
.beam {
    position: absolute;
    left: 0;
    right: 0;
    top: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
    box-shadow: 0 0 20px 5px var(--glow);
    animation: bgr-scan 1.9s ease-in-out infinite alternate;
}
.badge {
    position: absolute;
    left: 12px;
    bottom: 12px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 999px;
    background: var(--panel);
    border: 1px solid var(--line);
    color: var(--text);
    font: 600 12px/1.2 system-ui, -apple-system, "Segoe UI", sans-serif;
}
.badge .dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: var(--accent);
    animation: bgr-pulse 1.2s ease-in-out infinite;
}
@keyframes bgr-scan {
    from { top: 0; }
    to { top: calc(100% - 2px); }
}
@keyframes bgr-pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.25; }
}
@media (prefers-reduced-motion: reduce) {
    .beam { animation: none; top: 50%; }
    .badge .dot { animation: none; }
}
"""

COMPARE_CSS = """
.cmp {
    background-color: var(--checker-b);
    background-image: conic-gradient(
        var(--checker-a) 25%,
        var(--checker-b) 0 50%,
        var(--checker-a) 0 75%,
        var(--checker-b) 0
    );
    background-size: 22px 22px;
}
.cmp .layer {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}
.cmp .layer-top {
    position: absolute;
    inset: 0;
    clip-path: inset(0 50% 0 0);
}
.cmp .layer-top img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}
.cmp .divider {
    position: absolute;
    top: 0;
    bottom: 0;
    left: 50%;
    width: 2px;
    background: var(--accent);
    box-shadow: 0 0 14px 2px var(--glow);
    transform: translateX(-1px);
}
.cmp .knob {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 38px;
    height: 38px;
    border-radius: 999px;
    background: var(--panel);
    border: 1px solid var(--line);
    color: var(--text);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.28);
}
.cmp .tag {
    position: absolute;
    top: 10px;
    padding: 5px 11px;
    border-radius: 999px;
    background: var(--panel);
    border: 1px solid var(--line);
    color: var(--muted);
    font: 600 11px/1 system-ui, -apple-system, "Segoe UI", sans-serif;
    letter-spacing: 0.04em;
}
.cmp .tag-left { left: 10px; }
.cmp .tag-right { right: 10px; }
.cmp .range {
    position: absolute;
    left: 12px;
    right: 12px;
    bottom: 2px;
    height: 1px;
    opacity: 0;
    pointer-events: none;
}
"""

PREVIEW_FRAME_THEME_JS = """
(function () {
    function syncTheme() {
        try {
            var parentDoc = window.parent.document;
            var cs = getComputedStyle(parentDoc.documentElement);
            ["--panel", "--text", "--muted", "--line", "--accent",
             "--glow", "--checker-a", "--checker-b"].forEach(function (name) {
                var value = cs.getPropertyValue(name);
                if (value) {
                    document.documentElement.style.setProperty(
                        name, value.trim()
                    );
                }
            });
        } catch (error) {}
    }
    syncTheme();
    try {
        new MutationObserver(syncTheme).observe(
            window.parent.document.documentElement,
            { attributes: true, attributeFilter: ["data-theme"] }
        );
        window.parent
            .matchMedia("(prefers-color-scheme: dark)")
            .addEventListener("change", syncTheme);
    } catch (error) {}
})();
"""

PREVIEW_FRAME_FIT_JS = """
(function () {
    function fit() {
        try {
            if (!window.frameElement) return;
            var stage = document.querySelector(".stage");
            if (!stage) return;
            window.frameElement.style.height =
                Math.ceil(stage.getBoundingClientRect().height + 2) + "px";
        } catch (error) {}
    }
    window.addEventListener("load", fit);
    window.addEventListener("resize", fit);
    setTimeout(fit, 80);
})();
"""

COMPARE_JS = """
(function () {
    var cmp = document.getElementById("cmp");
    var topLayer = document.getElementById("top-layer");
    var divider = document.getElementById("divider");
    var range = document.getElementById("range");

    function apply(value) {
        var v = Math.max(0, Math.min(100, value));
        topLayer.style.clipPath = "inset(0 " + (100 - v) + "% 0 0)";
        divider.style.left = v + "%";
        range.value = v;
    }

    range.addEventListener("input", function () {
        apply(parseFloat(range.value));
    });

    var dragging = false;

    function setFromX(x) {
        var rect = cmp.getBoundingClientRect();
        apply((x - rect.left) / rect.width * 100);
    }

    cmp.addEventListener("pointerdown", function (event) {
        dragging = true;
        try { cmp.setPointerCapture(event.pointerId); } catch (error) {}
        setFromX(event.clientX);
    });
    cmp.addEventListener("pointermove", function (event) {
        if (dragging) setFromX(event.clientX);
    });
    function stop() { dragging = false; }
    cmp.addEventListener("pointerup", stop);
    cmp.addEventListener("pointercancel", stop);

    apply(50);
})();
"""


def preview_frame_height(image):

    display = make_display_image(image)

    return max(
        120,
        round(min(display.width, PREVIEW_MAX_WIDTH)
              * display.height / display.width)
    )


def build_scanner_frame(image):

    display = make_display_image(image)
    width, height = display.size

    html = (
        "<!doctype html><html lang=\"id\"><head><meta charset=\"utf-8\">"
        "<style>"
        + PREVIEW_FRAME_CSS
        + SCANNER_CSS
        + "</style></head><body>"
        "<div class=\"stage\">"
        "<div class=\"frame-box scan\">"
        "<img src=\"__SRC__\" alt=\"Gambar asli sedang diproses\">"
        "<div class=\"beam\" aria-hidden=\"true\"></div>"
        "<div class=\"badge\">"
        "<span class=\"dot\" aria-hidden=\"true\"></span>"
        "Memindai gambar\u2026"
        "</div>"
        "</div>"
        "</div>"
        "<script>" + PREVIEW_FRAME_THEME_JS + "</script>"
        "<script>" + PREVIEW_FRAME_FIT_JS + "</script>"
        "</body></html>"
    )

    return (
        html
        .replace("__SRC__", image_to_data_uri(display))
        .replace("__MAXW__", str(min(width, PREVIEW_MAX_WIDTH)))
        .replace("__W__", str(width))
        .replace("__H__", str(height))
    )


def build_compare_frame(before_image, after_image):

    before = make_display_image(before_image)
    after = make_display_image(after_image)
    width, height = before.size

    html = (
        "<!doctype html><html lang=\"id\"><head><meta charset=\"utf-8\">"
        "<style>"
        + PREVIEW_FRAME_CSS
        + COMPARE_CSS
        + "</style></head><body>"
        "<div class=\"stage\">"
        "<div class=\"frame-box cmp\" id=\"cmp\">"
        "<img class=\"layer\" src=\"__AFTER__\" alt=\"Hasil tanpa background\">"
        "<div class=\"layer-top\" id=\"top-layer\">"
        "<img src=\"__BEFORE__\" alt=\"Gambar asli\">"
        "</div>"
        "<div class=\"divider\" id=\"divider\" aria-hidden=\"true\">"
        "<div class=\"knob\">"
        "<svg width=\"16\" height=\"16\" viewBox=\"0 0 24 24\" fill=\"none\" "
        "stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" "
        "stroke-linejoin=\"round\" aria-hidden=\"true\">"
        "<path d=\"M9 6l-6 6 6 6M15 6l6 6-6 6\"></path>"
        "</svg>"
        "</div>"
        "</div>"
        "<span class=\"tag tag-left\">Sebelum</span>"
        "<span class=\"tag tag-right\">Sesudah</span>"
        "<input class=\"range\" id=\"range\" type=\"range\" min=\"0\" "
        "max=\"100\" value=\"50\" step=\"0.1\" "
        "aria-label=\"Geser untuk membandingkan sebelum dan sesudah\">"
        "</div>"
        "</div>"
        "<script>" + PREVIEW_FRAME_THEME_JS + "</script>"
        "<script>" + COMPARE_JS + "</script>"
        "<script>" + PREVIEW_FRAME_FIT_JS + "</script>"
        "</body></html>"
    )

    return (
        html
        .replace("__AFTER__", image_to_data_uri(after))
        .replace("__BEFORE__", image_to_data_uri(before))
        .replace("__MAXW__", str(min(width, PREVIEW_MAX_WIDTH)))
        .replace("__W__", str(width))
        .replace("__H__", str(height))
    )


# ==========================================
# 6. NAVBAR
# ==========================================

st.markdown(f"""
<nav class="bgr-nav" aria-label="Navigasi utama">
    <a class="bgr-logo" href="#top">
        <img class="bgr-logo-img" src="{LOGO_DATA_URI}" alt="" aria-hidden="true">
        <span>BG Remover</span>
    </a>
    <div class="bgr-nav-links">
        <a href="#unggah">Unggah</a>
        <a href="#preview">Preview</a>
        <a href="#cara-kerja">Cara kerja</a>
        <a href="#faq">FAQ</a>
    </div>
    <button class="theme-toggle" type="button" data-theme-toggle
        aria-label="Ganti tema" title="Ganti tema" aria-pressed="false">
        <svg class="icon-sun" width="18" height="18" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="1.8"
            stroke-linecap="round" aria-hidden="true">
            <circle cx="12" cy="12" r="4.2"></circle>
            <path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4
                M5.3 5.3l1.7 1.7M17 17l1.7 1.7M18.7 5.3L17 7
                M7 17l-1.7 1.7"></path>
        </svg>
        <svg class="icon-moon" width="18" height="18" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="1.8"
            stroke-linecap="round" stroke-linejoin="round"
            aria-hidden="true">
            <path d="M20.6 14.2A8.6 8.6 0 1 1 9.8 3.4a7 7 0 1 0 10.8 10.8Z">
            </path>
        </svg>
    </button>
</nav>
""", unsafe_allow_html=True)

# ==========================================
# 7. HERO + UPLOAD
# ==========================================

st.markdown("""
<span class="anchor-target" id="top"></span>
<span class="anchor-target" id="unggah"></span>
<section class="hero">
    <div class="hero-eyebrow">BGR · AI Image Processing</div>
    <h1>Hapus background.<br>
        <span class="hero-accent">PNG transparan.</span>
    </h1>
    <p class="hero-sub">
        Unggah gambar dan biarkan AI memisahkan objek
        dari latar belakang. Hasil PNG transparan siap
        diunduh — diproses di memori, tidak disimpan.
    </p>
</section>
""", unsafe_allow_html=True)

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

uploaded_file = st.file_uploader(
    "Pilih gambar atau drag and drop di sini",
    type=["png", "jpg", "jpeg", "webp"],
    accept_multiple_files=False,
    key=f"uploader_{st.session_state.uploader_key}"
)

st.markdown("""
<div class="chips">
    <span class="chip">PNG · JPG · JPEG · WEBP</span>
    <span class="chip">Maks 20 MB</span>
    <span class="chip">Privasi terjaga</span>
</div>
""", unsafe_allow_html=True)

if uploaded_file is not None:

    new_image = Image.open(uploaded_file).convert("RGBA")

    if (
        st.session_state.original_image is None
        or st.session_state.get("upload_id") != uploaded_file.file_id
    ):

        st.session_state.original_image = new_image
        st.session_state.processed_image = None
        st.session_state.upload_id = uploaded_file.file_id

# ==========================================
# 8. PREVIEW GAMBAR
# ==========================================

if st.session_state.original_image is not None:

    original = st.session_state.original_image

    st.markdown(
        '<span class="anchor-target" id="preview"></span>'
        '<h2 class="section-title" style="margin-top:38px;">Preview</h2>',
        unsafe_allow_html=True
    )

    preview_slot = st.empty()

    def render_scanning():

        preview_slot.empty()

        with preview_slot.container():

            st.markdown(
                '<div class="preview-label">Memproses</div>',
                unsafe_allow_html=True
            )

            st.iframe(
                build_scanner_frame(original),
                height=preview_frame_height(original)
            )

    def render_preview():

        preview_slot.empty()

        with preview_slot.container():

            processed = st.session_state.processed_image

            if processed is None:

                st.markdown(
                    '<div class="preview-label">Gambar asli</div>',
                    unsafe_allow_html=True
                )

                st.image(
                    original,
                    width="stretch"
                )

                st.caption(
                    f"{original.width} × {original.height} px · "
                    "siap diproses"
                )

            else:

                st.markdown(
                    '<div class="preview-label">Sebelum / Sesudah</div>',
                    unsafe_allow_html=True
                )

                st.iframe(
                    build_compare_frame(original, processed),
                    height=preview_frame_height(processed)
                )

                st.caption(
                    f"{processed.width} × {processed.height} px · "
                    "PNG transparan · geser garis untuk membandingkan"
                )

    render_preview()

    # ======================================
    # 9. PROSES AI
    # ======================================

    st.divider()

    if st.button(
        "✦ Remove Background",
        type="primary",
        width="stretch"
    ):

        render_scanning()

        try:

            with st.spinner(
                "AI sedang memproses gambar..."
            ):

                prepared = resize_image(original)

                input_buffer = BytesIO()
                prepared.save(input_buffer, format="PNG")

                result_bytes = remove_background(
                    input_buffer.getvalue()
                )

                st.session_state.processed_image = Image.open(
                    BytesIO(result_bytes)
                )

            st.success(
                "Background berhasil dihapus!"
            )

            st.rerun()

        except Exception as error:

            st.error(
                f"Terjadi kesalahan: {error}"
            )

            render_preview()

    # ======================================
    # 10. DOWNLOAD HASIL
    # ======================================

    if st.session_state.processed_image is not None:

        result = st.session_state.processed_image

        buffer = BytesIO()

        result.save(buffer, format="PNG")

        download_col, reset_col = st.columns(
            [3, 1],
            gap="medium"
        )

        with download_col:

            st.download_button(
                label="↓ Download PNG",
                data=buffer.getvalue(),
                file_name="background_removed.png",
                mime="image/png",
                width="stretch"
            )

        with reset_col:

            if st.button(
                "↻ Mulai ulang",
                width="stretch"
            ):

                st.session_state.original_image = None
                st.session_state.processed_image = None
                st.session_state.upload_id = None
                st.session_state.uploader_key += 1

                st.rerun()

else:

    st.markdown(
        '<p class="note">Belum ada gambar — '
        "unggah file di atas untuk memulai.</p>",
        unsafe_allow_html=True
    )

# ==========================================
# 11. MARQUEE
# ==========================================

st.markdown("""
<div class="marquee" aria-hidden="true">
    <div class="marquee-track">
        <span>Hapus background
            <span class="dot">◆</span> PNG transparan
            <span class="dot">◆</span></span>
        <span>Hapus background
            <span class="dot">◆</span> PNG transparan
            <span class="dot">◆</span></span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 12. CARA KERJA
# ==========================================

st.markdown("""
<span class="anchor-target" id="cara-kerja"></span>
<h2 class="section-title">Cara kerja</h2>
<div class="steps">
    <div class="step">
        <div class="step-num">01 · UNGGAH</div>
        <div class="step-title">Unggah gambar</div>
        <div class="step-desc">
            PNG, JPG, JPEG, atau WEBP hingga 20 MB.
        </div>
    </div>
    <div class="step">
        <div class="step-num">02 · PROSES</div>
        <div class="step-title">AI memisahkan objek</div>
        <div class="step-desc">
            Model AI (U²-Net) menghapus latar belakang
            secara otomatis — tanpa seleksi manual.
        </div>
    </div>
    <div class="step">
        <div class="step-num">03 · UNDUH</div>
        <div class="step-title">Unduh PNG</div>
        <div class="step-desc">
            Hasil tersimpan sebagai PNG dengan
            latar transparan.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 13. PITA GELOMBANG
# ==========================================

st.markdown("""
<div class="wave-band" aria-hidden="true">
    <svg viewBox="0 0 1600 160" preserveAspectRatio="none"
        role="presentation" focusable="false">
        <path class="wave wave-back"
            d="M0 84 C 200 24 400 144 600 84
               S 1000 24 1200 84 S 1400 144 1600 84
               L 1600 160 L 0 160 Z"></path>
        <path class="wave wave-front"
            d="M0 104 C 200 44 400 164 600 104
               S 1000 44 1200 104 S 1400 164 1600 104
               L 1600 160 L 0 160 Z"></path>
    </svg>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 14. FAQ
# ==========================================

st.markdown("""
<span class="anchor-target" id="faq"></span>
<h2 class="section-title">Pertanyaan umum</h2>

<details class="faq">
    <summary>Format gambar apa yang didukung?</summary>
    <p>PNG, JPG, JPEG, dan WEBP dengan ukuran
    maksimal 20 MB per file.</p>
</details>

<details class="faq">
    <summary>Apakah gambar saya disimpan?</summary>
    <p>Tidak. Gambar diproses di memori selama sesi
    berlangsung dan tidak ditulis ke disk maupun
    database. Saat halaman dimuat ulang, gambar
    hilang.</p>
</details>

<details class="faq">
    <summary>Bagaimana AI menghapus background?</summary>
    <p>Model AI U²-Net (via rembg) memisahkan objek utama
    dari latar belakang secara otomatis, tanpa perlu
    seleksi manual.</p>
</details>

<details class="faq">
    <summary>Kenapa proses pertama lebih lama?</summary>
    <p>Model AI (~176 MB) diunduh sekali saat aplikasi
    pertama kali berjalan. Gambar yang sama juga
    di-cache, sehingga proses berikutnya lebih cepat.</p>
</details>

<details class="faq">
    <summary>Bagaimana dengan gambar beresolusi besar?</summary>
    <p>Gambar di atas 2048 px otomatis diperkecil
    sebelum diproses agar tetap cepat dan hemat
    memori.</p>
</details>
""", unsafe_allow_html=True)

# ==========================================
# 15. FOOTER
# ==========================================

st.markdown("""
<footer class="bgr-footer">
    <span><strong>BGR</strong> — Background Remover</span>
    <span>Powered by Python, Streamlit &amp; rembg</span>
</footer>
""", unsafe_allow_html=True)
