## Judgement calls and their reasons

### Wording (D6, R11)

- **Scope of R11.** The check reads every tracked CSV under `inputs/` and `config/`, as the brief states, so the
  description columns of the configuration tables (`thresholds.csv`, `scenario_catalogue.csv`,
  `technology_types.csv`, `build_rate_limits.csv`, `stage_controller.csv`, `models.csv`) are read too. Their flagged
  descriptions were rewritten in plain words; `models.csv` is generated, so its builder writes the new description.
- **Term list.** Besides the terms the brief names, `process_words.csv` holds: agents, briefs, review, reviewer,
  commit, registers, decision (, earlier compile, as on main, could not be found, cell, CSV, script, SHA-256. `CSV`
  and `.csv` both match a file name; a cell is reported once per term.
- **Market participants.** `build_rate_limits.csv` named the new generating companies of the Dominican record
  "agents"; the word is a process term in the list, so the note says "new market participants".
- **Ecuador and Jamaica blend sentences** name no technology because no technology of these models takes a blend
  share; the sentences say so instead of naming the configuration file the path came from.

### Blend energy shares (D3)

- **Gasoline heating value.** AFDC prints 112,114 to 116,090 Btu per US gallon for Gasoline/E10. The upper end is
  gasoline with no ethanol (0.9 x 116,090 + 0.1 x 76,330 = 112,114, the lower end), so 116,090 is used for Hf. With
  it, E10 by volume is 6.81 percent of the energy.
- **Line before conversion.** Published shares are interpolated by volume between the published years (rule E) and
  each year is converted; a straight line in volume is a slightly curved line in energy.
- **Heating values moved.** `biofuel_prices.csv` lost its two heating value columns; the price rule reads
  `fuel_heating_values.csv`, which computes 21.2745 and 33.3207 MJ per litre from the printed Btu values instead of the
  rounded 21.27 and 33.32: the biofuel prices per GJ move by about 0.02 percent.
- **Ecuador instruments.** Executive Decree 675 of 2015 (Registro Oficial 512) sets ECOPAIS gasoline at up to 10
  percent anhydrous bioethanol, the rest naphtha, without naming the basis; the text read is the Derecho Ecuador
  reproduction of the Registro Oficial. Executive Decree 1303 of 2012 is cited through the IEA policies database
  (5 percent biodiesel mandate); its full text sits behind the IEA account wall. Both are read as volume shares. The
  model path (0 through 2023, 10 percent ethanol from 2026; biodiesel 1 to 5 percent from 2026 to 2030) is kept.
