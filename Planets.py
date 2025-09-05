import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from Particle import Particle
from astropy.coordinates import get_body_barycentric_posvel
from spiceypy import sxform, mxvg
from astropy.time import Time

"""
This is the file where both the code for choosing a start time, and for creating planets for the simulation is run.
The start time is coded in this file due to how it's directly referenced when finding the starting positions and velocities
of objects from ephemeris data.

Further below, there are two separate classes. One for the planets within the Solar System and the presets, and another for when/if
the user wishes to generate their own objects, either from ephemeris data, or from custom variables.
"""

# This loop re-runs until a sufficient input year is chosen, which is then inputed in the astropy.time function.
while True:
    Timeyear = input("Please enter a start year (e.g. 2004): ")
    try:
        Timeyear = int(Timeyear)
        break
    except ValueError:
        print("That's not in the correct format, sorry. Please try again.")

print(f"You entered the year: {Timeyear}")
# This loop re-runs until a sufficient input month is chosen, which is then inputed in the astropy.time function.
while True:
    Timemonth = input("Please enter a start month (e.g. type 12 for December): ")
    try:
        Timemonth = int(Timemonth)
        if 1 <= int(Timemonth) <= 12:
            break
        else:
            print("That is not a valid month, sorry. Please try again.")
    except ValueError:
        print("That's not in the correct format, sorry. Please try again.")

print(f"You entered the month: {Timemonth}")

# This small function is used to confirm if the input year is not a leap year, and if so allows the 29th February to be
# input as a starting day. A leap year can be defined as true when either it can be directly divided by 400, or by 4.
def leapyr(n):
    if n % 400 == 0:
        return True
    if n % 100 == 0:
        return False
    if n % 4 == 0:
        return True
    return False 

# This loop re-runs until a sufficient input day is chosen, which is then inputed in the astropy.time function.
while True:
    Timeday = input("Please enter a start day (e.g. 26): ")
    try:
        Timeday = int(Timeday)
        if Timemonth in {4, 6, 9, 11}:
            maxdays = 30 # 30 days have November, April, June and September...
        elif int(Timemonth) in {1,3,5,7,9,10,12}:
            maxdays = 31 # All the rest have 31, except...
        elif Timemonth == 2:  # February which has 29 every year...
            maxdays = 29 if leapyr(Timeyear) else 28 # Or 28 on every leap year.
        else:
            raise ValueError("Invalid month detected.")
        
        if 1 <= Timeday <= maxdays:
            break # Marks the input day as correct and proceeds.
        else: # Otherwise, brings up an error message, and repeats again.
            print(f"Day must be between 1 and {maxdays}. Please try again.")
    except ValueError: # Back-up error message.
        print("That's not in the correct format, sorry. Please try again.")

print(f"You entered the day: {Timeday}")
# This loop re-runs until a sufficient input time is chosen, which is then inputed in the astropy.time function.
while True:
    Timespecific = input("Please enter a starting hour (Must be in the format HH:MM:SS.S): ")
    parts = Timespecific.split(":") # Splits the input into three parts, between each colon.
    if len(parts) != 3:  # Verifies that only 3 parts of the input were given, prints the message below if not.
        print("That's not in the correct format, sorry. Please try again.")
        continue
    try:
        # Validates that only hours between 0 and 23 were inserted.
        hours = int(parts[0])
        if not (0 <= hours < 24):
            print("Hours must be between 00 and 23. Please try again.")
            continue
        # Validates that only minutes between 0 and 59 were inserted.
        minutes = int(parts[1])
        if not (0 <= minutes < 60):
            print("Minutes must be between 00 and 59. Please try again.")
            continue
        
        # Validate pnly seconds between 0 and 59.9 recurring were inserted. Astropy allows float seconds as inputs,
        # hence the replacement of int(...) with float(...).
        seconds = float(parts[2])
        if not (0 <= seconds < 60):
            print("Seconds must be between 00 and 59.999. Please try again.")
            continue

        # If all checks pass, it breaks the loop and assigns the input value as the starting time of the simulation.
        break
    except ValueError:
        print("That's not in the correct format, sorry. Please try again.")
# Print statement to verify the starting time for the user.
print(f"You entered the specific time: {Timespecific}")
TotalTime = str(f"{Timeyear}-{Timemonth}-{Timeday} {Timespecific}")
print(f"You have chosen the time {TotalTime}.")
# Sets the astropy start time equal to this.
t = Time(TotalTime, scale="tdb")

