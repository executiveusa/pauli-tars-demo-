# HANDOFF: Next Model — BARS Hendrix 3D Backdrop Switcher & Ecosystem Lock

> **Status:** Ready for build. Image generation + Hendrix Style lock + BARS intro hero + MAGI-2 adapter are complete and committed. **Your job is to build the 3D-integrated Backdrop Switcher on `/agent` (`static/index.html`)** and optionally generate more Hendrix scenes if Bambu asks.

---

## 0. Token-Saving & Governance Boot Sequence (RUN FIRST)

Before reading large files or running noisy shell commands:
1. **Activate RTK (Rust Token Killer) + jCodeMunch** (`~/.agents/skills/token-economizer-stack/SKILL.md`):
   - Prefix git/test/grep/build commands with `rtk` where available (`rtk git status`, `rtk git diff`) to cut stdout token overhead.
   - Use `jcodemunch` MCP (`route` / symbol lookup) instead of dumping whole files (`server.py` is ~3,000 lines, `static/index.html` is ~1,500 lines).
2. **Activate Vibe Engineering** (`C:\Users\execu\.gemini\antigravity\scratch\vibe-engineering`):
   - Read `AGENTS.md` → `SOUL.md` → `ICMR.yaml` (smallest relevant stage only).
3. **Activate Hendrix Style Lock**:
   - Read `C:\Users\execu\.gemini\config\skills\hendrix-style\SKILL.md` (canonical repo copy: `vibe-engineering/skills/hendrix-style/SKILL.md`).
   - **Non-negotiable character rule:** BARS is **4 tall articulated brushed gunmetal-steel monolith slabs** with vertical recessed `B A R S` on slab 3, glowing `#ffb000` amber LED on slab 2, and chunky matte-black studio headphones on top. **NEVER humanoid.**

---

## 1. Repos to Lock Into & Scan

| Repo | Local Path | GitHub | Role |
|---|---|---|---|
| **BARS App (PRIMARY TARGET)** | `C:\Users\execu\.gemini\antigravity\scratch\pauli-tars-demo-` | `executiveusa/pauli-tars-demo-` | 3D BARS + fleet control tower (`/agent`), Hendrix watercolor intro (`/`), `tools_magi2.py` |
| **Vibe Engineering** | `C:\Users\execu\.gemini\antigravity\scratch\vibe-engineering` | `executiveusa/vibe-engineering` | `SOUL.md`, `ICMR.yaml`, `skills/hendrix-style/SKILL.md` (pushed on `feat/cartapress-menu-design-skill`, commit `5a1276c`) |
| **Trail Mixx × BARS** | `C:\Users\execu\.gemini\antigravity\scratch\trail-mixx-source-code` | `executiveusa/trail-mixx-source-code` | Local FxSound DJ player (`http://127.0.0.1:8080/bars`, 18 MP3s + ChatGPT Dots Bridge) |
| **Cascadia Landing** | `C:\Users\execu\.gemini\antigravity\scratch\cascadia-seattle-landing` | `executiveusa/cascadia-seattle-landing` | Live at `https://cascadia-seattle-landing.vercel.app` — **KEEP SEPARATE from BARS** |
| **Cascadia Watcher** | `C:\Users\execu\.gemini\antigravity\scratch\cascadia-watcher` | `executiveusa/cascadia-watcher` | Auto-PR reviewer (4/4 tests passing; awaits `gh auth refresh -h github.com -s workflow` to push workflows) |
| **Master Architecture** | `C:\Users\execu\.gemini\antigravity\scratch\cascadia-master-architecture` | Local master map | Octopus architecture (`index.html`, `ARCHITECT_HANDOFF_PROMPT.md`) |

---

## 2. Staged Hendrix Watercolor Assets (Ready to Wire)

All 7 Hendrix-style 16:9 watercolor-and-ink scenes are already saved inside `pauli-tars-demo-/static/`:

| ID | Label | File Path | Type |
|---|---|---|---|
| `seward-park` | Seward Park | `/static/backdrops/hendrix_01_seward_park.jpg` | BARS on cedar bench overlooking Lake Washington & Mt. Rainier |
| `lumen-dj` | Lumen Field DJ | `/static/backdrops/hendrix_02_lumen_field_dj.jpg` | BARS DJing above Seahawks vs. Broncos at Lumen Field |
| `broadway-jimi` | Jimi on Broadway | `/static/backdrops/hendrix_03_hendrix_broadway.jpg` | BARS leaning against brick wall jamming with Jimi Hendrix statue |
| `mount-rainier` | Mount Rainier | `/static/backdrops/hendrix_04_mount_rainier.jpg` | Pure 3D stage backdrop (no robot — best default behind live 3D BARS) |
| `pike-place` | Pike Place | `/static/backdrops/hendrix_05_pike_place.jpg` | Pure 3D stage backdrop (golden hour Elliott Bay waterfront) |
| `puget-ferry` | Puget Ferry | `/static/backdrops/hendrix_06_puget_ferry.jpg` | Pure 3D stage backdrop (green-and-white ferry + Seattle skyline) |
| `space-needle` | Space Needle | `/static/bars-space-needle-watercolor.jpg` | Intro hero art (BARS perched on Space Needle) |

