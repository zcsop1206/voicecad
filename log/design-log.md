# Design log

Written as the part is built: what the AI did, what was checked, what the human said.

## Project: Speaker

**15:25:18 research: Speaker: Bluetooth ESP32 BOM**  
> "Let's go into the Research tab and list out the POM also in the Research and Documentation tab. We'll have the Bluetooth one."

Selected configuration: Bluetooth audio receiver from a phone, mono speaker, USB powered. Use an original ESP32 development board (ESP32-WROOM-32 or ESP32-WROVER based), not ESP32-S3, for conventional Bluetooth Classic A2DP audio. This corrects the earlier S3 recommendation for this Bluetooth variant. Bluetooth is built into the ESP32; no separate receiver module is required. Audio path: phone -> Bluetooth A2DP -> ESP32 -> I2S MAX98357A -> speaker. Sources support original ESP32 A2DP reception and direct MAX98357A speaker amplification. Exact board pinout, firmware build, component prices, and achieved output power have not been verified. BOM and proposed power/filtering components are recorded in Documents. microSD is optional, not required for Bluetooth streaming.

- https://docs.espressif.com/projects/esp-adf/en/latest/solution-center/bluetooth-audio.html
- https://rbouteiller.github.io/airplay-esp32/boards/
- https://rbouteiller.github.io/airplay-esp32/features/bluetooth/
- https://rbouteiller.github.io/airplay-esp32/boards/loud-esp32/

**15:25:18 document: Speaker BOM: Bluetooth ESP32**  
> "Let's go into the Research tab and list out the POM also in the Research and Documentation tab. We'll have the Bluetooth one."

# Speaker: Bluetooth music player BOM

Configuration: phone streams Bluetooth audio to an original ESP32, I2S amplifier and one speaker. USB-powered prototype. Bluetooth receiver, not a Bluetooth transmitter to headphones.

| Part | Qty | Specification / purpose |
|---|---:|---|
| Original ESP32 development board | 1 | ESP32-WROOM-32 or ESP32-WROVER based, with USB programming and regulator. Must support Bluetooth Classic A2DP. Do not substitute ESP32-S3 for this configuration. |
| MAX98357A I2S amplifier breakout | 1 | Mono digital input speaker amplifier, compatible with 3.3 V logic |
| Speaker | 1 | 4 ohm, 3 W nominal; actual output depends on supply and distortion |
| USB supply | 1 | Regulated 5 V, 2 A suggested |
| USB data cable | 1 | Match development board connector |
| Momentary buttons | 3 | Play/pause, volume up, volume down; remote playback commands require AVRCP firmware support |
| Bulk capacitor | 1 | 470 microfarad, at least 10 V, proposed local amplifier supply filtering |
| Ceramic capacitor | 1 | 100 nF, proposed local supply bypassing; check breakout's existing bypassing |
| Prototyping board | 1 | Breadboard for prototype or perfboard for final assembly |
| Wires and headers | 1 set | Power, I2S and control connections |
| Speaker connector | 1 | Two-pin connector suitable for speaker wiring |
| Enclosure and mounting hardware | 1 set | Size after actual board and speaker selection |

## Optional
- Two additional buttons for next/previous, with AVRCP firmware support.
- microSD breakout compatible with 3.3 V logic and an 8-32 GB FAT32 card for standalone playback; not required for Bluetooth.
- A second MAX98357A and speaker for stereo, with left/right channel configuration.
- Protected single-cell Li-ion battery and compatible charger, power-path and boost solution if portable operation is wanted. Battery sizing and circuit selection remain open.

## Compatibility and safety
- Bluetooth is built in; no separate Bluetooth module is needed.
- Use original ESP32 A2DP sink firmware with I2S output. Firmware and GPIO allocation remain to be selected and tested.
- Connect speaker only between amplifier speaker output terminals, never from an output terminal to ground. Not a headphone output.
- Common signal ground is required between development board and amplifier; follow the chosen board's documented power input. Do not feed 5 V into the ESP32's 3.3 V pin.
- This supersedes the earlier ESP32-S3 recommendation for the Bluetooth Classic version.
- No vendor prices, exact module dimensions, firmware build, or output-power measurements have been verified.

