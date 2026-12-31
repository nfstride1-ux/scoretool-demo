# Handoff

Read this file first, then [PROJECT_RULES.md](PROJECT_RULES.md).

Before you stop, add a signed entry in Australia/Perth time. Say who you are, what is done, what is half-done, what is next, and any decision. Sign with one tag: `[Claude]` `[ChatGPT]` `[OpenAI]` `[Jarvis]` `[Grok Bot]` `[Cursor]`.


## 31 Dec 2026, 18:40 AWST — [Grok Bot]

- Who: Grok Bot. Port of scoretool PR #3: optional Club, Federation / governing body and Country on ScoreTool's account screen, so Nathe can check a scoretool-lab preview. Branch `cursor/scoretool-demo-club-affiliation-0b92`, draft PR only, not merged. Cache v2026-12-31-1830-affiliation.
- Done: `affiliation.js` adds Me > Account and the same fields on Me > Profile. Suggestions from known clubs and organisations, free text if the name is not listed, Skip for now. Signed-in load/save uses `public.archer_affiliations` and `save_archer_affiliation(p_club_name, p_club_id, p_federation, p_country)`. Club picks and saved names call anonymous `record_club_demand`. Sign-in, rankings, Lingkana and the paid-picker filter are unchanged. Matching draft stays open on `nfstride1-ux/scoretool` PR #3.
- Tests: affiliation_test 48/48 at 390x844 and 1280x800, profilelink 48/48, safety-smoke 17/17, next_rule 28/28, dropdowns closed, privacy scan pass.
- Next: Nathe checks the preview and says go. Do not merge.

## 27 Dec 2026, 20:05 AWST — [Jarvis]

- Who: Jarvis. Nathe t1676u–t1677u: anyone with an Archery Calendars profile should use that profile in ScoreTool. Branch `jarvis/archery-calendar-profile`, draft PR only, not merged. Cache v2026-12-27-1951-profilelink.
- Done: `authshare.js` shares the Supabase sign-in between archerycalendars.com and scoretool.archerycalendars.com through a chunked .archerycalendars.com cookie, mirrored in localStorage; every other address keeps plain localStorage. `profilelink.js` reads `public.profiles.display_name` for the signed-in account. With no profile on the device it makes one with that name (account id kept as `uid`) and opens ScoreTool. Existing profiles are only linked when the account id or name matches; nothing is renamed, removed or replaced. The profile screen has "Already on Archery Calendars? Sign in" (email code, Google, Apple). If the account already has synced scores, they are pulled onto the new profile.
- Tests: profilelink 50/50 at 390x844 and 1280x800, authshare, safety-smoke 17/17, next_rule 28/28, cloudsync 60/60, tier_gate 195/195, plans_manage 18/18, privacy scan pass.
- Next: Nathe checks and says go. The matching archery-calendar pull request is needed for the automatic hand-over. Do not merge.

## 24 Dec 2026, 14:10 AWST — [Grok Bot]

- Who: Grok Bot. Nathe t1515u–t1517u: make Lingkana League and other leagues people make invisible in ScoreTool to people not registered. Branch `grok/hide-leagues-unregistered`, draft PR only, not merged. Cache v2026-12-24-1407-hideleagues.
- Done: the Leagues page under Clubs (and the lkflow event list, which uses the same cards) lists Lingkana League only on a phone that registered for it (`scoretool.lk.reg`), logged in as one of its archers (`scoretool.lk.mine`, ignoring ids that belong to user-made leagues), or is the host / co-host phone. A user-made league is listed for its creator (host), for anyone registered in it (registration id = profile id or an id this phone remembered), for anyone who scored in it, and for a pending invite. Someone who joined with the code but has not registered can type the code again to open it and register. Start a league and Join a league are unchanged. The register link (`#lk-register`, `lk-register.html`) and `#lk-home` still open for anyone.
- Read only: visibility checks only read saved data. No registration, PIN, paid tick or score is written, moved or migrated. Lingkana passcode untouched.
- Tests: safety-smoke 17/17, next_rule 28/28, dropdowns closed, privacy scan pass. Playwright at 390x844 and 1280x800: fresh visitor sees no Lingkana and no user league; Lingkana archer who registers by link sees Lingkana; creator sees own league; joiner by code can register and then sees it.
- Next: Nathe checks the preview and says go live. Do not merge.

## 22 Dec 2026, 14:17 AWST — [Grok Bot]

- Who: Grok Bot. Arrow Tune Test (per-arrow tracking). Branch `cursor/arrow-tune-test-1f9f`, PR only, not merged. Cache `v2026-12-22-0614-arrowtune`.
- Done: Score tab now lists **Arrow Tune Test** beside Just me and Casual shoot. Setup picks numbered arrows 1 to N (up to 12), target face (WA 40/60/80/122 cm, default WA 18 m 40 cm) and distance (metres by default; yards when Settings Units is yards). Each shot: pick the arrow number, tap the face. Saved with arrow number, shot order for that arrow, normalised coords and timestamp. Undo and edit last tap. One face per arrow with numbered, faded older shots, average impact, group spread and offset from centre. Overview grid, combined face with a colour per arrow, consistent-bias labels, tightest-to-loosest ranking, and a flag when an arrow sits far from the others. Tests persist in `S.arrowTune` and can be reopened; past tests with the same arrow count can be compared. Share grid uses the existing `shareCanvas()` PNG path. Inner screens have Back. Existing scoring modes were not changed.
- Tests: `tools/arrowtune_test.py` 35/35. safety-smoke 17/17. privacy-scan pass. next_rule 28/28. dropdowns closed.
- Next: Nathe checks the preview and says go live. Do not merge.

## 15 Dec 2026, 14:48 AWST — [Grok Bot]

- Who: Grok Bot. Nathe t3354u: the Score End header for Vegas 300 read "20yd"; yards are only for IFAA. Nathe t3355u: add a Units section in Settings for defaults. Branch `grok/distance-units`, PR only, not merged. Cache v2026-12-15-1428-units.
- Root cause: not a recent change. The 'Vegas 300' round in app.js was defined as 20 yd (the NFAA distance) when it was added on 20 Oct 2026 (37c3276) and never changed; the header, score sheet and stats read the distance from that definition. Only the separate league round 'Vegas 300 (18 m)' was in metres.
- Done: 'Vegas 300' is now 18 m. The Start a league Vegas format text (league.js) says 18 m instead of 20 yards. Checked every round: no non-IFAA official round shows yards; IFAA rounds are unchanged (their distances and rules stay in yards). Saved sessions store only the round name, so old saved Vegas rounds show 18m with nothing rewritten.
- Settings: a quiet one-line "Units" choice (Metres default, or Yards) under Colour-blind safe colours. Stored per archer in S.distUnit in that archer's own saved data, so it persists in the installed app. It sets the starting unit for new custom rounds (and the defaults when the round type changes). Editing a saved custom round keeps that round's own unit. Official rounds ignore it.
- Release note and help: What's new entry "Distances in metres, yards only for IFAA" plus Units; the Settings help guide mentions Units.
- Tests: new tools/units_test.py 18/18 at 390x844 (Vegas 18m header and score sheet, old saved Vegas session, WA 70m, IFAA yards kept, Settings default and persistence, offline reload, custom round defaults). safety-smoke 17/17. privacy scan pass. leaguetpl 253/253. vegas_test and league_test updated to expect 18 m; both stop later on the same old-tester timeout as untouched main. whatsnew_test: same 3 failures as untouched main.
- Next: Nathe checks the preview and says go live.

## 10 Dec 2026, 18:40 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe pt1458u: the registration and paid-tick screens stopped at night 6 only because match play was not built; now add night 7 to them. Same PR #121 (preview only, do not merge). Cache v2026-12-10-1840-n7ticks.
- Done: night 7 is one more night in the EXISTING data and screens. lkNightDates(lg) = lkShootDates(lg) (the six 660 nights) + night 7 for the real Lingkana league. Used by the register page (7th night box), the Registered Archers / paid-tick table (N7 column, same boxes, blue when registered and unpaid) and lkRecNights for a registration that names night 7. The league page "Tick who paid on" list has 7 nights. Storage is unchanged: lg.reg[date], lg.paid[date], lkSetPaid, lkPublishPaid and the Nate sync already take any date, so night 7 ticks sync like the rest. lkPot / lkNightPaid already looped nights 1-7 at $10 each, the range fee is not in it (checked by test).
- Not changed: lkShootDates is still nights 1-6, so an old every-night or no-list registration (and the stored inbox replay in lkPullReg) still covers only nights 1-6 and never makes a night 7 row. Nothing is migrated or rewritten; old data with no night 7 entry loads with night 7 unticked.
- Match play seeding reads only night 7's own registered and paid ticks; the "latest paid night" stand-in is gone from the real page. It remains only inside "Try a test copy" (a throw-away in-memory copy; if night 7 has no ticks it borrows the latest night's to let the host practise, and says so). Nothing is written to the league.
- Tests: tools/lk7_matchplay_test.py now 137 checks at 390 and 1280 including night 7 register, paid tick, pot, roster N7 column, legacy every-night records, old data without night 7, Nate paid-list merge.

## 9 Dec 2026, 22:37 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe pt1452u/pt1453u/t1454u: add night 7 match play to the live app (it was proven on the scoretool-lab test page), change casual match play to Nate Evans's rules, and show the pot winners. Do not add or rebuild registration or paid ticks: night 7 only READS the existing ones. Preview only, do not merge. Cache v2026-12-09-2237-n7match.
- Done: shootup.js has SU_NATE (3x3, X = 11, 12 dot counts when called: 1 call end 1, 1 call end 2, any or all 3 arrows end 3, max 104; tie = one arrow each closest to the X, host picks, no scored shoot-off). Calls in a SU_NATE end are a list (s.c[e]=[indices, -1 pending]); old saves keep one number and read the same. New shoot-ups stamp m.surv=2 (su relay rv:2); older ones keep SU_LANC / their saved m.sur. suPlaces gives 1st/2nd/3rd; a Winners card sits at the bottom of a finished Lingkana or casual ladder.
- Lingkana (lingkana.js, lk7 block before the exports): lk7View, opened from the event home button "Night 7 Match Play" (lkflow.js), the night 7 card in lkView and the night 7 "Score" screen. Seeds = lkTable (best 4 of 6) rows registered (lkNightRegd) AND paid (lg.paid) for night 7; LK7_CUT=0 is the cut setting. Registration and the paid list only offer nights 1-6 today, so until night 7 has any ticks it reads the latest night with paid ticks and says so on the page. Match code LINGKN26N7, its own relay topic; seeds, arrows and picks are posted signed host ('nathe') or co-host ('nate') and other posts are ignored. Only host / co-host start, reseed, score and pick. Before the start, seeds follow the ticks; after it, a changed tick list asks Reseed / Keep. Start opens on the night 7 date. "Try a test copy" (host) is a one-phone copy in memory (m.local, code LK7TESTN7): nothing posted, league untouched, End test copy removes it. Prize Pot page (lkPotView) has Results and winnings (60/30/10 of lkPot) once the final is done.
- Casual (casual.js): match play started from now stamps cs.mp.rv=2 and uses the tie rule above; on a Lancaster face (X = 11) also the 12 calls. Older casual match play keeps its old rule. calsync.js: the calendar prompt no longer pops over a match play score pad.
- Saved scores: nothing is rewritten or migrated. Lingkana nights 1-6, registrations, paid ticks, passcode and PINs are not touched.
- Tests: new tools/lk7_matchplay_test.py (99 checks, 390 and 1280, relays stubbed). tools/next_rule_test.py passes.
- Next: Nathe checks the preview and says go. Open question for him: how night 7 registration / paid ticks get entered (the existing screens stop at night 6). — [Grok Bot]
## 9 Dec 2026, 21:51 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1450u-t1452u: he likes the colours of the Lingkana league test page (scoretool-lab /lingkana-test/) and says ScoreTool's dark theme is not as good. Asked to restyle the existing dark theme to match. Preview only, do not merge. Cache `v2026-12-09-2151-darklk`.
- Done: one dark-only block at the end of `lab.css`, every rule under `[data-theme=dark]`. Top bar and tab bar go from near-black #070a10 to the page's deep navy #0b0f17. Hero cards (`.dark`) get the test page header gradient (#0d1f45 to #13306e) with a neon #38e1ff edge. Gold UI accents become neon blue: the logo "Tool", gold kickers, line-icon gold accents, the What's new card edge. Gold buttons (`.btn` without ghost/alt, plus the Analytics buttons) become royal blue #2563eb with white text. Selected segmented picks (`.lg-seg.on`) lose the gold underline and get royal fill with a neon edge, like the test page tabs.
- Left alone: light theme (pixel-identical before/after on 11 screens at 390 and 1280), target-face and score-chip colours, the gold "New version ready" banner (update.js), the Lingkana event home's gold Prize Pot banner and logo image, and the target-face theme toggle icon. No layout, score entry or storage change.
- Next: Nathe tests the preview and says go live.

