# Cambridge IGCSE Physics 0625 - syllabus change register

Built 2026-12-14 from the official Cambridge booklets, objective by objective (pipeline/topics_register.py ->
syllabus/0625/change_register.json). Use it to decide old vs current: never guess.

## Versions and what is verified

| Exam years | Booklets checked | Content |
| --- | --- | --- |
| 2002-2010 | none yet (not found online in a form we can download) | assumed = 2011, NOT verified |
| 2011 | 2011 booklet | E1 list (234 objectives) |
| 2012-2015 | none yet | assumed = 2011, NOT verified |
| 2016-2022 | 2016-18, 2019, 2020-21, 2022 (word-compared: same content) | E2 list (289 objectives) |
| 2023-2029 | 2023-25, 2026-28, 2029 (word-compared: same content) | E3 = current (324 objectives) |

Cambridge's own change notes: 2016 - 'capacitors and transistors' and 'cathode rays and the oscilloscope'
deleted, momentum added, material moved between Core and Supplement. 2023 - digital electronics, gas laws,
measurement of temperature, barometers / manometers, thermal capacity removed; absolute temperature, EM
communications, kWh, space physics added; 'other sections have had learning objectives added and removed'
(not listed by Cambridge - found below by comparing every objective).

## No longer written, but implied by the current syllabus = CURRENT (Dhruv 2026-12-15)

A student of the current syllabus can answer these, so old questions on them count as current and are tagged with the current objectives. A part that also needs truly removed content (below) stays old.

| Old objective | Old wording | Current objectives | Why |
| --- | --- | --- | --- |
| E2:1.3.S1 | Demonstrate an understanding that mass is a property that ‘resists’ change in motion | 1.3.1, 1.5.1.11 | mass resisting change in motion follows from F = ma |
| E2:1.5.1.S1 | State Hooke’s Law and recall and use the expression F = k x, where k is the spring constant | 1.5.1.9, 1.5.1.10 | Hooke's law statement = proportionality up to the limit of proportionality, k = F/x |
| E2:1.7.1.S3 | Explain that in any event or process the energy tends to become more spread out among the objects and surround | 1.7.3.3, 1.7.1.6 | energy spreading out = wasted energy (efficiency, Sankey diagrams) |
| E2:1.7.2.C2 | Give advantages and disadvantages of each method in terms of renewability, cost, reliability, scale and enviro | 1.7.3.2 | 'cost' as one more advantage / disadvantage of an energy resource |
| E2:2.1.2.S2 | Explain pressure in terms of the change of momentum of the particles striking the walls creating a force | 2.1.2.7, 1.6.4 | gas pressure from change of momentum = force from colliding particles, F = change in momentum / time |
| E2:2.2.4.C2 | State the meaning of melting point and boiling point | 2.2.3.1, 2.2.3.2 | meaning of melting / boiling point = melting / boiling at constant temperature |
| E2:3.2.2.S4 | Describe and explain the action of optical fibres particularly in medicine and communications technology | 3.2.2.9, 3.2.2.5 | optical fibres: total internal reflection and their use |
| E2:3.3.C3 | Describe typical properties and uses of radiations in all the different regions of the electromagnetic spectru | 3.3.3, 3.3.4, 3.3.2 | typical properties of EM regions: same speed, uses, harmful effects |
| E2:3.4.S2 | State typical values of the speed of sound in gases, liquids and solids | 3.4.5, 3.4.11 | speed of sound in liquids / solids: faster than in gases (order of size) |
| E2:4.1.C8 | Distinguish between the design and use of permanent magnets and electromagnets | 4.1.3, 4.1.9 | design of permanent magnets vs electromagnets: steel vs soft iron, their uses |
| E2:4.3.1.C1 | Draw and interpret circuit diagrams containing sources, switches, resistors (fixed and variable), heaters, the | 4.3.1.1 | galvanometer = a sensitive current meter in a circuit diagram |
| E2:4.3.3.C2 | Describe the action of thermistors and light- dependent resistors and show understanding of their use as input | 4.3.1.1 | thermistor / LDR as input sensors = how these components behave |
| E2:4.3.3.S1 | Describe the action of a diode and show understanding of its use as a rectifier | 4.2.4.4, 4.3.1.2 | diode as a rectifier: a diode lets current through one way only (I-V graph) |
| E2:4.3.3.S2 | Recognise and show understanding of circuits operating as light-sensitive switches and temperature-operated al | 4.3.3.2, 4.3.1.1, 4.5.3.3 | light-sensitive switch / temperature alarm with a relay: potential divider with thermistor or LDR, relay |
| E2:4.6.5.S2 | Describe an experiment to show the corresponding force on beams of charged particles | 4.5.4.3 | force on beams of charged particles |
| E1:1.6(a).C2 | Give examples of energy in different forms, including kinetic, gravitational, chemical, strain, nuclear, inter | 1.7.1.1, 1.7.1.2 | energy 'forms' electrical, light, sound = transfers by electrical current and waves |
| E1:4.1.C3 | Distinguish between ferrous and non-ferrous materials | 4.1.4 | ferrous / non-ferrous = magnetic / non-magnetic materials |

