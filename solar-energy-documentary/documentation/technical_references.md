# Engineering notes and reference register

The film follows changes in energy and voltage in an illustrative Peninsular Malaysian system. It does not establish the origin of electricity used at any address. All plant, weather, consumption and charging examples are illustrative. These drawings omit clearance, grounding, bypass, protection coordination, isolation and installation details. They cannot be used for design or field work.

## Sun and semiconductors

The [NASA Sun fact sheet](https://science.nasa.gov/sun/facts/) describes hydrogen fusion into helium. The journey of about 8 minutes 20 seconds starts when radiation leaves the Sun. It excludes the time energy spends inside the Sun. The [NASA spaceflight distance table](https://science.nasa.gov/learn/basics-of-space-flight/chapter1-1/) gives the average separation of about 149.6 million km. The film rounds the travel time and compresses changes of scale.

The [US Department of Energy introduction to solar cells](https://www.energy.gov/cmei/systems/solar-photovoltaic-cell-basics) and [PV Education account of drift](https://www.pveducation.org/pvcdrom/pn-junctions/drift) inform the cell diagram. Absorption of a sufficiently energetic photon can excite an electron and leave a hole. The electric field assists separation. Electrons drift against the field, holes along it. Diffusion and recombination are omitted. Conventional current in the external load goes from the positive contact to the negative contact. The film uses a glass–encapsulant–silicon–encapsulant–glass construction.

## Illustrative plant

The 400 by 200 layout contains 80,000 module locations. Each nominal rating is 620 Wp, giving 49,600,000 Wp or 49.60 MWp DC at rating conditions. The illustrated AC power at 14:00 is 32.6 MW under 820 W/m² with a module temperature of 48 °C. The implied output fraction relative to a linear irradiance-only reference is 32.6 / (49.6 × 0.82) ≈ 80.15%. These are selected values. No equipment efficiency, weather station reading or real installation is asserted.

The curve from 07:00 to 14:00 assumes zero earlier production. With u = elapsed time / 7 hours, P(u) = 32.6 × [sin(0.6πu) / sin(0.6π)]^1.65 MW. Its integrated energy is 151.265 MWh, displayed as 151.3 MWh. The peak earlier in the day exceeds the 14:00 value. Numbers rising during the display reveal are graphic transitions.

[Sandia PVPMC on DC arrays](https://pvpmc.sandia.gov/modeling-guide/3-dc-array-iv/) describes common string current and common parallel voltage. Four matched modules at 40 V and 15.5 A each give 160 V and 15.5 A in series. A second equal string in parallel gives 160 V and 31.0 A. This eight-module teaching circuit illustrates addition only. An actual string inverter would require a DC bus compatible with its operating window. The illustration does not size strings to feed the 800 V AC converter.

[Sandia PVPMC on array utilization](https://pvpmc.sandia.gov/modeling-guide/3-dc-array-iv/array-utilization/) describes maximum power point tracking. The normalized curve in the animation is proportional to x(1 − x¹³), with its maximum at x = (1/14)^(1/13). This is a graphic model of a changing operating point. [DOE on inverter operation](https://www.energy.gov/cmei/systems/solar-integration-inverters-and-grid-services-basics) and [Microchip on three-phase PWM](https://developerhelp.microchip.com/xwiki/bin/view/applications/motors/control-algorithms/zsm/pwm/) support the conversion sequence. The diagram uses a reduced carrier ratio to show individual pulses. The AC traces have equal amplitude and phase shifts of 0°, −120° and −240°. Each displayed cycle represents 20 ms, with playback slowed to 0.31 cycles per second. Grid following requires frequency and phase alignment.

## Network and losses

[TNB’s declared network voltages and frequency](https://www.tnb.com.my/esah/supply-application/tenaga-nasional-berhad-electricity-system) support the choice of a 50 Hz Peninsular network. The film uses a hypothetical 800 V inverter, a step to 33 kV for collection and a separate step to 132 kV for export. The transmission system also has 275 kV and 500 kV levels. Routes vary. The example returns through 132 kV → 33 kV → 11 kV → 400/230 V. The nominal line and phase values are rounded. In a balanced star system the ratio is √3. Markers show energy transfer or voltage phase, never a tracked electron from a generator to a home.

[OpenStax University Physics, Transformers](https://openstax.org/books/university-physics-volume-2/pages/15-6-transformers) explains Faraday induction, turns ratio and conductor loss. The isolated teaching example of 10 and 20 turns doubles voltage for ideal windings. It is independent of the plant transformer ratings. The [Electrical Installation Guide](https://www.electrical-installation.org/enwiki/Definition_of_reactive_power) gives the balanced three-phase real power formula. For sinusoidal steady state, RMS line-to-line voltage V, line current I and PF = 1, P = √3 VI PF. Holding receiving-end real power at 1 MW and resistance at 1 Ω per phase gives the following results.

| Line voltage | Line current | Loss per conductor, I²R | Total for three, 3I²R |
|---|---:|---:|---:|
| 11 kV | 52.4864 A | 2,754.82 W | 8,264.46 W |
| 132 kV | 4.3739 A | 19.13 W | 57.39 W |

The current ratio is 12 and the loss ratio is 144. Calculations use unrounded currents. Transformers, corona, charging current, temperature and different conductor choices would affect a real system.

## Home, adapter and battery

[Suruhanjaya Tenaga residential wiring guidelines](https://www.st.gov.my/contents/publications/guidelines_electricity/guidelines%20for%20electrical%20wiring%20in%20residential%20buildings%20.pdf) cover overcurrent and residual-current protection. The graphic shows a representative service fuse, metering, isolation, residual current protection, circuit protection and socket. An RCD senses residual current. A breaker protects a circuit from overload and short circuit. The [EIA electricity measurement guide](https://www.eia.gov/energyexplained/electricity/measuring-electricity.php) distinguishes kW from kWh. The animated one-hour trace integrates to 1.20 kWh.

[TI application note SNVAA33](https://www.ti.com/lit/an/snvaa33/snvaa33.pdf) illustrates filtering, rectification, isolated high-frequency conversion and output regulation. The [USB-IF Power Delivery overview](https://www.usb.org/usb-charger-pd) and [negotiation sequence](https://www.usb.org/sites/default/files/D2T2-1%20-%20USB%20Power%20Delivery.pdf) inform the offer and request diagram. A compatible 9 V, 2.22 A contract allows up to 19.98 W under the example assumptions. This is an adapter limit. Actual battery power depends on the phone, charging state, system load, losses and controls.

[TI single-cell charge management example](https://www.ti.com/lit/ds/symlink/bq25630.pdf) shows the role of the device-side controller. [DOE’s KOREPlex battery basics appendix](https://www.energy.gov/sites/default/files/2023-09/KORE_PowerEA_Sept%202023%20Appendices.pdf) describes ion transport and the external circuit. During charging, lithium ions move internally toward the negative electrode while the external charger removes electrons from the positive electrode and supplies them to the negative electrode. The display stays at 1% when the cable connects.
