~~~~~~~~~~~~~~~~~~~~~~~~
Solar System Simulation:
~~~~~~~~~~~~~~~~~~~~~~~~
The are three main files in my program:

1. Particle.py. This file runs the particle class for objects in my simulation.

2. Planets.py. This file contains Ephemeris data, and a "Planets" class that relies upon Particle.py to create planets of the solar system.

3. Simulation.py. This is the file that must be run to create a simulation. It imports the other two files to do this.

My program will save the data generated to a file named "SimulationData.npy", and read from this when
showing the results of the simulation and how it abides with conservation laws.
Additionally, it relies upon Numpy, Astropy, and MatplotLib to run as expected.
It will import these when the simulation file is run, so enable an internet connection if your device does not initially have these.
This also relies on JPL Ephemeris data and Spiceypy, both of which must be also be downloaded beforehand via the command prompt.

~~~~~~~~~~~~~~~~~~~~~
Instructions for use:
~~~~~~~~~~~~~~~~~~~~~

My program will initially ask for a starting date in the form of "YYYY-MM-DD HH:MM:SS" It will ask you to input each part of this
separately. This code is then used to extract a date from Astropy, and thus can only accept integer values.

After this, it will ask for a time range and time step to be input. If you wish to input a value in years, simply type "years",
lowercase and with no spaces, after your input value. Again, only integer values are accepted here.

Following this, you can choose one of the three integrating algorithms for the simulation by inputting an integer from 1 to 3.
These assign the Euler, Euler-Cromer and Verlet methods respectively, in corresponding order from least to most accurate, and
from least to most computationally sophisticated.

The final step is to choose a set of objects to simulate. The default is all the main planets in the Solar System, Pluto and the Sun.
If you wish to run this, you can type "y", or type "n" if you want to edit the simulation.
If the edit option is chosen, the user can choose to run from 3 presets: one is the default, another includes an approximation of 
the hypothesised "Planet Nine", and the final one is a two-body simulation of the Earth and Moon.
Alternatively, one can also customise the simulation by adding objects using custom or ephemeris data. The option to add any
custom objects into the default simulation is provided, or the user can start afresh.

The simulation will then run and produce the following:

1. A 3D representation of the orbits in the chosen system.

2. A graph showing linear energy conservation.

3. A graph showing the conservation of angular energy. (Separate from the linear energy due to the larger magnitudes in values.)

4. A graph showing the conservation of linear momentum.

5. A graph showing the connection of angular momentum. (Separate from the linear momentum due to the larger magnitudes in values.)

It will also show the % error in these values by comparing the start and ending values of them in the simulation.
As explained in the report, these % errors have an inherent inaccuracy as the energy and momentum of the total simulation will
oscillate. A more accurate alternative is explained and carried out to show this, by referring to ephemeris data instead.
If the default system is chosen, the time period and Semi-Major Axis of the Earth will also be shown - this provides a more
precise metric of accuracy that is easily discernable at a glance.

I hope this explains everything. Thank you for reading. 