"""
This is the class containing all the code that defines the initial parameters of the default planets in the simulation program.
This refers to the Particle Class defined earlier in the Particle.py file of the program; thus, if the Particle.py
file is unavailable, this class (and the overall Planets.py file) will cease to function.

The starting conditions of the planet objects are updated iteratively using functions in the Particle Class, which are called
in Simulation.py when the simulation runs. The input variables of "name", "position", "velocity", "acceleration", "mass",
and "radius" are all defined here for the default objects in the Solar System.

"""
class Planets:

    # The initial positions and velocities of the objects are defined here, using the starting time defined by the user
    # and ephemeris data from NASA's JPL.
    pos1, vel1 = get_body_barycentric_posvel("sun", t, ephemeris="jpl")
    pos2, vel2 = get_body_barycentric_posvel("mercury", t, ephemeris="jpl")
    pos3, vel3 = get_body_barycentric_posvel("venus", t, ephemeris="jpl")
    pos4, vel4 = get_body_barycentric_posvel("earth", t, ephemeris="jpl")
    pos5, vel5 = get_body_barycentric_posvel("moon", t, ephemeris="jpl")
    pos6, vel6 = get_body_barycentric_posvel("mars", t, ephemeris="jpl")
    pos7, vel7 = get_body_barycentric_posvel("jupiter", t, ephemeris="jpl")
    pos8, vel8 = get_body_barycentric_posvel("saturn", t, ephemeris="jpl")
    pos9, vel9 = get_body_barycentric_posvel("uranus", t, ephemeris="jpl")
    pos10, vel10 = get_body_barycentric_posvel("neptune", t, ephemeris="jpl")
    pos11, vel11 = get_body_barycentric_posvel("pluto", t, ephemeris="jpl")
    # These initial parameters are transformed into metres and metres per second, for consistency.
    # There are 11 state vectors here for each of the 11 main objects in the initial system.
    statevec1 = [
        pos1.xyz[0].to("m").value,
        pos1.xyz[1].to("m").value,
        pos1.xyz[2].to("m").value,
        vel1.xyz[0].to("m/s").value,
        vel1.xyz[1].to("m/s").value,
        vel1.xyz[2].to("m/s").value, ]
    statevec2 = [
        pos2.xyz[0].to("m").value,
        pos2.xyz[1].to("m").value,
        pos2.xyz[2].to("m").value,
        vel2.xyz[0].to("m/s").value,
        vel2.xyz[1].to("m/s").value,
        vel2.xyz[2].to("m/s").value, ]
    statevec3 = [
        pos3.xyz[0].to("m").value,
        pos3.xyz[1].to("m").value,
        pos3.xyz[2].to("m").value,
        vel3.xyz[0].to("m/s").value,
        vel3.xyz[1].to("m/s").value,
        vel3.xyz[2].to("m/s").value, ]
    statevec4 = [
        pos4.xyz[0].to("m").value,
        pos4.xyz[1].to("m").value,
        pos4.xyz[2].to("m").value,
        vel4.xyz[0].to("m/s").value,
        vel4.xyz[1].to("m/s").value,
        vel4.xyz[2].to("m/s").value, ]
    statevec5 = [
        pos5.xyz[0].to("m").value,
        pos5.xyz[1].to("m").value,
        pos5.xyz[2].to("m").value,
        vel5.xyz[0].to("m/s").value,
        vel5.xyz[1].to("m/s").value,
        vel5.xyz[2].to("m/s").value, ]
    statevec6 = [
        pos6.xyz[0].to("m").value,
        pos6.xyz[1].to("m").value,
        pos6.xyz[2].to("m").value,
        vel6.xyz[0].to("m/s").value,
        vel6.xyz[1].to("m/s").value,
        vel6.xyz[2].to("m/s").value, ]
    statevec7 = [
        pos7.xyz[0].to("m").value,
        pos7.xyz[1].to("m").value,
        pos7.xyz[2].to("m").value,
        vel7.xyz[0].to("m/s").value,
        vel7.xyz[1].to("m/s").value,
        vel7.xyz[2].to("m/s").value, ]
    statevec8 = [
        pos8.xyz[0].to("m").value,
        pos8.xyz[1].to("m").value,
        pos8.xyz[2].to("m").value,
        vel8.xyz[0].to("m/s").value,
        vel8.xyz[1].to("m/s").value,
        vel8.xyz[2].to("m/s").value, ]
    statevec9 = [
        pos9.xyz[0].to("m").value,
        pos9.xyz[1].to("m").value,
        pos9.xyz[2].to("m").value,
        vel9.xyz[0].to("m/s").value,
        vel9.xyz[1].to("m/s").value,
        vel9.xyz[2].to("m/s").value, ]
    statevec10 = [
        pos10.xyz[0].to("m").value,
        pos10.xyz[1].to("m").value,
        pos10.xyz[2].to("m").value,
        vel10.xyz[0].to("m/s").value,
        vel10.xyz[1].to("m/s").value,
        vel10.xyz[2].to("m/s").value, ]
    statevec11 = [
        pos11.xyz[0].to("m").value,
        pos11.xyz[1].to("m").value,
        pos11.xyz[2].to("m").value,
        vel11.xyz[0].to("m/s").value,
        vel11.xyz[1].to("m/s").value,
        vel11.xyz[2].to("m/s").value, ]
    # These parameters are translated into Ecliptical coordinates using the line below:    
    trans = sxform("J2000", "ECLIPJ2000", t.jd)
    # New state vectors in the Ecliptical coords are then saved for each object.
    statevececl1 = mxvg(trans, statevec1)
    statevececl2 = mxvg(trans, statevec2)
    statevececl3 = mxvg(trans, statevec3)
    statevececl4 = mxvg(trans, statevec4)
    statevececl5 = mxvg(trans, statevec5)
    statevececl6 = mxvg(trans, statevec6)
    statevececl7 = mxvg(trans, statevec7)
    statevececl8 = mxvg(trans, statevec8)
    statevececl9 = mxvg(trans, statevec9)
    statevececl10 = mxvg(trans, statevec10)
    statevececl11 = mxvg(trans, statevec11)
    # The positions and velocity vectors are then separated from the previous state vectors, so they can be assigned separately.
    posvec1 = [statevececl1[0], statevececl1[1], statevececl1[2]]
    velvec1 = [statevececl1[3], statevececl1[4], statevececl1[5]]
    posvec2 = [statevececl2[0], statevececl2[1], statevececl2[2]]
    velvec2 = [statevececl2[3], statevececl2[4], statevececl2[5]]
    posvec3 = [statevececl3[0], statevececl3[1], statevececl3[2]]
    velvec3 = [statevececl3[3], statevececl3[4], statevececl3[5]]
    posvec4 = [statevececl4[0], statevececl4[1], statevececl4[2]]
    velvec4 = [statevececl4[3], statevececl4[4], statevececl4[5]]
    posvec5 = [statevececl5[0], statevececl5[1], statevececl5[2]]
    velvec5 = [statevececl5[3], statevececl5[4], statevececl5[5]]
    posvec6 = [statevececl6[0], statevececl6[1], statevececl6[2]]
    velvec6 = [statevececl6[3], statevececl6[4], statevececl6[5]]
    posvec7 = [statevececl7[0], statevececl7[1], statevececl7[2]]
    velvec7 = [statevececl7[3], statevececl7[4], statevececl7[5]]
    posvec8 = [statevececl8[0], statevececl8[1], statevececl8[2]]
    velvec8 = [statevececl8[3], statevececl8[4], statevececl8[5]]
    posvec9 = [statevececl9[0], statevececl9[1], statevececl9[2]]
    velvec9 = [statevececl9[3], statevececl9[4], statevececl9[5]]
    posvec10 = [statevececl10[0], statevececl10[1], statevececl10[2]]
    velvec10 = [statevececl10[3], statevececl10[4], statevececl10[5]]
    posvec11 = [statevececl11[0], statevececl11[1], statevececl11[2]]
    velvec11 = [statevececl11[3], statevececl11[4], statevececl11[5]]   
    # Then, finally, each of the initial objects can be defined. The masses and radii were taken out of NASA's JPL ephemeris.
    Sun = Particle(
        position=posvec1,
        velocity=velvec1,
        acceleration=np.array([0, 0, 0]),
        name="Sun",
        mass=1.989e30,
        radius = 1) # Let the radius of the Sun to be small so as to purposefully reduce the angular kinetic energy of the simulation.
        # I considered it more useful to only calculate the angular KE for the planets, which was massively outweighed by that of the Sun.
    Mercury = Particle(
        position=posvec2,
        velocity=velvec2,
        acceleration=np.array([0, 0, 0]),
        name="Mercury",
        mass=3.302e23,
        radius = 2439.7e3)
    Venus = Particle(
        position=posvec3,
        velocity=velvec3,
        acceleration=np.array([0, 0, 0]),
        name="Venus",
        mass=4.8685e24,
        radius = 6051.8e3)
    Earth = Particle(
        position=posvec4,
        velocity=velvec4,
        acceleration=np.array([0, 0, 0]),
        name="Earth",
        mass=5.97219e24,
        radius = 6378e3)
    Moon = Particle(
        position=posvec5,
        velocity=velvec5,
        acceleration=np.array([0, 0, 0]),
        name="Moon",
        mass=7.349e22,
        radius = 1737.4e3)
    Mars = Particle(
        position=posvec6,
        velocity=velvec6,
        acceleration=np.array([0, 0, 0]),
        name="Mars",
        mass=6.4171e23,
        radius = 3389.5e3)
    Jupiter = Particle(
        position=posvec7,
        velocity=velvec7,
        acceleration=np.array([0, 0, 0]),
        name="Jupiter",
        mass=1.89818e27,
        radius = 69911e3)
    Saturn = Particle(
        position=posvec8,
        velocity=velvec8,
        acceleration=np.array([0, 0, 0]),
        name="Saturn",
        mass=5.6834e26,
        radius = 58232e3)
    Uranus = Particle(
        position=posvec9,
        velocity=velvec9,
        acceleration=np.array([0, 0, 0]),
        name="Uranus",
        mass=8.6813e25,
        radius = 25362e3)
    Neptune = Particle(
        position=posvec10,
        velocity=velvec10,
        acceleration=np.array([0, 0, 0]),
        name="Neptune",
        mass=1.02409e26,
        radius = 24622e3)
    Pluto = Particle(
        position=posvec11,
        velocity=velvec11,
        acceleration=np.array([0, 0, 0]),
        name="Pluto",
        mass=1.31e22,
        radius = 1188.3e3)