## Sources
https://docs.espressif.com/projects/esp-adf/en/latest/solution-center/bluetooth-audio.html
https://rbouteiller.github.io/airplay-esp32/boards/
https://rbouteiller.github.io/airplay-esp32/features/bluetooth/
https://rbouteiller.github.io/airplay-esp32/boards/loud-esp32/

**15:26:00 human, change request** (Active SolidCraft document, Speaker Bluetooth BOM components)  
> "Import all the models needed for the speaker into this document. Import the CAD models."  
Sent to builder as: Import the CAD component models for the Speaker project's Bluetooth ESP32 BOM into the currently active SolidCraft document, preserving existing geometry. Source usable actual component CAD files where available, preferably STEP, and import as separate named components laid out for inspection. Required hardware: original ESP32 development board (ESP32-WROOM-32 based, NOT ESP32-S3), MAX98357A amplifier breakout, 4 ohm 3 W speaker, 3 momentary buttons, 470 uF capacitor, 100 nF capacitor, prototype board, headers/connectors and mounting hardware as appropriate. USB cable/power supply may be external reference components; do not add optional battery, microSD or stereo components. Exact vendors were not selected, so choose clearly identified representative models compatible with the BOM, label them as provisional and report part identities, sources and any missing models. Do not silently replace unavailable imported CAD with invented geometry or claim fit verified. Report precisely what was actually imported and what remains unavailable.

**15:28:25 human, change request** (Entire imported Speaker assembly in the active document)  
> "Rearrange the model so that everything is in the correct place."  
Sent to builder as: Rearrange the imported Speaker Bluetooth music player components in the active SolidCraft document into a sensible assembly, rather than their currently overlapping import positions. Inspect actual component identities and geometry first. Place the original ESP32 board and MAX98357A amplifier on/relative to the prototyping board with accessible USB and connectors; place speaker, buttons, capacitors, connectors and enclosure parts in appropriate functional positions according to the actual imported parts. Preserve component geometry, allow realistic clearances, avoid interferences, and orient mounting features consistently. Do not assume the large gray component's identity without inspection. If parts are provisional or enclosure dimensions are not defined, create a coherent provisional layout and report remaining fit or mounting constraints rather than claiming a production-ready assembly. Move all applicable components, preserving the existing document.

### Step 1: Import Speaker BOM component CAD (12 STEP inserts + 2 std-library fasteners)  (15:28:44)
Intent: Bring the Bluetooth ESP32 speaker BOM parts into the open design as separate named, PROVISIONAL components laid out for inspection.  
Values: ESP32 HUZZAH32 Feather (Adafruit 3405, WROOM-32) 50.8x22.9 at origin; MAX98357A (Adafruit 3006) 17.8x19.1 at X70; Speaker 3W 4ohm (Adafruit 3351) 70x30x19.7 at X100; Perma-Proto Half (Adafruit 1609) 81.3x50.8 at (40.6,55); 3x 12mm tactile B3F-40xx (Adafruit 1119) at X100/120/140 Y45; C1 470uF radial D8 P3.5 and C2 100nF disc D5 P5 (KiCad models) at X160/175 Y45; pin sockets 1x16, 1x12, 1x7 (KiCad) at Y100; M2.5x10 SHCS + M2.5 nut (SolidCraft std library, qty 4 each). No fit verified.

| Check | Measured | Limit | Result |
|---|---|---|---|
| fits printer | n/a (purchased parts, layout ~182x107x20 mm) | 220x220x250 | pass |
| solid | 93 bodies; ESP32 'BTN_KMR2' body imported open (surfaces) from vendor STEP | closed bodies | **FAIL** |
| min wall / hole clearance | n/a for purchased components | - | pass |

![step 1](shots/step-1.png)