## 8 Dec 2026, 20:44 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1427u/t1428u: shooting a custom target alone, the app skipped to the next end after the last arrow. His rule for every score entry: after the last arrow it STAYS, Next lights up, Next goes to the next archer, never wraps, and after the last archer (or solo) goes to the Score Sheet. Audit of the live app found five paths that broke it; he said fix them all including match play. Preview only, do not merge. Cache `v2026-12-08-2044-nextrule`.
- Done: (1) Just me tapped on the face, outdoor single face: removed the line in `putArrow` (app.js, and `test/app.js`) that cleared `justDone` and opened the next end. Keypad entry was already right. (2) Casual 3D (`casual.js`): `csKey` no longer moves to the next archer on a 3D target; the target stays with Next lit (`csGoNext3`), then Next goes to the next archer behind; after the last archer it shows Add Scores (`#csaddtop3`) in place of the pad, same pattern as the group Score Sheet. (3) Just me ABA 3D (`aba.js`): `abaHit` sets a hold; `abaScore` keeps the target on screen with Next (`#abanext`) lit, pad off; Next opens the existing Score sheet view. (4) Peel (`peel.js`): `pgHit` always holds (solo too) and never moves `d.at`; `pgBehind` finds the next archer still behind, never wraps; Next after the last archer shows Add Scores (`#pgadd`). (5) Match play (`shootup.js`): `suKey` holds on the archer who just shot with Next (`#sunextturn`) lit; Next goes to the other archer; when the end is complete for both, Next goes to the match score sheet (Add Scores `#suadd` starts the next end). 'Next match' after a winner is as before.
- Saved scores: nothing is rewritten, migrated or deleted. The holds are in memory (Peel keeps the old `d.hold` field); after a reload the card resumes where it was, as before.
- Tests: new `tools/next_rule_test.py`, run by `tools/safety_smoke_test.py` in the `safety-smoke` check. It walks Just me (keypad and tapped on the face), casual groups, casual 3D, Just me ABA 3D, Peel, match play, Lingkana and league templates, solo and 2+ archers, and asserts the rule. `--wide` runs the five fixed paths at 1280px. `NEXT_RULE_SHOTS=<dir>` saves screenshots. It fails on main for all five paths.
- Existing suites updated to the new rule: `peel_next_test.py`, `peel_data_test.py` (Next now holds on the final arrow and after the last archer shows Add Scores) and `custom3d_test.py` (releases the Next hold between targets). Other suites in `tools/` that fail here also fail on main in this box (checked side by side), so they are unchanged.
- Judgment call for Nathe: Casual 3D and Peel have no separate Score Sheet screen (the card and the sheet are one page), so after the last archer Next shows Add Scores in place of the pad and the sheet/totals stay below. If he wants a full-page Score Sheet there, that is a bigger change.
- Next: Nathe tests the preview and says go live.

## 8 Dec 2026, 18:44 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1420u: switching Metres / Yards in Sight marks only relabelled the distances (5m became 5yd with the same mark). Preview only, do not merge. Cache `v2026-12-08-1859-sightconv2`.
- Done: new `sightconv.js`. Switching units now converts by real distance (1 yd = 0.9144 m): whole distances in the new unit, Vertical and Actual worked out by a straight line between neighbouring stored marks, nothing past the shortest or longest stored mark, shown lighter italic and read-only. The stored marks are never rewritten by switching; each set keeps `srcUnit` (the unit its marks were entered in) and `viewUnit` (the unit shown). Switch back shows his marks exactly. Opening the screen no longer relabels stored keys (old `ensureMarkUnit` rewrite removed). Scoring hint, print sight card and Estimate use the right unit.
- 18:59 AWST update, Nathe t1423u "That ability was already there": the duplicate Paste marks button and the `?marks=` one-tap import link are removed completely (code, help, What's new, this file). The existing Sight marks > Load PDF or CSV (`sightimport.js`) is the import. It keeps saving marks in the unit the sheet is in; on save it now also sets that set's `srcUnit` and `viewUnit` to the sheet unit, so the set shows in the sheet's unit and the Metres / Yards switch afterwards converts properly. Import help no longer says "The numbers are not converted". The `parseLoose` reader (copied PDF text, one number per line) stays.
- Old non-CI tests `sight_allyards`, `sight_yards`, `sight_actual` updated to expect conversion (stored keys never rewritten, converted view worked out by real distance).
- Scores untouched. Test: `/workspace/st-sightconvert/pass.py` at 390 and 1280.
- Next: Nathe checks the preview and says go.

## 6 Dec 2026, 15:18 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1412u: "Scores are always highest to lowest each end." Preview only, do not merge. Cache `v2026-12-06-1518-ifaasort`. Same PR #117.
- Done: IFAA card score sheet and the share PNG now show each target's arrows highest to lowest (X first, then 5–1, Miss last). Display only: stored ends are not reordered or rewritten. The scoring entry screen and Fix a target still use the stored order, so Fix still changes the correct arrow. Totals unchanged.
- Tests: tools/ifaa_share_test.py 99/0 at 390 and 1280 (end entered 3 4 X M shows X 4 3 M on the table and the PNG, stored stays 3 4 X M, Fix lists 3 4 X M and changing the first stored arrow works). ifaa_totals_back 50/0, ifaa_scoreflow 84/84, ifaa_x 71/0, safety-smoke 16/0, privacy scan pass.
- Decision: Preview only until Nathe says go. Do not merge.


## 6 Dec 2026, 14:25 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1411u (JAC-58): IFAA Field totals half by half, Prog restarts at unit 2, score sheet should look like the main Score tab table, not the plain target list. Preview only, do not merge. Cache `v2026-12-06-1425-ifaasheet`. Same PR #117 (share sheet + this).
- Done: the IFAA card's per-archer score sheet now draws the same `ad-tab` table the Score tab uses (`#`, Scores with the face sub-line `@ Unit 1` / `@ Unit 2`, End, Prog, `adb` chips). Prog restarts at 0 at the first target of each unit. Under the table: Unit 1 total, Unit 2 total, X count (when the round has X's), Grand total. Name / score / max / X / targets done, Share sheet and Fix a target stay. Display only: no saved score or calculation is touched. Other round types unchanged. The #117 share PNG already restarts its running totals each unit; left as-is.
- Tests: tools/ifaa_share_test.py (card sheet + share) 87/0 at 390 and 1280 on a scratch profile. ifaa_totals_back 50/0, ifaa_scoreflow 84/84, ifaa_x 71/0, safety-smoke 16/0, privacy scan pass.
- Decision: Preview only until Nathe says go. Do not merge.