## Content NOT in the current syllabus (old questions on it are marked off-syllabus)

### In the syllabus up to 2015, removed in 2016

| Old objective | Content | Section |
| --- | --- | --- |
| E1:4.3(c).C3 | Describe the action of a capacitor as an energy store and show understanding of its use in time- delay circuits | 4.3(c) Action and use of circuit components |
| E1:4.3(c).S2 | Describe the action of a transistor as an electrically operated switch and show understanding of its use in switching circuits | 4.3(c) Action and use of circuit components |
| E1:4.3(d).S2 | State that logic gates are circuits containing transistors and other components | 4.3(d) Digital electronics |
| E1:4.6(a).C1 | Describe the production and detection of cathode rays | 4.6(a) Cathode rays |
| E1:4.6(a).C2 | Describe their deflection in electric fields | 4.6(a) Cathode rays |
| E1:4.6(a).C3 | State that the particles emitted in thermionic emission are electrons | 4.6(a) Cathode rays |
| E1:4.6(b).S1 | Describe (in outline) the basic structure and action of a cathode-ray oscilloscope (detailed circuits are not required) | 4.6(b) Simple treatment of cathode-ray oscilloscope |
| E1:4.6(b).S2 | Use and describe the use of a cathode-ray oscilloscope to display waveforms | 4.6(b) Simple treatment of cathode-ray oscilloscope |

### In the syllabus up to 2022, removed in 2023