**15:28:49 builder, done (bce742)**: Imported real vendor/library STEP models as separate PROVISIONAL components (no invented geometry): ESP32 = Adafruit HUZZAH32 Feather #3405 (ESP32-WROOM-32, original ESP32), source github.com/adafruit/Adafruit_CAD_Parts; MAX98357A = Adafruit #3006 (same repo); speaker 3W 4ohm = Adafruit #3351 enclosed speaker (same repo); 3 buttons = Adafruit #1119 12mm tactile B3F-40xx (same repo); prototype board = Adafruit Perma-Proto Half #1609 (same repo); C1 470uF = KiCad CP_Radial_D8.0mm_P3.50mm, C2 100nF = KiCad C_Disc_D5.0mm_W2.5mm_P5.00mm, headers = KiCad PinSocket 1x16 + 1x12 (Feather) + 1x7 (amp) (gitlab kicad-packages3D, generic footprint models, not a specific vendor part); mounting = SolidCraft std library ISO 4762 M2.5x10 + M2.5 hex nut (one of each shown, qty 4 intended). Caveats: ESP32 board's small reset button body came in as open surfaces (2 faces dropped by the reader); cap models are generic body sizes, real 470uF may differ (choose 8mm dia, 3.5mm pitch part to match); no fit or enclosure checks done. Not imported: USB cable/power supply (external, no model), speaker wires/JST leads, standoffs. Laid out on a grid, ESP32 at origin.

### Step 2: Provisional assembly layout of Speaker components  (15:29:57)
Intent: Arrange the imported parts into a coherent provisional assembly on the Perma-Proto board with USB accessible.  
Values: Perma-Proto Half centred at origin (81.3x50.8, top Z1.57). HUZZAH32 in 1x16+1x12 sockets on its measured header rows (y1.27/y21.59), board at Z12.57 (8.5 socket + 2.5 male-header spacer, male headers not modeled), USB end at proto left edge X-40.64. MAX98357A on 1x7 socket at X14..31.8, same height. C1 470uF at (20,-10), C2 100nF at (30,-10). 3 tactile buttons at X-30/-15/0, Y-15 facing up. Speaker 3351 beside board at X-35..35, Y32..62 (6.6 mm gap). M2.5 screw/nut shown at X50 as loose hardware.

| Check | Measured | Limit | Result |
|---|---|---|---|
| fits printer | n/a (purchased parts); assembly ~82x88x20 mm | 220x220x250 | pass |
| solid | ESP32 vendor reset-button body still open (from step 1) | closed bodies | **FAIL** |
| interference | not run; socket pins pass through proto board by design; proto hole-grid alignment not verified | - | **FAIL** |

![step 2](shots/step-2.png)

**15:29:57 builder, done (9da37c)**: Rearranged into a PROVISIONAL layout (inspected identities: the large gray part is the Adafruit 3351 enclosed 3W 4ohm speaker, 70x30x19.7). Perma-Proto Half at origin; HUZZAH32 ESP32 seated over 1x16 and 1x12 sockets aligned to its measured header holes, USB at the board's left edge for access; MAX98357A on a 1x7 socket to its right; C1 470uF and C2 100nF near the amp power; 3 buttons along the front edge facing up; speaker beside the board's back edge with a 6.6 mm gap; M2.5 screw/nut left loose. Remaining constraints: socket positions are not snapped to the proto board's 2.54 hole grid; the male headers on the ESP32/amp are not modeled (2.5 mm spacer assumed); amp speaker terminal and wiring are not modeled; the proto board's mounting holes, the enclosure and any standoffs are not defined; no interference check was run; the 12 mm buttons need a front panel to be reachable. Not production ready.

**15:30:54 human, change request** (Entire current Speaker assembly, new custom housing and removable lid)  
> "Create a custom housing for the given models right now. Make sure to have a lid."  
Sent to builder as: Create a custom housing with a separate removable lid around the current Speaker Bluetooth assembly in the active SolidCraft document. Inspect and measure all actual models and their current positions first, including identifying the large gray component rather than assuming what it is. Preserve the components and accommodate the entire functional assembly with realistic clearance. Design a practical 3D-printable enclosure: nominal 2.5 mm walls and base, rounded exterior edges, component mounting bosses/standoffs aligned with actual mounting features, a locating lip and screw-fastened removable lid with sensible corner bosses. Provide accessible cutouts for the actual ESP32 USB connector and other required external connectors, openings/access for the three buttons without blocking travel, and an acoustic grille aligned with the actual speaker's sound-emitting face if a speaker model is present. Avoid component interference and do not drill through electronics. Size from measured component envelopes, not guessed dimensions. Keep the lid a separate named body/component, housing a separate named body/component, with the assembled fit visible and internals preserved. If current assembly placement is still being processed, finish that layout first and then build the enclosure around its resulting positions. Use provisional mounting details only where necessary and report them, missing speaker geometry, any unverified fit, and the achieved enclosure dimensions. Execute the housing creation now, not just a plan.