---

## 3. Build Spec: 3D-Integrated Backdrop Switcher (`/agent` = `static/index.html`)

### Goal
On the second page (`/agent`, `static/index.html` — the control tower where 3D BARS and the fleet robots live), allow Bambu to switch the backdrop behind the live 3D robots so the watercolor Washington scenes pop in seamlessly behind the 3D scene and make the robots feel genuinely three-dimensional on both **mobile** and **desktop**.

### Technical Notes (Already Verified in `static/index.html`)
- `static/index.html` around **L715** already initializes Three.js with `alpha: true` (`new THREE.WebGLRenderer({canvas:cv, alpha:true, antialias:true})`).
- Around **L720**, `scene.fog = new THREE.Fog(0x11141a, 9, 28)` and `#stars` dark background canvas are active.

### Exact Implementation Requirements
1. **Backdrop Stage Layer:**
   - Add a fixed/absolute full-bleed backdrop layer behind `#stars` and `#bars3d` with smooth crossfade (`opacity` transition ~400ms, GPU-composited `transform: translate3d(...) scale(1.06)`).
   - Support modes: `studio` (original dark space), plus the 6 Washington scenes in `static/backdrops/` (`mount-rainier`, `pike-place`, `puget-ferry`, `seward-park`, `lumen-dj`, `broadway-jimi`) and `space-needle`.
2. **Make 3D Robots Pop Over Watercolor:**
   - When a Hendrix watercolor backdrop is active:
     - Disable or soften `scene.fog` (`scene.fog = null`) so the robots don't wash out into dark gray fog.
     - Dim or hide `#stars` (`opacity: 0.08` or `0`) and add a subtle bottom vignette + soft radial contact shadow under the 3D robot stage so BARS looks grounded in 3D space rather than pasted on top.
     - Slightly warm the Three.js key/hemisphere light to match Hendrix golden-hour daylight (`#fff4e0` key + cool slate fill) while restoring original lighting in `studio` mode.
3. **Subtle 3D Depth / Parallax:**
   - Tie subtle background pan (`±12px` max via `transform: translate3d(...)`) to pointer movement on desktop and gentle drift/camera orbit on mobile (`prefers-reduced-motion: reduce` disables parallax).
4. **Mobile + Desktop Switcher UI:**
   - Clean, non-blocking compact backdrop pill/drawer (thumbnail chips + label) that works cleanly at `390×844` (mobile, touch-friendly, safe-area-inset aware) and `1440×900` (desktop).
   - Persist selection in `localStorage` (`bars_backdrop_id`).
   - Expose `window.setBarsBackdrop(id)` so voice commands (OpenSky / Dots / Trail Mixx) can switch backdrops hands-free.
5. **Preserve Existing Features:**
   - Do **not** break `/frontdoor` (`/`), the 1-button transition (`Enter BARS →`), or existing fleet/controls on `/agent`.

---

## 4. Verification Checklist (Before Calling Done)

- Local Windows preview: `http://127.0.0.1:4730/agent` (daemon proxies `/api/trailmixx/*` to `http://127.0.0.1:8080`). Note: `server.py` imports Linux `fcntl` for production `.212`, so use the Python HTTP shim locally on Windows.
- Test in browser at **Desktop (`1440×900`)** and **Mobile (`390×844`)**:
  - Switch through all 6 Hendrix backdrops + Studio Dark.
  - Confirm zero console errors, zero 404s, zero horizontal overflow, and crisp 3D robot contrast over every watercolor scene.
- Run Vibe Engineering `stop-slop` + `mobile-first-site-proof` checks.

---

## 5. Hard Guardrails

- **Never** print, echo, log, or commit secrets (`SANDBASE_API_KEY` and `FAL_KEY` are already stored in Windows User env; `tools_magi2.py` stays dry-run unless `--apply` is explicitly passed).
- **Never** modify `cascadia-seattle-landing` (keep Cascadia separate from BARS).
- **Never** touch production `.209` / `.212` or `pi` (`:5433`) without explicit user approval.
