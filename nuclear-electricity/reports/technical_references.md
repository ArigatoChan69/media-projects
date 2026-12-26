# Technical References & Engineering Accuracy Report
**Project:** THE JOURNEY OF ELECTRICITY (*Dari Sekecil Atom Hingga Menerangi Dunia*)

## 1. Educational Scope & Fictional Station Disclaimer
The nuclear power station depicted in this documentary is a **fictional educational Pressurized Water Reactor (PWR)** connected to a simplified electrical transmission and distribution network inspired by Peninsular Malaysia. It is explicitly labelled on-screen (*"Simulasi pendidikan • Loji rekaan"*) and does not represent an existing Malaysian nuclear power plant.

## 2. Nuclear Reactor & Thermodynamic Accuracy
- **Nuclear Fission (U-235):** Thermal neutron absorption by Uranium-235 splits the nucleus into lighter fission fragments, releasing thermal energy and additional neutrons to sustain a controlled chain reaction. Normal reactor operation is depicted as steady controlled heat generation—never as an explosion or glowing green liquid.
- **Three Physically Separated Water Circuits (PWR):**
  1. **Primary Coolant Circuit:** Pressurized liquid water removes heat from the reactor core and transfers it through the steam generator U-tube walls. It **never** enters the steam turbine.
  2. **Secondary Steam Circuit:** Separated water boils into high-pressure steam, expands through multi-stage high/low-pressure turbine blades, and is condensed back into liquid water in the condenser for recirculation.
  3. **Condenser Cooling Water Circuit:** Rejects waste heat from the condenser; cooling tower plumes are depicted as clean water vapour, never smoke from burning nuclear fuel.

## 3. Electrical Power Systems Accuracy (Peninsular Malaysia 50 Hz Grid)
- **Electromagnetic Induction:** The turbine shaft drives a synchronous generator rotor; the rotating magnetic field induces 3-phase alternating voltage (120° electrical phase separation) at **50 Hz** in the stator windings.
- **Illustrative Voltage Progression:**
  - Generator Output: **20 kV** (representative example)
  - Generator Step-Up Transformer: **20 kV → 275 kV** (transmission)
  - Peninsular Malaysia Transmission Grid Levels Cited: **132 kV, 275 kV, 500 kV**
  - Grid Substations (Step-Down): **275 kV → 132 kV → 33 kV** (across successive substations with circuit breakers and protection systems)
  - Distribution Network: **33 kV → 11 kV → 400/230 V**
  - Low-Voltage Consumer Supply: **400 V** phase-to-phase (3-phase), **230 V** phase-to-neutral (single-phase)
  - Large Industrial Consumers: Representative **11 kV** incoming customer supply stepped down via customer-owned transformer to **400 V** 3-phase machinery.
  - Smartphone Charging: **230 V AC → 5 V DC** (*labelled as an example*, since USB-PD/QC protocols vary).
- **Power Loss Physics (`P_loss = I²R`):**
  - Transformers change AC voltage and current inversely (neglecting small losses); they do not create additional electrical energy and do not alter the 50 Hz grid frequency.
  - For a fixed real power transfer at a given power factor, increasing voltage by 10× reduces line current to 1/10, reducing resistive conductor losses (`I²R`) to **1/100 (1%)** for constant conductor resistance.
- **The Energy Thread:** Visually represents energy transfer and conversion across forms (nuclear → thermal → mechanical → electrical → end-use) and is explicitly never described as a single electron travelling from the power station to a home.

## 4. Authoritative Primary Sources
1. **U.S. Nuclear Regulatory Commission (NRC)** — *Pressurized Water Reactors (PWR)*:
   https://www.nrc.gov/reactors/power/pwrs
2. **Tenaga Nasional Berhad (TNB)** — *Electricity Supply Application Handbook (ESAH) — TNB Electricity System*:
   https://www.tnb.com.my/esah/supply-application/tenaga-nasional-berhad-electricity-system