| Old objective | Content | Section |
| --- | --- | --- |
| E2:1.1.S1 | Understand that a micrometer screw gauge is used to measure very small distances | 1.1 Length and time |
| E2:1.8.C3 | Describe the simple mercury barometer and its use in measuring atmospheric pressure | 1.8 Pressure |
| E2:1.8.C5 | Use and describe the use of a manometer 2 Thermal physics | 1.8 Pressure |
| E2:2.2.2.C1 | Appreciate how a physical property that varies with temperature may be used for the measurement of temperature, and state examples of such properties | 2.2.2 Measurement of temperature |
| E2:2.2.2.C2 | Recognise the need for and identify fixed points | 2.2.2 Measurement of temperature |
| E2:2.2.2.C3 | Describe and explain the structure and action of liquid-in-glass thermometers | 2.2.2 Measurement of temperature |
| E2:2.2.2.S1 | Demonstrate understanding of sensitivity, range and linearity | 2.2.2 Measurement of temperature |
| E2:2.2.2.S2 | Describe the structure of a thermocouple and show understanding of its use as a thermometer for measuring high temperatures and those that vary rapidl | 2.2.2 Measurement of temperature |
| E2:2.2.2.S3 | Describe and explain how the structure of a liquid-in-glass thermometer relates to its sensitivity, range and linearity | 2.2.2 Measurement of temperature |
| E2:2.2.3.C2 | Show an understanding of what is meant by the thermal capacity of a body | 2.2.3 Thermal capacity (heat capacity) |
| E2:2.2.3.S2 | Recall and use the equation thermal capacity = mc | 2.2.3 Thermal capacity (heat capacity) |
| E2:2.2.4.S2 | Use the terms latent heat of vaporisation and latent heat of fusion and give a molecular interpretation of latent heat | 2.2.4 Melting and boiling |
| E2:2.2.4.S3 | Define specific latent heat | 2.2.4 Melting and boiling |
| E2:2.2.4.S4 | Describe an experiment to measure specific latent heats for steam and for ice | 2.2.4 Melting and boiling |
| E2:2.2.4.S5 | Recall and use the equation energy = ml | 2.2.4 Melting and boiling |
| E2:4.1.C4 | Describe methods of magnetisation, to include stroking with a magnet, use of direct current (d.c.) in a coil and hammering in a magnetic field | 4.1 Simple phenomena of magnetism |
| E2:4.1.S2 | Describe methods of demagnetisation, to include hammering, heating and use of alternating current (a.c.) in a coil | 4.1 Simple phenomena of magnetism |
| E2:4.2.1.S5 | Give an account of charging by induction | 4.2.1 Electric charge |
| E2:4.4.S2 | Describe the action of NOT, AND, OR, NAND and NOR gates | 4.4 Digital electronics |
| E2:4.4.S3 | Recall and use the symbols for logic gates | 4.4 Digital electronics |
| E2:4.4.S4 | Design and understand simple digital circuits combining several logic gates | 4.4 Digital electronics |
| E2:4.4.S5 | Use truth tables to describe the action of individual gates and simple combinations of gates | 4.4 Digital electronics |

### Partly removed (the objective stays, one piece went)