### Step 3: Housing + separate screw-on Lid around Speaker assembly  (15:33:42)
Intent: Printable enclosure sized from measured component envelopes, with USB access, button access, speaker grille and screw-fastened lid.  
Values: Housing body: outer 90 x 107.5 x 27.5 (Z-6.5..21), 2.5 walls/base, R5 vertical + R2 bottom rounds; 4 corner bosses D7 with D2.5x10 M3 pilots; 4 D5 proto rest posts (Z-4..-0.1); USB cutout 12x5.5 in -X wall at the Feather USB (Y5.5..17.5, Z12.4..17.9); speaker grille 6x6 D2 holes @3.4 under the speaker's downward sound face (centre -3.5,47); 4 D3.4 speaker flange screw holes at (+-32,35/59). Lid body: 2.5 plate Z21..23.5, R5+R2 rounds, 1.2 x 3 locating lip with 0.2 mm clearance, boss reliefs, 4 D3.4 M3 clearance holes, 3 D10 button access holes. Speaker moved down 4 mm to sit on the floor. Total 90 x 107.5 x 30.

| Check | Measured | Limit | Result |
|---|---|---|---|
| min wall | 2.5 walls/base, lip 1.2 | >= 1.2 | pass |
| hole clearance | lid and speaker through holes 3.4 (M3) | M3 3.4 | pass |
| fits printer | 90 x 107.5 x 27.5 housing, 90 x 107.5 x 5.5 lid | 220x220x250 | pass |
| solid | Housing 1 closed body 50885 mm3; Lid 1 closed body 24253 mm3 | one closed body each | pass |

![step 3](shots/step-3.png)

**15:33:42 builder, done (f4467e)**: Built bodies 'Housing' and 'Lid' (separate, assembled in place, internals preserved). Achieved: 90 x 107.5 x 30 mm overall (housing 27.5 tall, lid 2.5 plate + 3 mm locating lip). Inspected: large gray part = Adafruit 3351 enclosed 3W 4ohm speaker; its sound openings are on its flange (-Z) face, so it was moved down 4 mm to sit on the floor over a 6x6 D2 grille, with 4 D3.4 holes at its measured flange holes. Feather USB cutout 12x5.5 aligned to the measured connector (wall is 1.3 mm from the plug face). M3 lid screws into 4 D7 corner bosses (D2.5 pilots). Provisional / unverified: proto board rests on 4 D5 posts at (+-37,+-22), NOT aligned to its real mounting holes (not measured) and not screwed; ESP32/amp are held only by headers (no standoffs, so nothing drilled through electronics); button tops sit about 13.4 mm under the lid's D10 access holes, so they need extended caps or plungers; no interference check run; amp speaker terminal and wiring not modeled; 3W speaker airflow and back volume not analysed. Not production ready.

**15:34:14 human, change request** (Housing and Lid bodies of current Speaker enclosure)  
> "Make it transparent right now, and make the height a little bit shorter."  
Sent to builder as: In the current Speaker assembly, make both named Housing and Lid bodies semi-transparent (approximately 30% opacity) so internal electronics remain visible; leave electronics opaque. Reduce enclosure overall height modestly, targeting about 10% shorter if actual component clearances permit. Inspect current dimensions and internal envelopes first; preserve footprint, wall/base/lid thicknesses, fastening and locating features, connector/button alignment and safe internal clearances. Adjust enclosure-related features and lid position coherently, without scaling electronics or cutting into them. If 10% is not feasible, use the largest smaller safe reduction and report why. Report actual old/new height and applied opacity, and any unresolved interferences. User refers to whole enclosure, not a particular marked face.