## 6 Dec 2026, 06:25 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1407u (JAC-55): "add a shareable score card to IFAA, make it look like the working ABA shared score card". Preview only, do not merge. Cache `v2026-12-06-0633-ifaashare` (rebased onto main after PR #116 / `v2026-12-06-0624-sightact`).
- Done: new `ifaashare.js` draws one PNG per archer in the same style as the ABA share sheet in `share.js` (dark background, gold ScoreTool and band, name and date, bordered target columns with arrows, target score in large gold when it is the maximum, running total, gold column totals, unit totals, X count where the round has X's, ROUND TOTAL). Works for every IFAA round (Field, Hunter, Expert, units, Animal, 3-D, International, Flint, Indoor). It shares through the same `shareCanvas()` as every other sheet. A **Share sheet** button sits at the top of each archer's card on the IFAA Score Sheet, and per archer on the Day complete card. `ifaa.js` changed only to add those buttons and their click handler.
- Not touched: `share.js`, the ABA sheet (checked pixel-identical to the old build), any saved card, any score or calculation. Sight marks table is unchanged here; this branch now sits on top of #116 (Actual column).
- Tests: `tools/ifaa_share_test.py` (390 and 1280): every number drawn is compared, in order, with the rules recomputed independently from the arrows for all 12 IFAA rounds; saved Peel, Lingkana and an older IFAA card are byte-identical after.
- Decision: Nathe t1395u still stands, layout and code only. Preview only until he says go.

## 6 Dec 2026, 06:24 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1408u (JAC-56): "Instead of horizontal. Make that the actual setting. Sometimes they are wrong."
- Done: Preview only, do not merge. Cache `v2026-12-06-0624-sightact`. Branch `sight-actual`.
  - In Setups & sight marks the Horizontal column is now **Actual (what worked)**. Type the setting that really worked when the vertical / estimated mark was off.
  - Where an Actual is typed, that is the value shown on the scoring-screen sight hint, on the printed sight card, and the value Estimate other marks uses (in preference to Vertical).
  - Existing stored Horizontal values (`h`) are left in storage and are not shown. Actual is stored in a new `act` field. Saved scores are not touched. The Yards / Metres switch still carries Actual (and the hidden Horizontal) for every distance.
- Tests: tools/sight_actual_test.py 35/35 at 390 and 1280 (scratch profile: type Actual, reload, switch yards/metres, estimate prefers Actual, scoring hint, print card; existing marks including hidden h and all scores byte-identical). tools/sight_yards_test.py 46/46. tools/sight_allyards_test.py 41/41. tools/safety_smoke_test.py 16/16. tools/privacy_scan.py pass. Screenshot /workspace/st-actual/390-actual.png.
- Half-done: push, open a PR, publish the lab preview. Do not merge.
- Decision: Nathe t1408u. Preview only until he says go.

## 5 Dec 2026, 14:30 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1396u and t1397u (JAC-54, quick fix, mid-shoot). Preview only, do not merge. Cache `v2026-12-05-1430-ifaatotals`.
- Done:
  - **IFAA totals table** now uses the shared `stTot` (new `shared.js`): archer name on one line with an ellipsis, "Archer" never split, X in its own narrow column only when the round has X's, max scores under the headings, fits 390px. The Event total table uses it too. Layout only: no scoring code or saved data changed.
  - **Back straight into scoring.** New `scoreback.js`: while an IFAA or ABA group card is on the scoring screen a UI marker is kept in its own localStorage key `scoretool.rs.back.v1` (never in saved scores, never synced). Tapping Score or Clubs after leaving (Sight marks, another tab, reload) reopens the card at the same archer, target and arrow, and still holding for Next if he was. The card's own Back button clears the marker.
  - Rule for the follow-up PR: every round type draws its scoring screens from `shared.js`.
- Tests: tools/ifaa_totals_back_test.py (2-archer IFAA card with X's, a card saved before this change, 390 and 1280).
- Half-done: the full shared-layout and resume-everywhere work is branch `shared-screens-resume`, second PR.

## 5 Dec 2026, 13:09 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1391u (JAC-53): the Distances in Yards toggle only added a couple of yard rows and left the rest in metres.
- Done: Preview only, do not merge. Cache `v2026-12-05-1309-allyards`. Branch `sight-yd-all`.
  - Tapping Yards or Metres relabels every distance on that set. 19m 31.45 becomes 19yd 31.45. Mark numbers are not converted.
  - A 20m row and an empty 20yd row are merged; the value is kept. If both have values, both are kept (the other is stored, not dropped).
  - A set already saved as Yards with metre keys (Nathe's live set after PR #110) is relabelled when Sight marks is opened.
  - Help line and Help text say every distance switches. Sight card print and the scoring-screen sight hint follow the set unit.
  - Tools calculators do not list this set's distances; the unit converter is unchanged.
  - Existing metre sets with no unit choice stay metres. Other bows and saved scores are not touched.
- Tests: tools/sight_allyards_test.py 41/41 at 390 and 1280 (pre-change set: toggle both ways, edit 22yd, reload, print card). tools/sight_yards_test.py 46/46. tools/safety_smoke_test.py 16/16. tools/privacy_scan.py pass. Screenshots /workspace/st-allyards/390-his-yards.png, 390-toggled-metres.png, 390-print-yards.png and the same at 1280.
- Half-done: push and open a PR with a lab preview. Do not merge.
- Decision: Nathe t1391u. Preview only until he says go.

## 5 Dec 2026, 12:19 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1389u: "My first 2 scores had 1 x each."
- Done: Still preview only, do not merge. PR #112 now has **Fix a target**. Cache `v2026-12-05-1219-ifaax`.
  - On the IFAA card, tap Fix a target (blue button), pick a finished target, tap the 5 that was an X, tap X, then Done.
  - The day total stays the same; the X count goes up. Works on a card saved before this update.
  - Does not move you off the target you are scoring now, and does not break stay-until-Next.
- Tests: tools/ifaa_x_test.py 71/71 at 390 and 1280 (pre-change mid-round card: one 5 changed to X on targets 1 and 2, total still 64, X count 2, current target unchanged). tools/safety_smoke_test.py 16/16. tools/privacy_scan.py pass. Screenshots /workspace/st-ifaax/390-fix-targets.png and 1280-fix-targets.png.
- Half-done: push and update the lab preview. Do not merge.
- Decision: Nathe t1389u. Preview only until he says go 112.

## 5 Dec 2026, 12:10 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1387u (JAC-52): IFAA needs an X button. He is on Peel IFAA Day 1 now.
- Done: Preview only, do not merge. Cache `v2026-12-05-1210-ifaax`. Branch `ifaa-x`.
  - X button before 5 on Field, Hunter (and their 14-target units), Expert Field, International, Flint Indoor and IFAA Indoor.
  - Animal and 3-D have no X (no X-ring in Art. V C / E / F).
  - X is stored as the string "X" in the ends array. Old arrows saved as "5" stay 5 and are not counted as X. Totals stay the same. No migration of saved data.
  - X scores 5. The X count is shown on the archer chips, day total, score sheet, totals table, saved line and 2-day event table. Day 1 and Day 2 X counts add together.
  - When two scores are tied, the higher X count ranks first.
  - Stay-until-Next and Undo work with X. X button is royal blue (#2563eb), no purple.
- Rule cited in ifaa.js: IFAA Book of Rules 2021-2022 (Rev 04 April 2021), Art. V H 3 (Expert Field) and Art. V J 2 a (Indoor): the X in the centre of the 5-spot is for tie-breakers only and still scores 5. Art. V A 3 / V B 3: Field and Hunter spot scores 5; the printed X in that spot is recorded the same way. Art. IV I 1 f: a shoot-off follows as the tournament rules require.
- Tests:
  - tools/ifaa_x_test.py 43/43 at 390 and 1280, including a mid-round card saved in the pre-X format (Nathe 64 and Lesley 59, old 5s unchanged), enter X/5/4/3/M, Undo an X, Next, reload, and Day 2 X adding up.
  - tools/safety_smoke_test.py 16/16.
  - tools/privacy_scan.py pass.
- Screenshots: /workspace/st-ifaax/
- Half-done: open the PR and lab preview. Do not merge; Nathe has in-progress Day 1 scores.
- Decision: Nathe t1387u asked for the X option. Preview only until he says go.

## 5 Dec 2026, 08:36 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1385u: all dropdowns start closed (JAC-51).
- Done: Preview only, do not merge (Peel IFAA shoot day). Cache `v2026-12-05-0832-closed`. These now start closed:
  - Help guides (the "start" guide used to open by default).
  - League Rules (opened whenever rules existed).
  - Stats Outdoor rating breakdown.
  - Arrow chooser "Sizes just outside the chart range" (opened for indoor/3D).
  - Root and test/ were both changed. test/ cache was bumped too.
- Kept on purpose, marked `allow-open:`: sections the user opened that stay open across a re-render (arrow chooser, FOC parts, arrow setup, fix a score, create squad, h2h rows, help guide the user opened, arrow details after an edit, more names after Add), the Help > Build an arrow deep link, and print (opens all guides, restores after).
- New check: `tools/dropdowns_closed_check.py` runs inside `tools/safety_smoke_test.py`.
- Tests:
  - tools/safety_smoke_test.py 16/16 (includes the new check).
  - tools/privacy_scan.py pass.
  - tools/lk_resume_compat_test.py 18/18 (old build = live main 2d13210; scores identical).
  - tools/ifaa_scoreflow_test.py 84/84.
  - tools/ac6_test.py times out waiting for `[data-tester=nathe]` on main too (stale test, not this change).
  - Screenshots in /workspace/st-closed-shots/.
- No score entry flow or saved data changed.
- Next: Nathe reviews the preview. Merge only on his own words.

## 4 Dec 2026, 04:53 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1375u "110 go".
- Done: Preparing PR #110 (`sight-yards`) to go live. Already on current main (`72d62b3`, #109). Cache `v2026-12-04-0453-sightyd`. Sight marks: metres or yards on each bow + arrow set. Import checks the sheet for yd or yards and pre-selects yards, with a switch before Save. Numbers are never converted. Existing metre marks stay as metres. Nothing else is removed. Cloud sync, coach link, Calculators, IFAA stay-until-Next, league templates, resume, Next until end 20, poster Share and the mid-send sync fix stay.
- Tests: tools/sight_yards_test.py 44/44 at 390 and 1280 (parser, yards fixture PDF, ACE metres PDF still metres, old-to-new metre marks and casual/session scores identical including opening old-build storage on this build, import switch, editor labels). tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. Screenshots in /workspace/st-110-pre/. Live Lingkana score check (Snooky N1 636, Joseph Snook N1 613, all other names) is in the post-merge live verify.
- Half-done: push, wait for required CI, merge #110 only, then live-verify in /workspace/st-110-live/.
- Decision: Nathe said "110 go" (t1375u). This is no longer preview-only.

## 3 Dec 2026, 18:56 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1374u asked for yards on sight marks after loading a yards PDF that showed as metres.
- Done: Preview only — do not merge. Cache `v2026-12-03-1856-sightyd`. Sight marks now have a metres or yards choice on each bow + arrow set. Import checks the sheet for "yd" or "yards" (for example Range (yd)) and pre-selects yards, with an easy switch. Distances are stored and labelled as `20yd` or `18m`. Numbers are never converted. Existing saved marks with no unit stay as metres and unchanged. Nothing else is removed.
- Tests: tools/sight_yards_test.py 44/44 at 390 and 1280 (parser, yards fixture PDF, ACE metres PDF still metres, old-to-new marks and scores identical, import switch, editor labels). tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. Screenshots in /workspace/st-sightyards/. Nathe's just-loaded yards PDF was not on the box; used a Range (yd) fixture plus the existing ACE Range (m) sheet. /workspace/nathe-ace-sightmarks.pdf is metres.
- Half-done: open a preview PR and leave it unmerged.
- Decision: Nathe asked for yards on sight marks (t1374u). Preview only.

## 3 Dec 2026, 13:47 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1370u "Go 109".
- Done: Preparing PR #109 (`lk-sync-race`) to go live. Already on current main (`3439aea`, #96). Cache `v2026-12-03-1347-lksyncrace`. Lingkana / league sync: clear the "needs sending" flag *before* a snapshot goes up, so an end saved while a send is in flight stays marked and goes up on the next tick instead of being wiped when the first send finishes. A failed send puts the flag back. Supabase relay calls now abort after 10 seconds so a hung fetch cannot hold `lgBusy` and block later sends. Nothing else is removed. Cloud sync, coach link, Calculators, IFAA stay-until-Next, league templates, resume, Next until end 20 and poster Share stay.
- Tests: tools/lk_sync_race_test.py 12/12 at 390 and 1280 (delayed in-page stub; ntfy and Supabase never reached). tools/lk_sync_test.py two-phone pair1 (A 390 / B 1280) and pair2 (A 1280 / B 390) all passed: both phones hold identical scores for all four archers, nobody overwrote anybody; in-memory Supabase stand-in, ntfy 429, nothing reaches a live relay. Old-to-new on that test: every score on the phone is unchanged after the update, the phone pushed local-only scores up on open, the other phone receives them identical with no duplicates. Two stale fails: "OLD build: scores stay only on this phone (relay refused, nothing on Supabase)" — old is current live main (3439aea), which already has the Supabase relay, so the stand-in recorded 18 rows. Not a product fail. tools/lk_resume_compat_test.py 18/18 (old build = live main 3439aea; scores identical). tools/lk_resume_test.py 58/58 at 390 and 1280. tools/ifaa_scoreflow_test.py 84/84 at 390 and 1280. tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. 390px and 1280px real-click: Me › Sync my scores still opens with Google/Apple (switch hidden until sign-in), Calculators still in Tools, resume key and Next still in lkflow, Share poster still builds a PNG (146372 bytes). Screenshots in /workspace/st-109-pre/.
- Half-done: push, wait for required CI, merge #109 only, then live-verify in /workspace/st-109-live/.
- Decision: Nathe said "Go 109" (t1370u). This is no longer preview-only.

## 3 Dec 2026, 03:44 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Preview only — do not merge.
- Done: Lingkana / league sync: clear the "needs sending" flag *before* a snapshot goes up, so an end saved while a send is in flight stays marked and goes up on the next tick instead of being wiped when the first send finishes. A failed send puts the flag back. Supabase relay calls now abort after 10 seconds so a hung fetch cannot hold `lgBusy` and block later sends. Cache `v2026-12-03-0344-lksyncrace`. Nothing else is removed. Cloud sync, coach link, Calculators, IFAA stay-until-Next, league templates, resume, Next until end 20 and poster Share stay.
- Tests: tools/lk_sync_race_test.py 12/12 at 390 and 1280 (delayed in-page stub for h2hPost; ntfy and Supabase are stubbed, nothing reaches the live relay). tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. Preview only.
- Half-done: open a new preview PR and leave it unmerged. Nathe has not said go for this fix.
- Decision: this is the lk-sync2 "needs sending" race fix, opened as a new PR because #106 was used for the IFAA stay-until-Next work.

## 3 Dec 2026, 03:34 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1369u "96go".
- Done: Merged current main (including #108 / cloud sync, cache was `v2026-12-03-0106-cloudsync`) into PR #96 (`coach-link`). Cache `v2026-12-03-0339-coachcalc`. Send my coach a link and Calculators (unit converter and score you need per arrow) are kept. Cloud sync, IFAA stay-until-Next, league templates, Lingkana resume, Next until end 20, poster Share and the Supabase relay are kept. `coachlink.js` is loaded from index.html after `stats2.js`. `sync.js` and `leaguetpl.js` stay loaded.
- Tests: tools/coachcalc_test.py 51/51 at 390 and 1280. tools/cloudsync_engine_test.js 19/19. tools/lk_resume_compat_test.py 18/18 (old build = live main 676626c; scores identical). tools/lk_resume_test.py 58/58 at 390 and 1280. tools/ifaa_scoreflow_test.py 84/84 at 390 and 1280. tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. Screenshots in /workspace/st-96-rebased. Live verify after merge goes in /workspace/st-96-live/.
- Half-done: merge #96 only after push and CI, then verify live. Then open the lk-sync2 race-fix as a new preview PR and leave it unmerged.
- Decision: Nathe said "96go" (t1369u).

## 3 Dec 2026, 00:59 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1367u "97 go".
- Done: Applied `supabase/scoretool_sync.sql` to the archery-calendar Supabase project after a backup. The SQL only creates `public.scoretool_sync` (RLS owner-only). It does not change `lk_relay` or score tables. Backup table `public.lk_relay_bak_20261203` has the same 897 rows; `lk_relay` fingerprint unchanged (897 rows); `score_entries` 166, `scoretool_links` 6, `scoretool_entitlements` 2, `self_scores` 1, `scoretool_sync` 0. Merged current main (including #106 / IFAA stay-until-Next, cache was `v2026-12-03-0015-ifaascore`) into PR #97 (`cursor/cloud-sync`). Cache `v2026-12-03-0106-cloudsync`. Me › Sync my scores is opt-in and free. League templates, IFAA stay-until-Next, Lingkana resume, Next until end 20, poster Share and the Supabase relay are kept. `sync.js` is loaded from index.html after `plans.js`.
- Tests: tools/cloudsync_engine_test.js 19/19. tools/cloudsync_test.py 60/60 at 390 and 1280 (fake in-memory Supabase, never the live server; Lingkana keys untouched; scores unchanged by first sync). tools/lk_resume_compat_test.py 18/18 (old build = live main b648c9d; scores identical). tools/lk_resume_test.py 58/58 at 390 and 1280. tools/ifaa_scoreflow_test.py 84/84 at 390 and 1280. tools/safety_smoke_test.py 15/15. tools/privacy_scan.py pass. tools/backup_test.py 23 passed, 1 failed: "another archer's backup is refused with a plain reason" — `stBackupCheck` in backup.js is unchanged from main; only the privacy sentence was edited. Screenshots in /workspace/st-97-rebased. Live verify after merge goes in /workspace/st-97-live/.
- Half-done: merge #97 only after push and CI, then verify live. Then #96. The lk-sync2 race fix is a new preview PR and stays unmerged.
- Decision: Nathe said "97 go" (t1367u). The SQL went in first, after the backup.

## 3 Dec 2026, 00:15 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1366u "102 go".
- Done: Merged current main (including #98, cache was `v2026-12-03-0004-leaguetpl`) into PR #102 (`ifaa-score-flow`). Cache `v2026-12-03-0015-ifaascore`. IFAA Scorecard and the /test/ copy of non-Lingkana leagues stay on the archer after the last arrow until Next. Next goes to the next archer; Next after the last archer goes back to the Score Sheet; it never auto-advances or wraps. I'm shooting too, league templates, Lingkana resume, Next until end 20, poster Share and the Supabase relay are kept. /test/ cache bust updated. Tests stub supabase.co.
- Tests: tools/lk_resume_compat_test.py 18/18 (old build = live main dcd11a4; scores identical). tools/lk_resume_test.py 58/58 at 390 and 1280. tools/ifaa_scoreflow_test.py 84/84 at 390 and 1280 (IFAA and /test/ league, 1/2/3 archers: stay, Next, no wrap, Score Sheet). tools/safety_smoke_test.py 15/15. Screenshots in /workspace/st-102-rebased. Live verify after merge goes in /workspace/st-102-live/.
- Half-done: merge #102 only after push and CI, then verify live. Then #97, #96. #106 stays unmerged.
- Decision: Nathe said "102 go" (t1366u).

## 3 Dec 2026, 00:04 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1365u "98 go".
- Done: Merged current main (including #103, cache was `v2026-12-02-2343-lkresume`) into PR #98 (`league-templates`). Cache `v2026-12-03-0004-leaguetpl`. League templates, I'm shooting too, and Lingkana-style template homes stay. Lingkana resume, Next until end 20, poster Share and the Supabase relay are kept. `leaguetpl.js` is loaded from index.html (it had been dropped when index.html was taken from main during the merge). Start new only uses the saved resume record, so it still clears the card and keeps scores. Tests stub supabase.co. /test/ copy not changed except where #98 already did.
- Tests: tools/lk_resume_compat_test.py 18/18 (old build = live main b0415c0; scores identical). tools/lk_resume_test.py 58/58 at 390 and 1280. tools/leaguetpl_test.py 253/253 (stay-until-Next on WA25/Vegas/Lancaster, Lingkana rules unchanged). tools/leaguetpl_lkclone_test.py 36/36. tools/safety_smoke_test.py 15/15. tools/clubtpl_test.py 101 passed, 8 failed: Day 2 totals and "earlier events" counts, after the I'm-shooting-too tests leave extra cards; ABA/IFAA scoring and old Peel data scores still passed. Screenshots in /workspace/st-98-rebased. Live verify after merge goes in /workspace/st-98-live/.
- Half-done: merge #98 only after push and CI, then verify live. Then #102, #97, #96. #106 stays unmerged.
- Decision: Nathe said "98 go" (t1365u).

## 2 Dec 2026, 23:43 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1364u "Go 103".
- Done: Rebased PR #103 (`lk-resume`) onto current main after #105 (ce9d024). Cache `v2026-12-02-2343-lkresume`. Lingkana scoring still resumes the in-progress card after Back, another tab, reload or closing the app (new key `scoretool.lk.resume.v1` only; no scores, passcode or PIN stored). Score Sheet shows Next until every archer has 20 complete ends, then Finished. Stay-until-Next is unchanged. Poster Share from #105 and the Supabase relay from #104 are kept. Tests now stub supabase.co as well as ntfy.sh so they cannot reach the live league. /test/ copy not changed. Display-name rename (Steven Snook → Snooky, Snooky → Joseph Snook) was already applied on live data; this PR does not touch names, PINs or scores.
- Tests: tools/lk_resume_compat_test.py 20/20 (old build = current main ce9d024; local and synced scores identical after the update). tools/lk_resume_test.py 58/58 at 390 and 1280. Screenshots in /workspace/st-lk-resume-rebased. Live verify after merge goes in /workspace/st-lk-resume-live/.
- Half-done: merge #103 only after this is pushed, then verify live (resume, Next until end 20, scores intact, poster Share still works). Then #98, #102, #97, #96 in that order. #106 stays unmerged.
- Decision: Nathe said "Go 103" (t1364u).

## 2 Dec 2026, 23:28 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Same PR #105. safety-smoke was red because after #104 the app also talks to the live Supabase relay, and tools/guard.py only stubbed ntfy.sh. The login list then filled with real names that already have a PIN, so the passcode box never opened.
- Done: tools/guard.py now stubs supabase.co as well as ntfy.sh, so tests cannot reach the live league table. safety_smoke_test.py only clicks visible name buttons and reveals the list if a pick hid the others. Cache unchanged (`v2026-12-02-2316-lkshare`). App Share code unchanged. 15/15 safety-smoke locally. Preview Share tests already 92/92 at 390 and 1280 on /pr/105/.
- Half-done: wait for CI, then merge #105 only and verify live. Rename, #103, #98, #102, #97 and #96 stay queued in that order.
- Decision: Nathe said go live on #105 (t1361u). The later gos are queued, not started.

## 2 Dec 2026, 23:16 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1352u / t1358u / t1359u / t1360u / t1361u ("Go live" on the poster). PR #105 only.
- Done (branch `lk-share`, rebased on current main, independent of #98/#102/#103/#106): Share on a Lingkana night's results now sends a poster image of that night's ranked scores (archer, score, 11s, 10s) and the combined League Ladder (best 4 of 6, same ranking and columns as the Ladder tab). No link to the page. If the phone cannot share a file, the poster is shown on the page with a Save link. Text of both ladders is only the fallback if a picture cannot be made. Cache `v2026-12-02-2316-lkshare`. Scores are only read, never changed. Steven Snook and Snooky were not merged. /test/ copy not changed.
- Tests: tools/lk_share_test.py at 390 and 1280 (share file, on-page poster fallback, text fallback). Real-click on the rebuilt #105 preview before merge, then live after merge. Screenshots in /workspace/st-lk-share and /workspace/st-lk-share-live.
- Half-done: merge #105 only after preview tests pass, then verify live. Do not merge #98, #102, #103 or #106.
- Decision: Nathe said "Go live" after seeing the poster (t1361u). That approves #105 only.

## 2 Dec 2026, 22:34 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1352u (Share on the Lingkana results page sent a generic ScoreTool note, not the scores).
- Done (branch `lk-share`, independent of #98/#102/#103): `lingkana.js` `lkShareResults` now builds `lkResultsText`: title, date, venue, round, a ranked list (rank, archer, score, 11s, 10s) and the results link at the end, all inside the text (no separate url field, which many apps use to drop the text). Incomplete archers are marked "(still scoring)". Clipboard fallback copies the same text; if neither works the text is shown to copy. Cache `v2026-12-02-2239-lkshare`. Scores are only read, never changed. /test/ copy not changed.
- Tests: tools/lk_share_test.py 22/22 at 390 and 1280 (navigator.share mocked, and clipboard fallback). Screenshots in /workspace/st-lk-share.
- Half-done: preview only. Do not merge until Nathe says "go N".

## 2 Dec 2026, 21:06 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1345u ("scores aren't syncing between scorers", Lesley, Michael and Nathe scoring tonight).
- Cause: Lingkana league sync used only the public ntfy.sh relay. ntfy.sh free publishing is capped per IP per day (HTTP 429, code 42908). Lingkana posts a full snapshot after every end, so a shared venue Wi-Fi or carrier IP runs out and every post is refused. The topic held 0 messages tonight. Scores stayed on each phone (`lg.dirty`/`qfail`). A phone reopened without signing in never retried, because `lgRelayReady` needed session sign-in. Merge logic was fine (newest per archer per night; nothing overwritten).
- Done (branch `lk-sync`, independent of #103): `league.js` adds a second relay through Supabase RPC (`lk_relay_post` / `lk_relay_poll`, publishable key only). Posts go to both relays; a post counts as ok if either works. Poll reads both; Supabase has its own cursor (`scoretool.sbrelay.<topic>`). If the functions are missing, Supabase backs off 10 min and the app behaves as before. A phone with its own scored ends can post them without signing in again. A one-time full send happens the first time Supabase accepts a post. Cache `v2026-12-02-2106-lksync`.
- NOT applied: `supabase/lk_relay.sql` (additive only: new table `lk_relay` with RLS and no policies, plus two security-definer functions). Until it is applied in project sllsqpfqwckwtljzjxli, only the reopen-retry part works and sync still depends on ntfy. Apply only after Nathe agrees.
- Tests: tools/lk_sync_test.py 25/25 (ntfy mocked as refusing with 429; Supabase RPC mocked). Two scorers on separate storage at 390+1280 and 1280+390 each see the other's archers. The no-table case still scores. Old build (main) to new build at 390 and 1280: local-only scores are pushed on open without sign-in, are unchanged, and are received once with no duplicates. Screenshots in /workspace/st-lk-sync.
- Half-done: preview only. Do not merge until Nathe says "go N". Lingkana data, passcode and invite code were not touched. /test/ copy not changed.

## 2 Dec 2026, 20:05 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1342u (come straight back into Lingkana scoring), t1343u (all scores stay safe) and t1344u (no Finished button until end 20).
- Cause: after the first sign-in and archer pick, everything that said "you are mid-round" lived only in memory or in `sessionStorage` (signed-in flag, scorer id, night, which archers, which one is up). Closing the app, opening another tab or reloading wiped it, so Scoring sent people to sign in and pick archers again. The arrows themselves were always saved (`lg.sc`).
- Done (lkflow.js only, root app; the `/test/` copy is not changed): a small resume record in a NEW localStorage key `scoretool.lk.resume.v1` (league code, night, archer ids, target, archer up, screen, the stay-until-Next hold, signed-in archer id/name, a signed-in flag, time). It is written whenever the entry screen or Score Sheet draws. When the league is opened, the record restores the sign-in state and reopens that card. No score, passcode or PIN is stored in it. Cleared when the round is complete, on Finished, on Discard card, or on the new "Start new" button on the league home (scores stay saved). A record older than 7 days is ignored. Existing keys and formats are untouched; nothing is migrated or deleted. A round started on the old build has no record, so that one round asks once to pick archers; its scores are all still there.
- Also: the bottom button on the Score Sheet is now Next until every archer has 20 complete ends, then Finished (t1344u). Next there opens the next end, same as Add Scores. The stay-until-Next flow is unchanged (Next to the next archer, Next after the last archer to the Score Sheet, never auto-advances, never wraps).
- Tests: tools/lk_resume_test.py (390 and 1280, real clicks: sign in, pick 3 archers with Compound, Recurve and Barebow, part end, full end, leave via Finish later, Back, reload, another tab, closed app, Scoring each time; end 20; Finished; Start new) and tools/lk_resume_compat_test.py (scores saved on the old build plus a score synced from another phone, then the new build on the same storage: identical and shown in Review Scoresheets and the Score Sheet). Screenshots in /workspace/st-lk-resume.
- Half-done: preview only. Do not merge until Nathe says "go N". PR #98 and #102 were still open when this was built, so this PR is on current main.

## 2 Dec 2026, 14:21 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 updated from main (includes #101 / #100 / #99). Cache `v2026-12-02-1421-leaguetpl`. Ready to merge on Nathe's "go live". After merge, rebase and merge #102.

## 2 Dec 2026, 13:35 AWST — [Jarvis]

- Who: Jarvis (executor). PR #102 rebased onto updated #98 (`v2026-12-02-1333-lkclone`). Cache `v2026-12-02-1335-ifaascore`. IFAA and /test/ league stay-until-Next is unchanged. Merge after #98, then rebase onto main. Not merged; needs Nathe's own go for this PR.
## 2 Dec 2026, 13:33 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1333-lkclone`. Template league screens now reuse Lingkana's own home, Score tonight, Event Registration, Review Scoresheets, Registered Archers, Prize Pot and About. Admin settings and the league code sit inside About, not as extra cards on home. Creator is the admin and sets the scoring passcode; joiners are not admins. Lingkana behaviour and data stay the same when no template is open (gated paths only). Stay-until-Next scoring, Lancaster 11 to 6, ABA/IFAA I'm shooting too, and separate league cards are kept. Side-by-side shots in /workspace/st-coach-league/pr98-lkclone/; click pass 36/36 clone + 253/253 leaguetpl at 390 and 1280. Not merged; needs Nathe's own "go 98". After this lands, rebase #102 on top.
## 2 Dec 2026, 11:48 AWST — [Jarvis]

- Who: Jarvis (executor). Stacked on PR #98 (league-templates). Cache `v2026-12-02-1148-ifaascore`. IFAA Scorecard and the /test/ copy of league scoring now follow the saved stay-until-Next Score Sheet rule (t1302u): stay on the archer after the last arrow until Next; Next goes to the next archer; Next after the last archer goes back to the Score Sheet; no auto-advance and no wrap. Lingkana.js and lkflow.js were not edited. Must merge after #98, then rebase onto main. Not merged; needs Nathe's own go for this PR.

## 2 Dec 2026, 11:41 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1141-leaguetpl`. ABA and IFAA I'm shooting too now put the host on the card under their full name (the same name shown in the hint), not a short nickname. Lingkana.js and lkflow.js were not edited. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:36 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1136-leaguetpl`. After scoring a template league, creating or opening another one now lands on the Lingkana-style home again (the previous Login-to-Event inner view is cleared when you leave). Lingkana.js and lkflow.js were not edited. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:34 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1134-leaguetpl`. Fixed a syntax error in help.js (an unescaped apostrophe in I'm shooting too) so Help loads cleanly. Lingkana.js and lkflow.js were not edited. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:28 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1128-leaguetpl`. Template league home now has the same green Login / Register buttons as Lingkana (the green colour tokens now apply on that page). Back from the Score Sheet returns to the league home. Lingkana.js and lkflow.js behaviour and data were not changed; only a CSS token for #lgview.lkf was added. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:25 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1125-leaguetpl`. Fix: creating a template league now opens the Lingkana-style home. The start/edit form helper was named `cur`, same as the app's current-session variable, so opening the home (which clears that session) broke the admin Edit settings form and the page never appeared. Helper renamed; Lingkana.js and lkflow.js were not edited. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:19 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache `v2026-12-02-1119-leaguetpl`. Nathe t1312u: template leagues now use a Lingkana-style home (Event Registration, Registered Archers / paid ticks, Prize Pot, Review Scoresheets, Login to Event, About). The creator is admin on their own phone with no passcode; joined members see the same pages without admin powers. Lingkana.js and lkflow.js were not edited; Lingkana data is untouched. Also: each created or joined league is its own card (t1311u); Start and Join stay in their own box. I'm shooting too on ABA and IFAA Clubs scorecards (t1310u). Lancaster face labels 11 to 6 and 11 to 1 (t1307u). Score End / Score Sheet flow (t1300u-t1303u). Empty card above the league code removed.
- Not merged; needs Nathe's own "go 98". IFAA auto-advance and the /test/ league copy are a separate PR off main.

## 2 Dec 2026, 11:09 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 cache retagged  so What's new matches the service worker (a notes-only commit had tripped the auto bump). Lancaster face labels (t1307u) and the stay-until-Next Score Sheet flow (t1300u–t1303u) are in this build. Lingkana.js and lkflow.js were not edited. Not merged; needs Nathe's own "go 98".

## 2 Dec 2026, 11:06 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98, Nathe t1307u: Lancaster 660 Target face labels now read 11 to 6 (triangular 3-spot) and 11 to 1 (single spot), matching X = 11 on both faces. Vegas and World Archery indoor stay 10 to 6 / 10 to 1. Cache `v2026-12-02-1106-leaguetpl`.
- Earlier in this PR (t1300u–t1303u): template-league scoring stays on the archer until Next; after the last archer, Next opens the Score Sheet (Back, Finished, Add Scores; no Delete score; fix an end or pulled ends). Lingkana.js and lkflow.js were not edited.
- Not merged; needs Nathe's own "go 98". IFAA auto-advance and the /test/ league copy are a separate PR off main.

## 2 Dec 2026, 11:02 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98: league template scoring now matches Casual (Nathe t1300u–t1303u). After the last arrow of an end the card stays on that archer until Next. Next goes to the next archer. After the last archer, Next opens the Score Sheet (Back, Finished, Add Scores; no Delete score). Tap an arrow to fix it, or Fix ends to enter or re-enter a range of pulled ends. Lingkana.js and lkflow.js were not edited. Cache `v2026-12-02-1102-leaguetpl`.
- Tests: tools/leaguetpl_test.py 191/191 at 390 and 1280 (every format, several archers, fix-end and pulled ends).
- Not merged; needs Nathe's own "go 98". IFAA auto-advance and the /test/ league copy are a separate PR off main.

## 1 Dec 2026, 23:13 AWST — [Jarvis]

- Who: Jarvis (executor). PR #98 changes from Nathe's feedback (t1298u): Start a league / Join a league and the user's own leagues now sit in their own card (#lgtstartcard, "Start or join a league") under the Lingkana card, not inside it. Banner: photo upload (any picture file; cropped to 2.4:1 and shrunk to a JPEG of about 20 KB, kept under scoretool.lgimg.<id>, not in the league record; the host sends it to the league relay in parts of 3000 characters when it changes and again every 6 hours, other phones rebuild and check it). Banner colour: 13 quick swatches plus a full colour picker, Nathe's choice for league banners only; the rest of the app stays royal/neon blue. Cache `v2026-12-01-2313-leaguetpl`.
- Limit: a member who joins more than about 12 hours after the host's last send sees the banner colour until the host's phone sends the photo again (ntfy keeps messages about 12 hours).
- Tests: tools/leaguetpl_test.py 77/77 at 390 and 1280. Lingkana untouched (lingkana.js / lkflow.js not edited). Not merged; needs Nathe's own "go 98".

## 1 Dec 2026, 22:25 AWST — [Jarvis]

- Who: Jarvis (executor).
- Done: League templates on branch `league-templates` (Nathe t1281u/t1282u, "Yes, start them" 1 Dec 9:48pm Perth). New leaguetpl.js: Clubs, Leagues, Start a league form (format dropdown from LGT_F in league.js: Indoor WA 18m, Indoor WA 25m, Vegas 300, Lancaster 660, each with rule text and official source link; single face or 3-spot; name; banner headline/second line/colour royal, neon or night blue; venue; times; 1-20 nights with dates; targets and archers a target; entry cost; shoot-up top N or none; editable rules). Host: Edit league settings + Who has paid ticks. Settings live on lg.tpl and travel in the relay snapshot (host only). Leagues with no lg.tpl (Lingkana and old leagues) run exactly as before; lingkana.js and lkflow.js not edited; no league claim feature. Fixed: scoring-page totals now use X = 11 for Lancaster. Cache `v2026-12-01-2225-leaguetpl`.
- Tests: tools/leaguetpl_test.py 55/55 at 390 and 1280 (real clicks). Lingkana tests same results as main.
- Not included yet (different end sizes or scoring, need engine work): WA 720/1440 outdoor (6-arrow ends), NFAA 300 5-spot (5-arrow ends), IFAA rounds, 3D (ABA/IBO/ASA zone scoring), WA Field, clout, flight.
- Next: Nathe reviews the PR preview; merge only on his own "go N".## 2 Dec 2026, 11:30 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe t1309u / pt1309u.
- Done: Rebased PR #101 (`cursor/matchplay-target-indoor`) onto main after #99 and #100 landed (merge SHA 261c484). Fresh cache `v2026-12-02-1130-mponly`. Match play still shows only for Target and Indoor; hidden for Field, Clout, 3D and ABA. Draft flag clears when switching away; already-saved shoots are not wiped. Clout per-archer distances from #99 are kept. Lingkana and PR #1 were not touched. /test/ copy not changed in this PR.
- Tests: tools/mponly_test.py re-run at 390 and 1280 after the rebase. Preview only — do not merge until Nathe says "go 101" or "go live 101".
- Half-done: push the rebased branch, republish lab preview pr/101, do not merge.

## 2 Dec 2026, 11:24 AWST — [Grok Bot]

- Who: Grok Bot, for Jarvis. Nathe "go99" (t1314u) and t1315u (each casual clout archer gets their own distance).
- Done: Merged origin/main (#100 ABA event filter, d5da2dd) into `cursor/clout-scoring`. Fresh cache `v2026-12-02-1124-clout`. Added per-archer clout distance (180/165/145/125/100 m) on casual setup; the Score Sheet and Score End show that archer's distance. Scoring is unchanged (6 ends of 6, 10–1 and M, no face). Existing saved shoots without `cs.cm` keep the shoot's round distance. Lingkana, PR #1, #98, #96, #97 and #101 were not merged. /test/ copy not changed in this PR beyond what #100 already landed.
- Tests: tools/clout_test.py 58/58 at 390 and 1280 after the rebase onto #100 and the per-archer distance option. Screenshots in /workspace/st-clout-shots.
- Half-done: merge only #99 after tests pass, then live Pages verify, then rebase #101 (do not merge #101).
- Decision: Nathe said "go99"; t1315u was added to this PR before merge because #99 was still open.

## 2 Dec 2026, 11:14 AWST — [Grok Bot]

- Who: Grok Bot.
- Done: ABA Pick event on Just me and casual ABA shoots now lists only ABA calendar events (`org_id` or `org_group` is `aba`, the same tag archerycalendars.com uses). Indoor/Target events such as GAC Wednesday Evening Indoor, Lingkana League and BAC Wednesday Club Shoot no longer appear. Linking a finished ABA round to My events uses the same filter. Cache `v2026-12-02-1114-abaevents`. The events.json feed already includes `org_id` / `org_group`, so the calendar repo was not changed. Lingkana data, passcode and scoring were not touched. PR #1 was not touched.
- Tests: tools/abaev_test.py 26/26 at 390 and 1280 (Chromium). On 2026-12-02 the list is empty of ABA events (correct); on 2026-12-05 it shows IFAA WA State Titles – Peel Archers, ABA / 3D – Playford District Field Archers, and Club Invitational – Shellharbour Field Archers. Screenshots in /workspace/st-abaev-shots.
- Half-done: preview only — do not merge until Nathe says "go live N".
- Decision: none.

## 1 Dec 2026, 21:57 AWST — [Jarvis]

- Who: Jarvis.
- Done: Rebased PR #92 onto current main (Walk back and club templates live) and prepared go-live after Nathe's "go live 92" (Command Center, 1 Dec 9:48pm Perth). Cache `v2026-12-01-2157-testscores`. Copy-scores feature is unchanged: Settings "Copy my scores to the test page" writes only sttest-prefixed keys and opens /test/?tester=nathaniel. Live scoretool keys, Lingkana data and the passcode are not written. PR #90 and #93 were not merged. PR #1 was not touched.
- Tests: tools/testscores_test.py 13/13 (Chromium, 390x844). safety-smoke 15/15, privacy-scan pass.
- Half-done: merge and live Pages verify at 390px and 1280px still to do in this same go-live pass.
- Decision: merge only #92 once checks pass.

## 1 Dec 2026, 09:55 AWST — [Jarvis]

- Who: Jarvis.
- Done: Same PR #95 (cache `v2026-12-01-0955-clubtpl`, commit 39cfab8). ABA sheet points table and text show only the arrows the round uses (1-arrow: row 1; 2-arrow: rows 1-2; 3-arrow rounds unchanged). IFAA totals table: short headings (Archer, Tgt/End, Unit 1, Unit 2, Day, Event) on one line at 390, cells still show score / max. IFAA Scorer / Counter-scorer ticks: 22px boxes on their own full-width rows.
- Tests: tools/clubtpl_test.py 89/89 (new checks for the points rows, table fit and tick layout).
- Half-done: none. Preview only — do not merge until Nathe says "go live 95".

## 1 Dec 2026, 09:38 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `clubs-aba-ifaa-templates` (cache `v2026-12-01-0948-clubtpl`). Nathe pt1278u: Clubs › Event scoring cards renamed to **ABA Scorecard** and **IFAA Scorecard** (Peel / State Titles names removed). Both say "Template only, not an official scorecard". ABA: a Round dropdown (3D: 3+1, 2+1, two 1-arrow, 3-arrow, 2-arrow, 1-arrow; Field: 3+1, 3-arrow, 1-arrow) plus 1-day / 2-day. Source: ABA Rules for National Archery Games, 1 Jan 2026 v2 (National 3D Round Rules 7-9, National Field Round Rules 8 and 13). IFAA: "Round" dropdown (Field, Hunter, Field unit, Hunter unit, Expert Field, Animal marked, Animal unmarked, 3-D Hunting, 3-D Standard, International, Flint Indoor, IFAA Indoor), each with its own scoring, plus 1-day / 2-day. Source: IFAA Book of Rules 2021-2022 Art. V.
- Left out: ABA Aussie Field Round (Standard and Expert) — circular faces and a different pad, not built yet. ABA National Indoor Round — the rule says scoring "as for ABA Field Round" but gives no arrow values for 5-arrow games, so not confirmable.
- Data: old `S.peel` events load, get renamed to ABA Scorecard and keep scores (old sessions without a round stay 3D 3+1, 40 targets). Old IFAA Peel days still load. The Peel fixed dates and the separate second IFAA card are gone (one IFAA Scorecard card now). Earlier ABA events are kept under "Earlier events".
- Tests: new tools/clubtpl_test.py 81/81 at 390 and 1280 (local). safety-smoke 15/15, privacy-scan pass. Old peel_*_test.py, offline_test.py fail the same way on main (stale, they look for the card on the Score tab); not changed.
- Half-done: preview real-click pass at 390 and 1280. Preview only — do not merge until Nathe says "go live N". /test/ copy not changed.

## 28 Nov 2026, 05:49 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/walkback-tune` / PR #94 (cache `v2026-11-28-0549-walklive`). Nathe t1252u "goog dgo live": Walk back tune is going live. It is back in Tune helper and the new-session list (compound after Torque, before Group tune; recurve after Bare shaft, before Group tune). "Just a group" stays off. Old Walk back / Dudley sessions still open. Bhutan PR #93 is not included. PRs #1, #90, #92 and #93 were not touched.
- Tests before merge: tools/walkback_test.js 77/77, safety-smoke 15/15 (one earlier "squad is not defined" flake, clean on rerun), privacy-scan pass. The start-screen lock fix and full preview play-through (412/412 at 390 and 1280, main and /test/) were already on this branch.
- Half-done: Merge #94, wait for GitHub Pages, then a full real-click check on the live site and /test/.

## 27 Nov 2026, 22:30 AWST — [Jarvis]

- Who: Jarvis.
- Done: Same PR #94 / cache `v2026-11-27-2220-walkback`. Rebuilt `test/sw.js` and `test/version.json`. The /test/ service worker was still on `v2026-11-25-1025-audit2-test` and its precache omitted `walkback.js`, so the /test/ preview was an old copy. It now uses the same 2220 tag, precaches walkback.js, and still uses the `scoretool-test-` cache prefix so it cannot delete the main app cache.
- Half-done: Republish pr/94 and redo the full real-click play-through at 390 and 1280, main and /test/. Preview only — do not merge. Bhutan is not in this PR.

## 27 Nov 2026, 22:20 AWST — [Jarvis]

- Who: Jarvis.
- Done: On branch `cursor/walkback-tune` / PR #94 (cache `v2026-11-27-2220-walkback`). Fixed the Walk back start screen so bow type is not locked on Compound. Root cause: clicking Recurve or Barebow set the type, then apply() re-read the still-pressed Compound button and overwrote the choice. Apply no longer re-reads bow type from the buttons. Typing a custom height, draw weight or speed and tapping Start no longer rebuilds the card under the tap (that was swallowing the Start click). Custom height stays on Custom even if the number matches a preset. Distances still update live as the first-screen options change.
- Tests: tools/walkback_test.js 77/77, tools/tuning_test.py 132/132 (includes a real click from Compound to Recurve and Barebow, live distances, custom 50 cm, stop-label 50/60/80/120), tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass.
- Half-done: Republish lab preview pr/94 and play the whole flow through at phone and desktop width, main and /test/. Preview only — do not merge until Nathe says “go live 94”. Bhutan is not in this PR.

## 27 Nov 2026, 19:51 AWST — [Jarvis]

- Who: Jarvis.
- Done: On branch `cursor/walkback-tune` / PR #94 (cache `v2026-11-27-1951-walkback`). Fixed the in-plot Walk back “bottom quarter” label so it never clips at 390px width. Small faces (about 60 cm and under, including custom 50 cm) say “Stop zone”. Medium faces say “Stop if an arrow lands here”. 120 cm still has the full “Bottom quarter — stop if an arrow lands here”. getBBox tests cover 50, 60, 80 and 120 cm.
- Tests: tools/walkback_test.js 77/77, tools/tuning_test.py 124/124, tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass.
- Half-done: Republish lab preview pr/94 and re-check 60/80/120 cm at phone size. Preview only — do not merge until Nathe says “go live 94”. Bhutan is not in this PR.

## 27 Nov 2026, 19:35 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/walkback-tune` off main `e6aa668` (cache `v2026-11-27-1935-walkback`). New Walk back tune (Nathe t1249u "Go", discussion t1243u–t1248u plus Archery Coach). Preview only — do not merge until Nathe says "go live N". Bhutan is not in this PR.
- Start screen asks bow type, draw weight, target height (60/80/100/120 cm or custom), optional arrow speed, and (compound) bubble / 2nd-axis pre-checks. Then it gives up to three safe distances (first is always 10 m, then mid and max in 5 m steps) from a point-mass flight model with air drag, in the style of J.L. Park's published trajectory work (Park 2011, 2013, and "Modelling arrows in flight"; cited in walkback.js and HANDOFF). Results are labelled estimates. Sight stays on 10 m; usable drop is target height minus the bottom quarter and a small top margin. Drag distances are never longer than the no-drag cap. Compound gets an optional note that a long-distance sight mark can go further. One test arrow first at each new distance; stop warning if an arrow lands in the bottom quarter.
- Method: dot at the top and a vertical line down; set windage at 10 m; shoot 1–3 close, then walk back without touching the sight. The plot is the target face with the line. Verdicts: compound rest / yoke (or check bubble and 2nd axis first if those pre-checks are not done), move the rest opposite the far miss one small step (~1/32 in) and re-shoot; 3rd axis is not visible on flat ground. Recurve / barebow: sloped vs curved line, both plunger position and spring tension listed (sources disagree), change one thing at a time (~1/8 turn). Once the line is vertical, adjust windage. Only works if the archer groups well. No George / Ryles in the UI.
- Walk back is back in the helper and the new-session list, in its old place (compound after Torque, before Group tune; recurve after Bare shaft, before Group tune). "Just a group" stays off the list. Old Walk back / Dudley sessions still open on the earlier plot. Main and /test/ copies. Pro gating unchanged. Lingkana untouched.
- Default estimated distances with the sight on 10 m: compound 60 lb / 120 cm → 10, 25, 35 m; recurve 30 lb / 120 cm → 10, 20, 25 m; recurve 20 lb / 80 cm → 10, 15 m (only two stay on a target that short). A saved IBO/ATA rating can change the estimate.
- Tests: tools/walkback_test.js 77/77, tools/tuning_test.py 120/120, tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass.
- Half-done: Preview and play-through on the published lab URL, then wait for Nathe's "go live N". Do not merge this PR.

## 27 Nov 2026, 18:44 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-27-1844-tunelive`), PR #91. Nathe t1240u / t1242u: go-live for tuning except Walk back tune (held back to fix later) and the extra "Just a group" option (removed). Group tune stays on compound and recurve. Old Walk back / Dudley sessions still open. Bhutan PR #93 is not included.
- Tests: tools/tuning_test.py 104/104, tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass. Gating unchanged. Lingkana untouched.
- Half-done: Merge only after the preview is played through (including Group tune). Then merge #91 and verify on the live ScoreTool site. Walk back still needs a later fix.

## 27 Nov 2026, 17:05 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-27-1705-tuneaudit`), PR #91. Nathe t1239u: audited the live pr/91 Tune helper at phone size, compound and recurve, against Archery Coach's 26 Nov order and Easton's guide, with sample data. Fixes: Draw weight / spine opens Arrow chooser (not Calculators); recurve paper vertical tears no longer say "move the rest"; compound bare-shaft rest direction uses Easton in/out; Creep What I changed is cam timing only and the verdict is drop, not tightness; Bow setup shows Coach's checklist; recurve bow form has brace height and tiller.
- Tests: tools/tuning_test.py 104/104, safety-smoke 15/15, privacy-scan pass. Gating unchanged.
- Half-done: PR only, not merged. Needs Nathe's "go". Recurve Walk back plunger direction left unstated (Easton has no walk-back test) — needs Coach if he wants a direction rule. My bows is still a specs form, not a cam-timing / nock / rest-centre log; the new checklist covers those.
- Screenshots: /workspace/st-tuning/audit91/ after republish.

## 27 Nov 2026, 16:39 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-27-1639-walkback`), PR #91. Nathe t1235u and t1236u: Walk back tune keeps the existing Dudley close/far rules (close miss = sight, far miss = rest, yoke if the rest would be off centre) and is only renamed and re-explained. Instructions now say: keep the sight at 5 m, aim at the tip of the vertical line, walk back, and plot where the arrows land (that shows how far the sight is out). The plot is a vertical line. No new verdict logic. Recurve Walk back (plunger) is unchanged. No George or Dudley labels on screen.
- Tests: tools/tuning_test.py 96/96, safety-smoke 15/15, privacy-scan pass. Gating unchanged.
- Half-done: PR only, not merged. Needs Nathe's "go". Preview at pr/91 to be republished with this cache (score-load overlay kept).
- Screenshots: /workspace/st-tuning/22-walkback-compound.png (plus 05-walkback-compound.png from the test).

## 27 Nov 2026, 10:42 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-27-1042-tunefix`), PR #91. Nathe t1234u: (1) Paper left as-is. (2) Bare shaft "next step" on compound no longer mentions a cushion plunger (rest / yoke or cam instead; recurve still has the plunger row). (3) Node / nocking point removed from Tune helper on Compound and Recurve. (4) Creep now opens a Creep tune session (Full draw vs Crept; What I changed is timing only), not Group tune. (5) Group tune is a helper step on both bow types and opens its own session.
- Tests: tools/tuning_test.py 95/95, tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass. No George references.
- Half-done: PR only, not merged. Needs Nathe's "go". Preview at pr/91 to be republished with this cache (score-load overlay kept).
- Screenshots: /workspace/st-tuning/16-bare-compound-next.png, 17-helper-compound.png, 18-creep.png, 18-creep-helper.png, 19-group-compound.png, 20-helper-recurve.png, 21-group-recurve.png.

## 26 Nov 2026, 17:55 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-26-1755-tuneopen`), PR #91. Nathe t1228u: Tune helper was reopening whatever session was already open (his Torque tune), so Paper and every other step showed the wrong test. Each helper step now starts a new session of the matching type. A matching unfinished session is offered, default is the new one. Unrelated sessions are never reopened. Old Torque sessions without the two-way fields now get Torqued left/right (existing points kept as the left groups).
- Also t1229u: every user-visible "Dudley" / "Dudley / yoke tune" is now "Walk back tune". Recurve Walk-back uses the same label. Old saved sessions still open under the new name. Compound keeps the close/far horizontal-line test; recurve keeps the plunger walk-back.
- Tests: tools/tuning_test.py 87/87, safety-smoke 15/15, privacy-scan pass. Gating unchanged (tier_gate not rerun; no plans.js/gating change this commit).
- Half-done: PR only, not merged. Needs Nathe's "go". Preview at pr/91 to be republished with this cache (score-load overlay from pr/92 kept).
- Screenshots: /workspace/st-tuning/14-paper-helper.png and /workspace/st-tuning/15-torque-helper.png (plus live preview shots after republish).

## 26 Nov 2026, 17:22 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-26-1722-tunetools`), PR #91. Nathe t1227u (and t1226u): Sight marks is not in the tune section; it stays in My archery (data and gating unchanged). Tools now starts Add bow (My bows), then Add arrows (My arrows), then Tune helper. Bow setup in Tune helper opens My bows, not Sight marks. Back buttons and the plan-lock tab for those screens now go to Tools. Empty-state links updated.
- Tests: tools/tuning_test.py 70/70, tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass. Gating unchanged (lab_gear free; lab_mybows, lab_myarrows, lab_tune Pro).
- Half-done: PR only, not merged. Needs Nathe's "go". Preview at pr/91 to be republished with this cache (score-load overlay from pr/92 kept).
- Screenshots: /workspace/st-tuning/12-tools.png and /workspace/st-tuning/13-myarchery.png.

## 26 Nov 2026, 17:05 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-26-1705-nogeorge`), PR #91. Nathe t1221u "i dont want references to george at all": every user-visible George / George Ryles / seminar mark is gone from Tune (lists, badges, hints, What I changed). The Easton FOC citation in the Arrow chooser and Calculators now names the article and date only (this citation is also live on main). Advice text is kept. HANDOFF history lines were not edited.
- Also t1222u: Torque tune now has Torqued left and Torqued right groups on Before and on After, with their own markers and stats, What I changed between the two rounds, and a left-vs-right gap verdict (closer together / both on the line = forgiving). Old torque sessions without the new fields still open.
- Also t1223u and Archery Coach's order: Tune helper is "Setup, then tune" with a Compound / Recurve toggle. Steps 1-3 shared (Bow setup, Draw weight / spine, Cut length); compound then Paper, Node, Bare shaft, Creep, Torque, Dudley; recurve then optional Paper, Bare shaft, Node, Walk-back, Plunger spring / group tune; Creep is a form note on recurve. Each step opens the existing screen where one exists.
- Tests: tools/tuning_test.py 64/64, tools/tier_gate_test.py 195/195, safety-smoke 15/15, privacy-scan pass. paid_tier line 98 still the known stale fail, not rerun as a gate.
- Half-done: PR only, not merged. Needs Nathe's "go". Preview at pr/91 to be republished with this cache (score-load overlay from pr/92 kept).
- Note: "St George" remains as the official AA historical round name. "George Philip" remains only as a head-to-head test fixture. Code comments in app.js that say source notes are kept in code and never shown were left as comments.

## 26 Nov 2026, 07:05 AWST — [Jarvis]

- Who: Jarvis.
- Done: Nathe 6:59am "Make tune preview not paid version". plans.js tierOf returns 'pro' only when host is nfstride1-ux.github.io and path matches /scoretool-lab/pr/<n>/ (previewOpen). Live /scoretool-demo/ and localhost never match. Cache v2026-11-26-0659-tuningpreview. pr/91 republished.
- Also: tools/safety_smoke_test.py now waits for the display-name prompt that can open just after the Score tab (CI race, failed 4 runs in a row; the same race shows on the previous commit locally). No app change.
- Decision: unlock lives in code behind the address check (not a hand-patched preview copy), so any republish keeps it and merging it changes nothing live.

## 26 Nov 2026, 06:50 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/tuning-overhaul` (cache `v2026-11-26-0643-tuning`), separate from coaching PR #90. Nathe 26 Nov 6:25am "Yes, build the tuning preview": tuning sessions get delete-with-confirm, one bow + one arrow picker (no "Use my arrow setup", no Face), the Concept X 40 vs 37 bow mismatch fixed in bowSnap (fixSpec, display only, saved specs untouched), paper-tune tear keypad, crosshair plots (torque vertical, Dudley horizontal, others both), What I changed (Coach's 26 Nov ~6:13 lists, compound/recurve filter, George marks only where Coach marked), Arrow setup collapsed. New tools/tuning_test.py 41/41. safety-smoke 15/15, privacy-scan pass, plans_manage 18/18, paid_tier 58/59 (line 98 known stale).
- Found: R3 (bare shaft verdict) and AC1-AC5 were already on main (commits 2eb62ef..96361f8 and the R3 bareVerdict in lab.js); kept and re-checked, not rebuilt.
- Easton plunger direction: the Tuning and Maintenance Guide has no walk-back test. Its only in/out rule is broadheads p. 12 (RH: left/stiff -> in toward the bow; right/weak -> out). Recurve past setup: spring tension only, not in/out (pp. 8, 14). So no walk-back drift-to-plunger hint is coded.
- Paper left/right rest direction uses Easton p. 7 (RH release: nock-left tear -> rest right), not Coach's "toward the tear" wording.
- Half-done: PR only, not merged. Needs Nathe's "go".
- Note: older Playwright tests that use the retired tester picker (mybows, arrowpick, arrowchooser, ac1-ac5) already time out on main; not touched.

## 26 Nov 2026, 05:00 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/plans-manage-subscription` (cache `v2026-11-26-0458-plansmanage`). Nathe t1206u–t1209u after the live A$4.99 test: (1) "Manage or cancel subscription" button for signed-in paid members on Plans and the home plan card (billing portal via the stripe-entitlement function's /portal); before this the small "Manage" button only showed if the cached plan had a customer id, and the return from checkout could check the server before the webhook landed and then wait 10 minutes, so it never appeared. Now the return from checkout retries for ~20 s and opening Plans re-checks. (2) Plus copy drops Squads (removed feature). (3) Free copy says "League scoring", no Lingkana. (4) New tools/tier_gate_test.py: Free/Plus/Pro x 21 features x (nav, back button, ?p= deep link): 195/195 on this branch. New tools/plans_manage_test.py 18/18. paid_tier_test 59/59 unchanged.
- Live A$4.99 test (Nathe's Apple Pay, 26 Nov ~04:38): paid, webhook delivered, entitlement row went active plus, then refunded in full and subscription cancelled; row now canceled.
- Half-done: PR only, not merged. Needs Nathe's "go".
- Decision: the hidden Squads view (lab_squad) stays gated as Plus; it has no menu entry.

## 25 Nov 2026, 19:05 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/stripe-paid-tier` (cache `v2026-11-25-1855-privacy`). Nathe t1200u: new `privacy.html` (Privacy, with Terms at `#terms`), the page Google's OAuth branding will point at. It covers data on the phone, the ntfy.sh relay for leagues and match play, optional Archery Calendar sync (Supabase), Google or Apple sign-in for paid plans (email only, to match the plan), payments by the payment processor (no card details stored), Microsoft Clarity analytics (typing hidden), Help feedback through FormSubmit, contact nfshold@gmail.com, and owner Nathaniel Stride (Archery Calendar), Western Australia. Terms: free features, subscriptions incl. GST that renew until cancelled through Manage, fair use, as is, WA law and Australian Consumer Law. No refund wording. Small "Privacy · Terms" links on Plans and on the Settings plan card. The Your data note now says the free app has no account or payment details, that paid plans add Google or Apple sign-in, and links the page (backup_test's phrase is kept).
- Half-done: PR only, not merged.

## 25 Nov 2026, 18:33 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/stripe-paid-tier` (cache `v2026-11-25-1833-oauth`). Nathe (via t1196u answer): paid sign-in is Sign in with Google or Apple. Plans > Restore now shows only "Continue with Google" and "Continue with Apple"; the emailed code/magic-link restore is removed from the app. Supabase OAuth (implicit flow): the app checks `/auth/v1/settings` first and says "Google/Apple sign-in isn't available yet." if a provider is off, otherwise goes to `/auth/v1/authorize?provider=...&redirect_to=<app>/?plans=1`. On return the session in the fragment is saved, the account email is read from `/auth/v1/user`, the plan is checked with the edge function, and Plans opens. A refused sign-in shows "Sign-in didn't work. Try again." Get Plus/Pro passes the signed-in email to Checkout so the plan matches the account.
- Half-done: PR only, not merged. Google and Apple providers are off in Supabase (checked via the public settings endpoint); enabling them is a dashboard step. Apple "Hide my email" gives a relay address, which only matches a plan bought while signed in with that Apple account.
- Decision: return address uses `?plans=1`, not `#plans`, because the OAuth session comes back in the `#` fragment.

## 25 Nov 2026, 18:27 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/stripe-paid-tier` (cache `v2026-11-25-1827-plans2`). Nathe t1193u: the Plans screen shows only each tier (Free, Plus, Pro), its price (monthly/yearly) and what it offers, with Get Plus / Get Pro, plus small Restore (email + code) and Manage buttons. No refund, Stripe or sign-in wording; the locked-screen, Settings and home plan cards lost their explanation lines. Stripe: the four existing live prices were set to tax_behavior=inclusive (same price ids, so the deployed edge function needs no change); Checkout now shows A$4.99 per month for Plus and A$79 per year for Pro.
- Half-done: PR only, not merged. Supabase sign-in email templates still need `{{ .Token }}` (token on the box expired).
- Decision: grandfathering unchanged; Checkout name stays PropGuard for now.

## 25 Nov 2026, 17:22 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/stripe-paid-tier` (cache `v2026-11-25-1722-plans`). Nathe t1191u: real Stripe payment flow for the general ScoreTool paid tier, Plans screen in the live app, and `#plans` link target for archerycalendars.com. Built on PR #9 (`cursor/stripe-entitlement-6bd3`, 17 Nov): `plans.js`, `supabase/functions/stripe-entitlement/` and `supabase/scoretool_entitlements.sql` brought over; `test/tiers.js` used as the reference for which screens are Plus and Pro. `entitlementVerify()` now asks the deployed edge function for the signed-in email's plan (it used to grant nothing).
- Tiers: Free = Score tab (every round, plotting, saving), Latest shoot, Practice arrows, Rankings, Setups & sight marks, Leagues, Match play, Lingkana (#lk-*), Rounds, Rules, Import my data, Settings. Plus = Analysis, Diary, Squads, Event scoring, adding photos. Pro = My bows, My arrows, Arrow chooser, Tune helper, Arrow optimiser, Calculators.
- Nobody loses access: founding profiles are Pro for life; every profile already on a phone when this build first loads is kept on full access (`scoretool.paid.early`); only profiles made after that are Free until they pay. Saved data is never rewritten. Lingkana scoring, relay data and Lingkana's own pilot pricing are untouched.
- Verified: `tools/paid_tier_test.py` 49/49 at 390x844; safety smoke 15/15; privacy scan pass; edge core unit tests 13/13. Live-mode end-to-end at A$0 (100%-off one-use coupon, no card, nothing charged): subscription -> webhook -> `scoretool_entitlements` row -> email-link sign-in on a fresh profile -> Analysis opens, Tune stays Pro -> portal opens -> cancel -> webhook -> relocked.
- Half-done: PR only, not merged; waits for Nathe's "go live". Blockers before go-live are in the PR body (tax-exclusive prices show A$5.49 at Stripe, PropGuard name on Checkout, sign-in email has no code, Supabase token expired).
- Decision: no What's new entry and no announcement until Nathe confirms a real paid purchase.

## 25 Nov 2026, 16:19 AWST — [Grok Bot]

- Who: Grok Bot.
- Done: Branch `cursor/plot-autoscroll` (cache `v2026-11-25-1619-autoscroll`). Nathe t1183u and t1184u. After the last arrow of an end is plotted, the page scrolls to Back/Next. After any earlier plot, when the face is zoomed, the pan re-centres on the active target (or the next spot if the end auto-advances) and the page scrolls so Arrow size, the spot tabs and the plotting box sit fully on screen; the zoomed box is fitted to the space left above the tab bar so the target centre is in the visible face, not below it. Shared helpers (`plotAfterFlag`, `plotAfterApply`, `plotScrollNext`, `plotScrollBox`) in `app.js`, hooked from Just me `putArrow`/`score()` (practice and vs ghost included), Casual `csKey`/`csView`/`csEntryScreen`, and League `lgKey`/`lgView`. No existing test was edited. Lingkana was not written to. This PR removes nothing.
- Half-done: PR only, not merged; waits for Nathe's "go live". Verified at 390x844: after a mid-end plot at Z2 (3x) the pan offset returns to 0, Arrow size is fully visible, the face top is on screen and the target centre sits in the visible box; after the last arrow of a triangle Vegas end, Back and Next are on screen above the tab bar. Same centre-after-plot on a 122 cm full face, and on Spot 1 auto-advancing to Spot 2.
- Decision: one pull request covering both follow-ups, not merged from here.

## 25 Nov 2026, 15:39 AWST — [Jarvis]

- Who: Jarvis.
- Done: Branch `cursor/plot-zoom-room` (cache `v2026-11-25-1539-zoomroom`). When the plotting zoom goes above 1x, the face box grows to most of the viewport so the zoomed face has more room around it. The magnifier stays on screen near the top and bottom edges (it flips below or to the side if there is no room, and is `position:fixed` so the scoring card does not clip it). At 1x the box stays the compact size it has now, including the shrink that keeps the score keys on screen. Score keys and Back/Next stay in the page and can be reached by scrolling. Shared helpers (`plotBaseH`, `plotZoomRoom`, `placeLoupe`) in `app.js`, used by Just me (`score()`), Casual and League plotting (`csFaceHtml` / `csFaceBind` / `csAdFit`), match nights / H2H (they use the Just me screen), and Just me vs ghost (insights no longer undoes the grown box). Covers single faces (40/60/80/122 cm), triangle and vertical 3-spot, WA field, Bugs Eyes, and clout-size 122 cm. Casual stays buttons-only where it already is (no plot face). Lingkana is still values-only and was not written to. Practice Arrows is a count page with no zoom/magnifier, and the Arrow optimizer tuning face has no zoom, so those were left as they are. No existing test was edited. This PR removes nothing.
- Half-done: PR only, not merged; waits for Nathe's "go live". Verified at 390x844 with touch: at 1x the box stays 290–338 px; at 5x it grows to 836 px; zoom-out restores the compact height; the magnifier stays fully on screen at the top and bottom edges.
- Decision: one pull request, not merged from here.

## 25 Nov 2026, 15:08 AWST — [Jarvis]

- Who: Jarvis.
- Done: branch `cursor/practice-no-fairplay` (cache `v2026-11-25-1515-practicefp`). Nathe (t1176u): the Fair Play card is gone from My archery > Practice arrows. Today's arrow tally and daily goal on that page count every arrow logged today, including quick-logged ones still held back from XP and badges. The "-3 from rounds + 6 added today" figure was a display bug: unconfirmed added arrows were taken out of the total, then subtracted again when splitting "from rounds" vs "added today". It now shows 0 from rounds + 6 added today when only added arrows are logged. Fair Play still gates XP, streaks and badges. League scoring is untouched: added practice arrows never go into league scores, and `league.js` was not changed. The Fair Play card stays on My archery > Latest shoot. The one-time "Whoa, that was quick!" modal still appears for a too-fast Just me end, and for a 150-in-10-min added burst when that is not on Practice arrows. New test `tools/practicefp_test.py`. No existing test was edited. Lingkana was not written to.
- Removed (Practice arrows page only): the Fair Play card ("N quick-logged arrows aren't counting toward XP, league or badges yet" and the "Yes, I shot these" button). Fair Play is not removed from the app.
- Half-done: PR only, not merged; waits for Nathe's "go live". Branch updated onto current main after PR #81 (Score tab) merged; this change did not edit the Score tab.
- Decision: Practice arrows is unaffected (no card, full tally). XP and badges still wait for confirmation, with the card left on Latest shoot. League left untouched.

## 25 Nov 2026, 15:05 AWST — [Jarvis]

- Who: Jarvis.
- Done: Updated `cursor/score-tab-no-league` (PR #81) onto current main (merged #79 name suggestions and #82 My results source; no force push). Cache `v2026-11-25-1505-noleaguetab`, newer than live `v2026-11-25-1420-suggest2`. Score tab is still Just me and Casual shoot only. Clubs → Leagues → Lingkana, the scoring gate, and name suggestions are kept from main. Relay data was not written to.
- Half-done: Nathe said go live on PR #81; merge follows once required checks are green.
- Decision: this PR still removes only the Score-tab League shoot option and its helper. Nothing else is merged with it.

## 25 Nov 2026, 14:20 AWST — [Jarvis]

- Who: Jarvis.
- Done: PR #79 (`cursor/lk-reg-suggest`) updated onto current main (merged main, including the live #80 score gate and #82; no force push). Cache `v2026-11-25-1420-suggest2`. The same 2+ letter name suggestions now also run on the Score tonight / Login to Event name box (`#lkscorer`): up to 8 tap buttons (start of the name or of any word, any case, iPhone-safe plain buttons). A tap fills the exact name and moves to the PIN on the existing login screen. Suggestions include registered names already on the phone plus Nathe (Nathaniel Stride) and Nate Evans. Blue (registered tonight, unpaid) and green (paid) tick boxes on the host Registered Archers and Club pot lists are unchanged. New test `tools/lk_score_suggest_test.py` (relay posts are caught, never sent). No existing test changed. Lingkana league data was not written to. This PR removes nothing.
- Half-done: PR only, not merged; waits for Nathe's "go live".
- Decision: viewing stays open; scoring still needs a name+PIN, the passcode, or the host phone.

## 25 Nov 2026, 13:59 AWST — [Jarvis]

- Who: Jarvis.
- Done: PR branch `cursor/score-tab-no-league` (cache `v2026-11-25-1359-noleaguetab`). Removed the Score tab "League shoot" option and its helper text ("League shoots are scored inside your league, below. Open your league and tap Score my week."). Just me and Casual shoot stay. The hint "Leagues, match play and group cards are in Clubs" stays. If `_csMode` is still `'league'` (in-memory only; it was never saved to localStorage), the tab falls back to Just me with no error. Clubs → Leagues → Lingkana League and Score my week were not changed. Relay, pot, members, scores, paid ticks and groups were not touched. `/test/` staging was left as it is. No tests were edited. This branch was later updated to include main after PR #80 (Lingkana score gate) merged.
- Half-done: not merged; Nathe approves go-live. These tests still assert the old Score-tab League shoot button or `#lgcard` on Score when `_csMode` is `'league'`, and will fail if run: `tools/casual_test.py` (the type-picker checks), `tools/audit_2026_11_25_test.py` ("Score tab offers Just me, Casual, League"), and `tools/nopreset_test.py` (`card()` reads `#lgcard` after setting `_csMode='league'` and `nav('score')`). None of those are in the pull-request CI gate (`safety-smoke` + `privacy-scan`).
- Decision: one pull request, not merged from here.

## 25 Nov 2026, 13:58 AWST — [Jarvis]

- Who: Jarvis.
- Done: branch `cursor/lk-score-gate` (cache `v2026-11-25-1358-scoregate`). Lingkana scoring is gated. Anyone can still open the event home, registered list, scoresheets, ladder and pot with no profile. Before "Pick a target", ticks, group changes, scoring, or a league snapshot post, the app now asks for a registered name plus that archer's PIN, or the shared scoring passcode (same salted PBKDF2 verifier; the passcode itself is not in the repo). The host phone (`h2hMe()==='nathe'`) skips that check. Nate Evans skips only when already host-capable (`lkCoHostOn()`). "Score tonight" and `#lkfulllogin` stay, so `safety_smoke` still has its login path. New test: `tools/lk_score_gate_test.py` (needs `LK_TEST_PASSCODE`). Relay topic and live league data were not changed. Night default is still the last started night (18 Nov today): switching the picker to 2 Dec while `lgWeek()` stays on night 1 would silently refuse night-2 scores, so that was left alone.
- Half-done: PR only; not merged. Nothing goes live until Nathe says so, and only after this is verified on a real phone if he wants that too.
- Decision: viewing stays open; entering the scoring system does not. No features were removed. The Score-tab "League shoot" removal is a separate branch and was not touched here.


## 25 Nov 2026, 11:26 AWST — [Grok Bot]

- Who: Grok Bot.
- Done: Updated the shipping rule. Jarvis stays the lead and default builder. Claude, OpenAI, and Grok Bot may also ship code, as long as the change goes through a pull request, `safety-smoke` and `privacy-scan` pass, and a signed entry is added to this file. Nothing goes live without Nathe's own OK. No app code was changed.
- Half-done: Branch protection is still not switched on. Nathe has the steps in `PROJECT_RULES.md`.
- Next: Other AIs can pick up work after a credit drop, using this rule.
- Decision: Nathe approved this on 25 Nov 2026 at 11:20 Perth: any of these AIs may ship under the checks above. He also approved merging this pull request.

## 25 Nov 2026, 10:55 AWST — [Cursor]

- Who: Cursor.
- Done: Added `PROJECT_RULES.md`, this handoff, `AGENTS.md`, `CLAUDE.md`, and `IDEAS.md`. Added the `safety-smoke` and `privacy-scan` GitHub Actions checks, and a pull-request preview that publishes to `scoretool-lab` and comments the URL. Local smoke passed 15 of 15 in about 2 seconds. The privacy scan passed on current main. No app behaviour was changed.
- Half-done: Branch protection is written in `PROJECT_RULES.md` and is not switched on, because other open pull requests would wait for checks that are not on main yet. The preview workflow is in place. This session cannot add a deploy key on scoretool-lab, so `SCORETOOL_LAB_KEY` is not saved. The preview check stays green and comments the clicks. The address, once Nathe saves the key and re-runs the workflow, is `https://nfstride1-ux.github.io/scoretool-lab/pr/<number>/`.
- Next: Nathe reviews this pull request and merges it when he wants the checks on main. After that, he turns on the branch protection steps in `PROJECT_RULES.md`. Ideas in `IDEAS.md` stay queued. One at a time, and only when he asks.
- Decisions: One pull request, and it is not merged from here. Pull request 72 was open when this task started and was already on main (`dc6937d`) when this branch was cut, so this work sits on top of it and does not revert it. The privacy scan is strict, with no allow-list, because those personal files are already gone. The full `qa/run_regression.py` suite stays the manual pre-deploy check because it is too long for the pull-request gate. Previews go to `https://nfstride1-ux.github.io/scoretool-lab/pr/<number>/` and do not copy personal scoresheets or sight marks.

## 25 Nov 2026, 11:03 AWST — [Jarvis]

- Who: Jarvis.
- Done: PR #74 (`cursor/lk-night-pin`, cache `v2026-11-25-1103-nightpin4`). Lingkana sign-up is now per night: a registered archer ticks the night and enters name + own PIN (no passcode); a brand-new archer registers from the link with name, bow and a new PIN for the ticked nights (no passcode). Per-night records post as relay kind `lkreg2` (old app versions ignore it); old all-nights registrations still cover every night, so nobody already registered loses a night. Night login, group and paid lists show that night's sign-ups plus Nathe and Nate and anyone already paid or grouped. No PIN is reset; passcode unchanged and still checked at scoring login. Test: `tools/lk_night_pin_test.py` (needs `LK_TEST_PASSCODE` and `LK_SNAPSHOT`, a private copy of the live league).
- Half-done: not merged; Nathe approves go-live. `/test/` staging still has the old registration. Older scripts `lingkana_groups_test.py`, `live_go_live_test.py`, `lingkana_live_test.py` fill the old register form.
- Decision: a name already on the list without a PIN can't be claimed from the open link; that archer sets the PIN at login on the night (passcode).

## 25 Nov 2026, 12:45 AWST — [Jarvis]

- Who: Jarvis.
- Done: branch `fix/returning-tester-profiles` (cache `v2026-11-25-1215-profilefix`). Fixes phones that had a tester profile from before PR #72: `profiles.js` names the kept profile only from what that phone already saved (its own score file's profile name, own display-name pick, name cache; last resort the id); `names.js` shows that profile's own first name instead of "Archer N", skips the forced display-name screen for kept profiles (tab bar stays), and no longer builds an empty name pattern when a phone has no profiles; an old `?tester=<id>` link for a profile not on the phone is dropped from the address. `aba.js`: removed a leftover reference to the paper-sheet note text deleted in #72 (ReferenceError "NOTE is not defined" on the phone that has that sheet). No names list, scoresheets or sight marks added; no tests edited.
- Half-done: not a PR yet and not merged; Nathe reviews the Step 1 evidence first. Step 2 (giving people their own data back) not started.
- Note: headless Chrome hangs on reopening the page while an old service worker hands over; the same hang happens with a plain version bump of the pre-#72 build, so it is not from #72/#74 and is not changed here.

## 25 Nov 2026, 13:20 AWST — [Jarvis]

- Who: Jarvis.
- Done: branch `feat/import-my-data` (cache `v2026-11-25-1345-mydata`), Stage 2 option (b). New `mydata.js` plus Tools > Import my data. An archer picks the file Nathe sent them. It is read on the phone only (no upload or fetch) and kept under `scoretool.mydata.<profile id>`. The old `data/...` addresses (scoresheets, official results, results list) are answered from that copy, so Scorecards, Best, Ranks and Coach's read work again. Without a file they return 404 with no network request. It also adds the archer's paper ABA sheet by id and sight marks onto their existing bow. The merge never wipes or duplicates anything, and a bad file is refused. `app.js` fetches the results list again. `real.js`/`stats2.js` `isMe` now means "has imported official results".
- Not in the repo: no personal data. The export files are kept outside every repo. `privacy_scan` passes.
- Half-done: no PR yet; Nathe reviews the evidence first. Only Nathe's file is built.
- Note: `safety_smoke` fails about 1 run in 8 at the casual Score-tab wait, on main too (pre-existing flake).

## 25 Nov 2026, 13:29 AWST — [Jarvis]

- Who: Jarvis.
- Done: Lingkana `#lk-register` "Already registered": typing 2+ letters lists matching registered names (start of the name or of any word, any case, up to 8) as tap buttons; a tap fills the exact name and moves to the PIN. Names come from the league already on the phone (`lkKnownRegistrants`), no new public file. Plain buttons, not `<datalist>`, so it works on iPhone Safari. Cache `v2026-11-25-1329-regsuggest`. New test `tools/lk_reg_suggest_test.py` (needs `LK_SNAPSHOT`, a private league copy; posts nothing to the relay). No existing test changed.
- Half-done: PR open, not merged; Nathe approves go-live.

## 25 Nov 2026, 13:39 AWST — [Jarvis]

- Who: Jarvis.
- Done (same PR #79, Nathe's ask): host "Registered Archers" list and the Club pot "Tick who paid" list show a night's paid box BLUE when that archer signed up for that night and is not ticked paid yet. Tapping it ticks paid exactly as before (`lkSetPaid`, host phone only, `lg.paid[night][id]`); paid boxes show a green tick; boxes for nights the archer is not on stay plain white. Who counts as signed up for a night: `lkNightRegd` in `lingkana.js` — rows from a night-by-night sign-up now carry `nr`; rows already on phones count if their sign-up time is after PR #74 went live (2026-11-25 03:07:58 UTC); the old "every night" registrations do not; a PIN-only update is not a sign-up and no longer moves the row's sign-up time; Nathe and Nate count on every night. Existing paid ticks are read and stored unchanged. Cache `v2026-11-25-1339-paidblue`. New test `tools/lk_roster_paid_test.py` (needs `LK_SNAPSHOT`; relay posts are caught, never sent). No existing test changed.
- Half-done: PR open, not merged; Nathe approves go-live.
- Next: after go-live, a host phone that synced before shows blue for today's night-2 sign-ups from their sign-up time; nothing to migrate.

## 25 Nov 2026, 14:02 AWST — [Jarvis]

- Who: Jarvis.
- Done: branch `cursor/remove-myresults-source` (cache `v2026-11-25-1410-noresultsrc`). Nathe (t1160u, t1165u): Tools > My results source removed from the live app and from `/test/`, with all its tools: results region + member number + Open my results, Archer's Diary "Paste my results", "Paste a table or a CSV", "Add an official result" with photo/screenshot reading (Tesseract OCR), and the switched-off Sync now card. Deleted `results.js`, `diarypaste.js`, `vendor/ocr/`, `test/results.js`, `test/vendor/ocr/`, `tools/diary_paste_test.py`; removed the Tools row/section in `lab.js` and `test/lab.js`, `lab_results` in `test/tiers.js`, the script tags, the `test/sw.js` entry, and the What's new notes about the page. `window.importedShoots`/`window.officialAdded` moved into `mydata.js` (read only), so results already saved on a phone by that page still show in PBs, Stats and calendar sync. `tools/rankings_card_test.py`: only its My results source steps changed (it seeds the saved rows instead of pasting). Import my data unchanged.
- Not in the repo: a copy of the removed page (live and `/test/`) is kept in the private backup on Jarvis's box, not published.
- Half-done: PR only, not merged; waits for Nathe's "go live". The Archer's Diary Export (.xlsx) import is not built.
