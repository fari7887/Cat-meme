# Research Wave 2: Lighting Design & Color Science

## THREE-POINT LIGHTING (verified)
Sources: FilmmakingCentral, JMLTechStudios, MartechZone, Evelize, ExportLab.

- **Key light**: ~45° off camera axis, ~45° above eye line, aimed down. Creates Rembrandt triangle on shadow cheek.
- **Fill light**: opposite side of key, near camera axis, eye level. Soft & dim (25–50% of key). Reflector/bounce often replaces powered fill. Fill must ALWAYS be weaker than key or face flattens + dual catchlights (amateur tell).
- **Back/rim/kicker**: behind subject, opposite key, raised, aimed at hair/shoulders. 50–100% of key. Flag off lens to prevent flare/bloom.
- **Key-to-fill ratio** (stops difference):
  - 1:1 flat / 0 stops (beauty, corporate)
  - 2:1 gentle / 1 stop (interviews, talking heads)
  - 4:1 defined / 2 stops (documentary, drama)
  - 8:1 dramatic / 3 stops (thrillers, night)
  - 16:1+ noir / 4+ stops (silhouettes)
- **Hard vs soft**: small source = hard (crisp shadows, texture, harsh). Large/closer/diffused source = soft (wraps, flatters).
- Inverse square law: doubling distance = quarter intensity = -2 stops. Moving fill back is easiest ratio change.
- **Consistency rule**: one color temperature per shot; set white balance to match. Mixed temps = skin tone split (unfixable in post).
- Practical order: frame first → key alone → fill to ratio → back last (flagged) → check catchlights, nose shadow, background separation on a real monitor.

## COLOR SCIENCE / GRADING (verified)
Sources: DJordanMedia, PresetCurator, Leumos, Pacinghouse, DFI Rentals.

- **Teal-and-orange** is the dominant Hollywood complementary scheme (peaked ~2007-2012). Mechanism (Adobe, corroborated): skin sits in orange band on vectorscope ~11 o'clock; teal is its complement, so pushing shadows/background toward teal separates subject.
- Named by Todd Miro, "Teal and Orange – Hollywood, Please Stop the Madness" (2010).
- **Skin tone line**: narrow hue band center→~11 o'clock on vectorscope; melanin changes saturation/luminance not hue. Target reference.
- **Film look building blocks**: lift blacks off zero (shadows ~3-8% not pure black), shadow color bias (slight cool/teal), hold saturation in highlights (prevent neon), S-curve contrast, grain/halation last.
- **Workflow**: normalize (CST/input LUT for log) → balance/expose (black/white/mid-gray, white balance) → split tone (Lift→teal, Gain→orange, keep mid neutral) → Hue vs Hue (greens→teal, yellows→orange) → protect face (qualify skin, pull back to skin line) → Hue vs Sat (desaturate created blues) → contrast/roll-off LAST.
- **LUT discipline**: never apply creative LUT before exposure/white-balance correction. Use at 60-80% intensity. Generic "cinematic" LUTs on unmatched camera profiles shift unpredictably.
- **Alternative to teal/orange** (distinctive option): analogous palette (amber→magenta or green→cyan), separate with LUMINANCE/DEPTH not hue; backlight + negative fill lift face off wall without color wheel.

## IMPLICATION FOR OUR SYSTEM
- Use a 3-light rig as a parametric lighting model: key{angle, height, intensity, colorTemp, softness}, fill{...ratio}, back{...}.
- Implement ratio as a number (e.g., 4:1) → derive fill intensity.
- Color grade as a post pass: lift/gamma/gain wheels + hue-vs-hue + skin protection + S-curve + grain. Keep skin vector protected.
- Define a system "signature palette" per visual language (not default teal/orange cliché).