| Old objective | What went | Still current as |
| --- | --- | --- |
| E1:1.1.S1 (2016) | kept: a mechanical device for small distances (now named: micrometer screw gauge). Gone: "use and describe the use of" the method - new only requires understanding that a | E2:1.1.C3 E2:1.1.S1 |
| E1:1.5(e).S2 (2016) | gone: general graphical addition of vectors ("add vectors", not limited to two); new only "resultant of two vectors" (old S3 already said that) | E2:1.5.5.S3 |
| E1:4.3(a).S1 (2016) | diodes kept; gone: "transistors" in circuit diagrams | E2:4.3.1.S1 |
| E1:4.3(c).S3 (2016) | light-sensitive switches and temperature-operated alarms using a relay kept; gone: "or a transistor" | E2:4.3.3.S2 |
| E1:4.3(d).S5 (2016) | recall and use of logic gate symbols kept; gone: the stated requirement to use American ANSI Y32.14 symbols (2022 gives gate symbols only in its Appendix symbol list) | E2:4.4.S3 |
| E2:1.5.5.S3 | gone: graphical resultant of two vectors at angles other than 90 degrees, and of vectors other than forces or velocities; kept: two vectors at right angles (forces/veloci | 1.1.7 |

## Added content

### New in 2023 (current objectives with no 2016-2022 equivalent)

- **1.5.1 Effects of forces**
  - 1.5.1.7: Know that friction (drag) acts on an object moving through a liquid
- **1.7.3 Energy resources**
  - 1.7.3.6: Know that research is being carried out to investigate how energy released by nuclear fusion can be used to produce electrical energy on a l
- **2.1.3 Gases and the absolute scale of temperature**
  - 2.1.3.2: Convert temperatures between kelvin and degrees Celsius; recall and use the equation T (in K) = θ (in °C) + 273
- **2.3.1 Conduction**
  - 2.3.1.3: Describe, in terms of particles, why thermal conduction is bad in gases and most liquids
  - 2.3.1.4: Know that there are many solids that conduct thermal energy better than thermal insulators but do so less well than good thermal conductors
- **2.3.3 Radiation**
  - 2.3.3.4: Know that for an object to be at a constant temperature it needs to transfer energy away from the object at the same rate that it receives e
  - 2.3.3.5: Know what happens to an object if the rate at which it receives energy is less or more than the rate at which it transfers energy away from 
  - 2.3.3.6: Know how the temperature of the Earth is affected by factors controlling the balance between incoming radiation and radiation emitted from t
- **3.2.3 Thin lenses**
  - 3.2.3.8: Describe the use of converging and diverging lenses to correct long-sightedness and short- sightedness
- **3.3 Electromagnetic spectrum**
  - 3.3.9: Know that a sound can be transmitted as a digital or analogue signal
  - 3.3.10: Explain the benefits of digital signalling including increased rate of transmission of data and increased range due to accurate signal regen
- **3.4 Sound**
  - 3.4.12: Describe the uses of ultrasound in non- destructive testing of materials, medical scanning of soft tissue and sonar including calculation of
- **4.1 Simple phenomena of magnetism**
  - 4.1.5: Describe a magnetic field as a region in which a magnetic pole experiences a force
- **4.2.5 Electrical energy and electrical power**
  - 4.2.5.4: Define the kilowatt-hour (kW h) and calculate the cost of using electrical appliances where the energy unit is the kW h
- **4.3.3 Action and use of circuit components**
  - 4.3.3.3: Recall and use the equation for two resistors used as a potential divider R1 R2 V1 V2 =
- **4.4 Electrical safety**
  - 4.4.2: Know that a mains circuit consists of a live wire (line wire), a neutral wire and an earth wire and explain why a switch must be connected t
- **5.1.1 The atom**
  - 5.1.1.2: Know how atoms may form positive ions by losing electrons or form negative ions by gaining electrons
- **5.2.1 Detection of radioactivity**
  - 5.2.1.4: Use count rate measured in counts / s or counts / minute
- **5.2.3 Radioactive decay**
  - 5.2.3.3: Know that isotopes of an element may be radioactive due to an excess of neutrons in the nucleus and/or the nucleus being too heavy
- **6.1.1 The Earth**
  - 6.1.1.1: Know that the Earth is a planet that rotates on its axis, which is tilted, once in approximately 24 hours, and use this to explain observati
  - 6.1.1.2: Know that the Earth orbits the Sun once in approximately 365 days and use this to explain the periodic nature of the seasons
  - 6.1.1.3: Know that it takes approximately one month for the Moon to orbit the Earth and use this to explain the periodic nature of the Moon’s cycle o
  - 6.1.1.4: Define average orbital speed from the equation v = 2π r T where r is the average radius of the orbit and T is the orbital period; recall and
- **6.1.2 The Solar System**
  - 6.1.2.1: Describe the Solar System as containing: (a) one star, the Sun (b) the eight named planets and know their order from the Sun (c) minor plane
  - 6.1.2.2: Know that, in comparison to each other, the four planets nearest the Sun are rocky and small and the four planets furthest from the Sun are 
  - 6.1.2.3: Know that the strength of the gravitational field (a) at the surface of a planet depends on the mass of the planet (b) around a planet decre
  - 6.1.2.4: Calculate the time it takes light to travel a significant distance such as between objects in the Solar System
  - 6.1.2.5: Know that the Sun contains most of the mass of the Solar System and this explains why the planets orbit the Sun
  - 6.1.2.6: Know that the force that keeps an object in orbit around the Sun is the gravitational attraction of the Sun
  - 6.1.2.7: Know that planets, minor planets and comets have elliptical orbits, and recall that the Sun is not at the centre of the elliptical orbit, ex
  - 6.1.2.8: Analyse and interpret planetary data about orbital distance, orbital duration, density, surface temperature and uniform gravitational field 
  - 6.1.2.9: Know that the strength of the Sun’s gravitational field decreases and that the orbital speeds of the planets decrease as the distance from t
  - 6.1.2.10: Know that an object in an elliptical orbit travels faster when closer to the Sun and explain this using the conservation of energy
- **6.2.1 The Sun as a star**
  - 6.2.1.1: Know that the Sun is a star of medium size, consisting mostly of hydrogen and helium, and that it radiates most of its energy in the infrare
- **6.2.2 Stars**
  - 6.2.2.1: State that: (a) galaxies are each made up of many billions of stars (b) the Sun is a star in the galaxy known as the Milky Way (c) other sta
  - 6.2.2.2: Know that one light-year is equal to 9.5 × 1015 m
  - 6.2.2.3: Describe the life cycle of a star: (a) a star is formed from interstellar clouds of gas and dust that contain hydrogen (b) a protostar is an
- **6.2.3 The Universe**
  - 6.2.3.1: Know that the Milky Way is one of many billions of galaxies making up the Universe and that the diameter of the Milky Way is approximately 1
  - 6.2.3.2: Describe redshift as an increase in the observed wavelength of electromagnetic radiation emitted from receding stars and galaxies
  - 6.2.3.3: Know that the light emitted from distant galaxies appears redshifted in comparison with light emitted on the Earth
  - 6.2.3.4: Know that redshift in the light from distant galaxies is evidence that the Universe is expanding and supports the Big Bang Theory
  - 6.2.3.5: Know that microwave radiation of a specific frequency is observed at all points in space around us and is known as cosmic microwave backgrou
  - 6.2.3.6: Explain that the CMBR was produced shortly after the Universe was formed and that this radiation has been expanded into the microwave region
  - 6.2.3.7: Know that the speed v at which a galaxy is moving away from the Earth can be found from the change in wavelength of the galaxy’s starlight d
  - 6.2.3.8: Know that the distance d of a far galaxy can be determined using the brightness of a supernova in that galaxy
  - 6.2.3.9: Define the Hubble constant H0 as the ratio of the speed at which the galaxy is moving away from the Earth to its distance from the Earth; re
  - 6.2.3.10: Know that the current estimate for H0 is 2.2 × 10–18 per second
  - 6.2.3.11: Know that the equation d v = / 1 H0 represents an estimate for the age of the Universe and that this is evidence for the idea that all the m

### New in 2016 (2016-2022 objectives with no 2011 equivalent)

- E2:1.2.S7 (1.2 Motion): Understand deceleration as a negative acceleration
- E2:1.3.C3 (1.3 Mass and weight): Distinguish between mass and weight
- E2:1.3.C4 (1.3 Mass and weight): Recall and use the equation W = mg
- E2:1.4.C4 (1.4 Density): Predict whether an object will float based on density data
- E2:1.5.1.C5 (1.5.1 Effects of forces): Recognise that if there is no resultant force on a body it either remains at rest or continues at constant speed in a straight line
- E2:1.5.1.C6 (1.5.1 Effects of forces): Understand friction as the force between two surfaces which impedes motion and results in heating
- E2:1.5.1.C7 (1.5.1 Effects of forces): Recognise air resistance as a form of friction
- E2:1.5.2.C2 (1.5.2 Turning effect): Understand that increasing force or distance from the pivot increases the moment of a force
- E2:1.6.S1 (1.6 Momentum): Understand the concepts of momentum and impulse
- E2:1.6.S2 (1.6 Momentum): Recall and use the equation momentum = mass × velocity, p = mv
- E2:1.6.S3 (1.6 Momentum): Recall and use the equation for impulse Ft = mv – mu
- E2:1.6.S4 (1.6 Momentum): Apply the principle of the conservation of momentum to solve simple problems in one dimension
- E2:1.7.1.S2 (1.7.1 Energy): Apply the principle of conservation of energy to examples involving multiple stages
- E2:1.7.1.S3 (1.7.1 Energy): Explain that in any event or process the energy tends to become more spread out among the objects and surroundings (dissipated)
- E2:1.7.2.S1 (1.7.2 Energy resources): Understand that the Sun is the source of energy for all our energy resources except geothermal, nuclear and tidal
- E2:2.1.2.S2 (2.1.2 Molecular model): Explain pressure in terms of the change of momentum of the particles striking the walls creating a force
- E2:2.2.3.S1 (2.2.3 Thermal capacity (heat capacity)): Give a simple molecular account of an increase in internal energy
- E2:2.2.3.S2 (2.2.3 Thermal capacity (heat capacity)): Recall and use the equation thermal capacity = mc
- E2:2.2.3.S3 (2.2.3 Thermal capacity (heat capacity)): Define specific heat capacity
- E2:2.2.3.S5 (2.2.3 Thermal capacity (heat capacity)): Recall and use the equation change in energy = mc∆T
- E2:2.2.4.S3 (2.2.4 Melting and boiling): Define specific latent heat
- E2:2.2.4.S5 (2.2.4 Melting and boiling): Recall and use the equation energy = ml
- E2:2.3.3.C2 (2.3.3 Radiation): Recognise that thermal energy transfer by radiation does not require a medium
- E2:2.3.3.S2 (2.3.3 Radiation): Show understanding that the amount of radiation emitted also depends on the surface temperature and surface area of a body
- E2:3.1.C1 (3.1 General wave properties): Demonstrate understanding that waves transfer energy without transferring matter
- E2:3.1.S3 (3.1 General wave properties): Describe how wavelength affects diffraction at an edge
- E2:3.2.2.S3 (3.2.2 Refraction of light): Recall and use n = 1 sin c
- E2:3.2.3.C4 (3.2.3 Thin converging lens): Describe the nature of an image using the terms enlarged/same size/diminished and upright/ inverted
- E2:3.4.C4 (3.4 Sound): Show an understanding of the term ultrasound
- E2:4.1.S1 (4.1 Simple phenomena of magnetism): Explain that magnetic forces are due to interactions between magnetic fields
- E2:4.2.1.C4 (4.2.1 Electric charge): State that charging a body involves the addition or removal of electrons
- E2:4.2.2.C3 (4.2.2 Current): State that current in metals is due to a flow of electrons
- E2:4.2.4.S1 (4.2.4 Potential difference): Recall that 1 V is equivalent to 1 J / C
- E2:4.2.5.S1 (4.2.5 Resistance): Sketch and explain the current–voltage characteristic of an ohmic resistor and a filament lamp
- E2:4.2.6.C1 (4.2.6 Electrical working): Understand that electric circuits transfer energy from the battery or power source to the circuit components then into the surroundings
- E2:4.3.2.S1 (4.3.2 Series and parallel circuits): Calculate the combined e.m.f. of several sources in series
- E2:4.4.S5 (4.4 Digital electronics): Use truth tables to describe the action of individual gates and simple combinations of gates
- E2:4.5.C4 (4.5 Dangers of electricity): Explain the benefits of earthing metal cases
- E2:4.6.1.S2 (4.6.1 Electromagnetic induction): State and use the relative directions of force, field and induced current
- E2:4.6.2.C1 (4.6.2 a.c. generator): Distinguish between d.c. and a.c.
- E2:4.6.2.S3 (4.6.2 a.c. generator): Relate the position of the generator coil to the peaks and zeros of the voltage output
- E2:4.6.3.C3 (4.6.3 Transformer): Understand the terms step-up and step-down
- E2:4.6.4.S2 (4.6.4 The magnetic effect of a current): State that the direction of a magnetic field line at a point is the direction of the force on the N pole of a magnet at that point
- E2:5.1.2.C2 (5.1.2 Nucleus): State the charges of protons and neutrons
- E2:5.2.4.S1 (5.2.4 Half-life): Calculate half-life from data or decay curves from which background radiation has not been subtracted
- E2:5.2.5.C1 (5.2.5 Safety precautions): Recall the effects of ionising radiations on living things

## How this was made (repeat it for a new syllabus)
1. Word-compare every booklet of an era (same content -> one list).
2. Parse each era's objectives (syllabus/0625/changes/E1_2011_objectives.txt, E2_2016-2022_objectives.txt;
   current: objectives_E3.json). Bullet counts checked against the PDF.
3. Two independent mappings per step, both directions (changes/E12_A, E12_B, E23_A, E23_B; brief BRIEF_map.md).
4. Claude settles every difference (changes/resolve.py lists each decision and its reason).
5. pipeline/topics_register.py builds this file and change_register.json.

