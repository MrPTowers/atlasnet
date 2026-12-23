# Conflict mode: owner decisions (MrPTowers, 2026-12-22)

- Known problems are fixed now; the full redo happens over time through a weekly scheduled run: about 8 entries, the longest-unchecked first, wars first, plus new conflicts from UCDP. Each run opens a pull request for review.
- One entry per war as people know it, listing every UCDP record inside. Merged: Israel–Hezbollah with its "Lebanon front"; Burkina Faso, Niger, Nigeria and Cameroon (jihadist groups); Myanmar (5 into 1); Mali (3 into 1); the Golan Heights with Israel–Syria. Pakistan's Taliban and Islamic State entries stay apart.
- Gaza and the West Bank are one entry, Israel–Palestine.
- Side colours: red = the side a UN General Assembly or Security Council resolution, or an ICJ ruling or advisory opinion, names as aggressor or occupying power; blue = the other side. Applied evenly to active wars and occupations. Such a finding outranks the UN-seat rule (blue = the government holding the UN seat, red = armed groups fighting it). With neither, grey.
- Israel–Palestine: Israel red (ICJ advisory opinion of 19 July 2024), the Palestinian side blue.
- Start dates: Myanmar from the February 2021 coup (1948 as roots); Yemen's Houthi war from September 2014 (the 2022 truce is a lull); Pakistan's Taliban insurgency from March 2004; Haiti from July 2021.
- Cyprus: Turkey red (GA 37/253 "occupation forces", SC 550 "occupied part"; the card says the texts don't name Turkey), Cyprus blue.
- Transnistria: Russia's side red (GA 72/282 urges Russia by name to withdraw), Moldova blue. Naming a state and telling it to withdraw its troops is enough; the words occupation or aggression are not required.
- Abkhazia and South Ossetia: grey (no UN or court text names an occupier); start December 1990, August 2008 as the phase.
- Western Sahara: Morocco red (GA 34/37, 35/19), Polisario blue; start 1975 (an occupation starts when it starts), November 2020 as the phase.
- Israel–Palestine: start May 1948, phase 7 October 2023; the 1967 occupation is told in the summary.
- Israel–Syria (Golan): Israel red (SC 497), Syria blue; start June 1967, like Western Sahara; December 2024 as the phase.
- Israel–Hezbollah: Israel red (SC 2790 names it and calls for withdrawal), Hezbollah and Iran blue, with the UN's call for Hezbollah to disarm on the card; start 8 October 2023, phase 2 March 2026.
- Central African Republic: the entry covers the whole civil war from December 2012; the CPC's founding in December 2020 is the phase.
- Orchestrator's calls, not asked: Tigray starts 1 August 2026 (the 2020–2022 war is the roots); Benishangul-Gumuz starts September 2018.
- Wars that have stopped (US/UK–Houthi, India–Pakistan) stay while the counted year has 25+ deaths, with a `stopped` line on the card.
- **Cambodia–Thailand: sides set by a left-wing analysis** (owner, 2026-12-22), the one exception to the UN/court rule. Result: Thailand red, Cambodia blue. The sides carry `editorial: true`, so the card labels the colours "Socialist analysis · opinion"; the argument is in site/data/commentary/conflicts.json. Don't use `editorial` for any other conflict without the owner's decision.
- Iran war: grey. SC 2817 condemns Iran's attacks on Gulf states and Jordan, which are not sides in this war.