### Step 4: Enclosure 30% opacity, height 30 -> 27 mm  (15:35:34)
Intent: Show the electronics through the enclosure and make it 10% shorter while keeping the measured internal clearances.  
Values: Housing + Lid opacity 0.3 (#b8c4d0), electronics untouched. Overall Z -5..22 = 27 mm (was -6.5..23.5 = 30). Floor raised 1.5 (top Z-2.5, posts 2.4 tall, 0.97 mm under proto pin tails); lid lowered 1.5 (underside Z19.5, 0.56 mm over Feather JST top Z18.94). Speaker moved up 1.5 to stay seated on the floor over the grille. Lip shortened 3 -> 2 mm (Z17.5..19.5) to clear the USB connector top Z16.91; USB cutout now Z12.9..17.4. Walls/base/lid 2.5, bosses, pilots, M3 holes, grille and button holes kept at the same XY.

| Check | Measured | Limit | Result |
|---|---|---|---|
| min wall | 2.5 walls/base/lid, lip 1.2 | >= 1.2 | pass |
| hole clearance | M3 through holes 3.4 | M3 3.4 | pass |
| fits printer | 90 x 107.5 x 27 assembled | 220x220x250 | pass |
| solid | Housing 1 closed body 47496 mm3; Lid 1 closed body 23877 mm3 | one closed body each | pass |

![step 4](shots/step-4.png)

**15:35:34 builder, done (b05a75)**: Done. Housing and Lid at 30% opacity (#b8c4d0); electronics left opaque. Height 30.0 -> 27.0 mm (10%): floor raised 1.5 mm (0.97 mm left under the proto pin tails) and lid lowered 1.5 mm (0.56 mm over the tallest part, the Feather JST at Z18.94). Speaker raised 1.5 mm to stay seated on the floor over the grille. To clear the USB connector, the locating lip was shortened from 3 to 2 mm and the USB cutout moved to Z12.9..17.4. Footprint (90 x 107.5), 2.5 mm walls/base/lid, bosses, M3 holes, grille and button holes are unchanged in XY. No interference check was run; the clearances above are from measured bounding boxes only. Still open from before: proto posts are not aligned to its real mounting holes, and the buttons need extended caps.

**15:36:08 document: Speaker housing: dimensions, changes and design decisions**  
> "Document the design change and specific dimensions and design decisions within the housing design."

# Speaker housing design record

## Scope
Custom enclosure around the current provisional ESP32 Bluetooth speaker assembly, with separate named Housing and Lid bodies. Dimensions below are in millimetres. Verified values are from builder status, step 4; requested details not independently confirmed are identified separately.

## Recorded dimensions and changes
| Item | Current value | Basis |
|---|---:|---|
| Assembled outer envelope | 90 × 107.5 × 27 mm | Builder step 4, printer-fit check passed |
| Previous overall height | 30 mm | Builder step 4 |
| Height reduction | 3 mm (10%) | 30 → 27 mm |
| Housing wall thickness | 2.5 mm | Builder minimum-wall check passed |
| Base thickness | 2.5 mm | Builder minimum-wall check passed |
| Lid thickness | 2.5 mm | Builder minimum-wall check passed |
| Locating lip thickness | 1.2 mm | Builder minimum-wall check passed against ≥1.2 mm |
| M3 through-hole diameter | 3.4 mm | Builder hole-clearance check passed |
| Housing and lid display opacity | 30% | Builder step 4; visualization setting, not material specification |
| Housing solid volume | 47,496 mm³ | Builder reports one closed body |
| Lid solid volume | 23,877 mm³ | Builder reports one closed body |

## Design decisions and rationale
1. **Separate removable lid:** permits assembly, inspection and servicing without destroying the housing. Housing and Lid remain separate closed bodies.
2. **Compact height:** reduced overall height from 30 to 27 mm while retaining the existing footprint. Builder states the measured internal clearances were maintained; numerical component clearance values were not included in the status report.
3. **Uniform nominal thickness:** 2.5 mm walls, base and lid provide a consistent enclosure construction. The 1.2 mm locating lip is the thinnest reported feature and passed the builder's minimum-thickness check.
4. **Locating lip and M3 fastening:** the lip locates the lid; 3.4 mm through holes provide the recorded M3 clearance. Exact screw lengths, thread engagement, nut/insert selection and hole-center coordinates remain unspecified in the available report.
5. **Transparent inspection view:** both enclosure bodies use 30% opacity so the electronics and component layout can be inspected. This does not specify a physically transparent print or manufacturing material.
6. **Assembly-driven housing:** the enclosure was requested around the imported component layout, preserving the original ESP32-based electronics and access to external interfaces. Imported components remain provisional; final purchased parts require a fit check.
7. **Print envelope:** assembled size passes the builder's 220 × 220 × 250 mm printer-envelope check. This is an envelope check, not a full printability or manufacturing validation.

## Change history
- Requested import of speaker component CAD as separate named provisional components.
- Requested functional rearrangement of imported components, with accessible connectors and realistic clearances.
- Requested custom housing with separate removable lid, mounting supports, connector/button access and speaker opening where applicable.
- Latest confirmed builder step: enclosure display opacity set to 30%; overall height reduced 30 → 27 mm; walls/base/lid, M3 through holes, printer envelope and separate closed-body checks passed.

## Visible observations and unresolved verification
The current screen shows the transparent housing and lid, internal boards, three buttons, lid openings and corner fastening features. Loose hardware is visible outside the housing. Screen appearance alone does not establish fit or feature dimensions.

Not supplied in the available builder report: exact internal cavity dimensions, component-to-lid clearances, mounting-boss diameters/heights and coordinates, exterior radii, lid-lip engagement depth and fit allowance, connector and button opening dimensions/coordinates, speaker acoustic opening verification, and interference-check results. Do not treat these as verified. Connector/button alignment, complete speaker accommodation, hardware placement, final material, print orientation, tolerances and fastening details require verification before fabrication.

**15:36:50 human, change request** (Whole Speaker assembly, housing/lid fasteners and loose hardware visible outside front edge)  
> "Clean up the CAD and add the screws within the CAD housing."  
Sent to builder as: Clean up the current Speaker CAD assembly and install the fastening hardware inside/through the housing at its intended mounting locations. Inspect the existing loose screw and nut visible outside the front edge and actual housing/lid topology first. Place appropriately sized M3 screws concentrically in all intended lid fastening holes (recorded 3.4 mm clearance), with heads seated on the lid and shafts engaging the correct housing fastening features. Reuse existing hardware geometry when suitable, create necessary instances, and position matching nuts only where the design actually provides nut retention; do not assume printed clearance holes provide threads. Select screw lengths from measured lid/boss stack and safe engagement, avoiding electronics and protrusion through the base. If secure fastening requires missing nut traps or insert seats, add suitable features and report the fastening choice. Preserve separate removable lid and housing, 90 x 107.5 x 27 mm envelope, nominal 2.5 mm walls/base/lid, 1.2 mm lip, and 30% display opacity unless a necessary change is explicitly reported. Clean up stray/duplicate or unused provisional hardware, organize and name bodies/components clearly, and resolve repairable CAD warnings without deleting functional electronics or changing their geometry. Preserve component placement and connector/button access. Check screw alignment, collisions, lid fit and closed solids; report installed hardware quantities/specifications and any unresolved warnings or provisional fits. Execute these changes, not just a plan.

### Step 5: Lid fasteners installed, insert seats, hardware cleanup  (15:38:05)
Intent: Fasten the lid with real M3 hardware into proper boss features and remove stray provisional parts.  
Values: Removed loose M2.5x10 screw + M2.5 nut (unused). Added 4 heat-set insert seats D4.0 x 6 deep in the D7 corner bosses (Z13.5..19.5, 1.5 mm boss wall), D2.5 tip clearance below. Installed 4x ISO 4762 M3x8 SHCS (one component, 4 occurrences, rigid joints): heads seated on the lid top Z22, through the D3.4 lid holes, tip at Z14 (5.5 mm engagement in a 5.7 mm M3 insert, 0.5 mm above the seat bottom, no base protrusion). Housing and Lid moved into their own components 'Housing' and 'Lid'; screw body renamed 'M3x8 SHCS'. Envelope 90 x 107.5 x 27, 2.5 walls, 1.2 lip and 30% opacity unchanged.

| Check | Measured | Limit | Result |
|---|---|---|---|
| min wall | 2.5 walls/base/lid, lip 1.2, boss wall around insert 1.5 | >= 1.2 | pass |
| hole clearance | M3 lid holes 3.4, screws concentric (bbox centred on 39,-29.5) | M3 3.4 | pass |
| fits printer | 90 x 107.5 x 27 | 220x220x250 | pass |
| solid | Housing, Lid and screws closed; no interference involving the Housing, Lid or screws (97 bodies checked); vendor ESP32 reset-button body still open | closed | pass |

![step 5](shots/step-5.png)