# Here is "Planet Nine" for the Planet Nine simulation:
# The positions were taken based on the median of the estimated distance of such an object from the Sun.
# The velocity was taken as identical to that of Neptune, for simplicity.
    Planet_Nine = Particle(
        position=[7.48e13, 7.48e13, 0],
        velocity=velvec10,
        acceleration=np.array([0, 0, 0]),
        name="Planet Nine",
        mass=3.76236e25,
        radius = 19500e3)

"""
This is the class that defines all the code when creating new planets.
It contains two main functions:

1. CreatePlanetFromEphemeris creates a custom object, using the Particle class, from ephemeris data.

2. CreatePlanetFromCustom creates a custom object, with the same Particle class, directly from the user's inputs.

This class is called in the Simulation.py file and referred to if the custom option is selected.
"""

class CreatePlanet:
    # Function for creating an object using ephemeris data
    def CreatePlanetFromEphemeris(input,ChosenName,ChosenMass):
        # Converts input data into metres and metres per second, like as I previously did with the default objects.
        InputStateVector = [
        input.xyz[0].to("m").value,
        input.xyz[1].to("m").value,
        input.xyz[2].to("m").value,
        input.xyz[0].to("m/s").value,
        input.xyz[1].to("m/s").value,
        input.xyz[2].to("m/s").value, ]
        # Transforms these into ecliptical coordinates.
        trans = sxform("J2000", "ECLIPJ2000", t.jd)
        InputEclipticalStateVector = mxvg(trans, InputStateVector)
        # Splits the new ecliptical state vector into the components corresponding to velocity and position.
        InputPosVec = [InputEclipticalStateVector[0], InputEclipticalStateVector[1], InputEclipticalStateVector[2]]
        InputVelVec = [InputEclipticalStateVector[3], InputEclipticalStateVector[4], InputEclipticalStateVector[5]]
        # Finally creates a new object based on these, taking direct inputs for the name and mass.
        NewPlanet = Particle(
            position=np.array(InputPosVec, dtype=np.float64),
            velocity=np.array(InputVelVec, dtype=np.float64),
            acceleration=np.array([0, 0, 0]),
            name=ChosenName,
            mass=float(ChosenMass))

        return NewPlanet
    # Function for creating an object using custom data
    def CreatePlanetFromCustom(Name, Velocity, Position, Mass):
        # Creates a new object directly from the input data, ensuring that the velocty and position are both arrays containing floats.
        NewCustomPlanet = Particle(
                position = np.array(Position, dtype=np.float64),
                velocity = np.array(Velocity, dtype=np.float64),
                acceleration=np.array([0, 0, 0]),
                name = Name,
                mass = float(Mass))

        return NewCustomPlanet