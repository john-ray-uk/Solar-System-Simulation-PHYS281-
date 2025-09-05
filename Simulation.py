import copy
import numpy as np
from Particle import Particle

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("     Solar System Simulation, by John Ray")
print("           I hope you enjoy it!")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

from Planets import Planets
from Planets import CreatePlanet
from astropy.coordinates import get_body_barycentric_posvel
from Planets import t
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import axes3d

"""
This is the file where the simulation is directly ran.
I purposefully run a title print command before importing Planets, which runs the setup where the user decides on a starting time.
The majority of the code below is for the UI of the program, enabling the time range, time step, and integration method to be set,
as well as allowing the user to choose from a small selection of preset simulations, or to edit their own using custom or ephemeris data.

As you can see above, I purposefully import the other main files into this one, to enable the program to function correctly.

"""
# This code essentially re-runs until the user inputs an adequate starting time range. Users can input a value directly as an
# integer, or by adding the word "years" to input an integer number of years. ValueErrors for incorrect inputs are also present.
while True:
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("Please choose a time range for your simulation, in seconds. Time ranges < 250 years are recommended due to processing time: ")
    timerange = input("You can type 'n'years if you wish to insert an 'n' number of years.")
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    if "years" in timerange:  # Checks for the "nyears" format
        try:
            n = int(timerange.replace("years", "").strip())  # Extracts the number before "years"...
            timerange = n * 31536000  # And converts it into seconds.
            print(f"You entered {n} years, which is equivalent to {timerange} seconds.")
        except ValueError: # Otherwise, a ValueError is called
            print("Invalid format for 'n years'. Please try again.")
            continue
    else:  # For direct inputs of seconds:
        try:
            timerange = int(timerange) # Simply tests if the input is an integer, and repeats the previous prompt until it is.
        except ValueError:
            print("That isn't in the correct format, sorry. Please try again.")
            continue

    # Checks if the time range is greater than 250 years
    if timerange >= 7884000000:
        print("Large time range inserted. Processing may take a long period of time.")
        check = input("Do you wish to proceed? Please type 'y' for yes, and 'n' for no: ")
        
        if check == "y":
            break  # Proceed with the large time range
        elif check == "n": # Change to a smaller one
            print("Please enter a smaller time range.")
            continue
        else:
            print("Invalid confirmation, please try again.")
            continue
    else:
        break  # A Valid small range has been entered, exits the loop

# A print statement to validate the time range for the user.
print(f"Time range for simulation: {timerange} seconds.")

while True:
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("Please choose a time step for your simulation, in seconds. Time steps < 5 days / < 400,000s are recommended for accuracy: ")
    deltaT = input("You can type 'n'years if you wish to insert an 'n' number of years.")
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    if "years" in deltaT:  # Checks for the "nyears" format
        try:
            w = int(deltaT.replace("years", "").strip())  # Extracts the number before "years", like before...
            deltaT = w * 31536000  # And converts it into seconds.
            print(f"You entered {n} years, which is equivalent to {deltaT} seconds.")
        except ValueError: # Again, ValueErrors exist to prevent bugs and/or crashes.
            print("Invalid format for 'n years'. Please try again.")
            continue
    else:  # For direct inputs of seconds
        try:
            deltaT = int(deltaT)
        except ValueError:
            print("That isn't in the correct format, sorry. Please try again.")
            continue

    # Checks if the time step is greater than 1/4 of a year
    if deltaT >= 432000:
        print("Large time step inserted. This may reduce accuracy.")
        check = input("Do you wish to proceed? Please type 'y' for yes, and 'n' for no: ").lower()
        
        if check == "y":
            break  # Proceed with the large time step
        elif check == "n": # Change to a smaller time step
            print("Please enter a smaller time step.")
            continue
        else:
            print("Invalid confirmation, please try again.")
            continue
    else:
        break  # A valid small time step has been entered, exits the loop

# Print statement to verify the time step for the user.
print(f"Time step for simulation: {deltaT} seconds.")


# A similar style loop to before, where it re-runs until the user correctly inputs an evaluation method.
while True:
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("Please choose an evaluation method for the simulation: ")
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("Your options are:")
    print("Type '1' for the Euler Algorithm (this is the least accurate, but quickest of the methods.)")
    print("Type '2' for the Euler-Cromer Algorithm (this is inbetween the other methods in terms of accuracy and time to compute.)")
    Method = input("Type '3' for the Verlet Algorithm (this is the most accurate of the methods, but also takes the longest to compute.)\n")
    try: # Sees if the input matches an integer 1, 2, or 3.
        Method = int(Method)
        if int(Method) == 1: # Selects the Euler Method if 1 is typed
            def EvalMethod(body):
                body.updateEuler(deltaT)
            ChosenMethod = "Euler"
            break
        elif int(Method) == 2: # Selects the Euler-Cromer Method if 2 is typed
            def EvalMethod(body):
                body.updateEulerCromer(deltaT)
            ChosenMethod = "Euler-Cromer"
            break
        elif int(Method) == 3:
            def EvalMethod(body): # Or it selects the Verlet Method if 3 is typed
                body.updateVerlet(deltaT, Bodies)
            ChosenMethod = "Verlet"
            break
        else: # Otherwise, this Value Error appears if an other input is detected.
            raise ValueError("Invalid format detected. Please ensure that you type an integer from 1 to 3.")
    except ValueError: # Or this as a back-up error message.
        print("That's not in the correct format, sorry. Please try again.")
        
# Print statement to verify the evaluation method for the user.
print(f"You chose the {ChosenMethod} Method.")

# Default list of objects in the simulation. I chose to include Pluto to show an off-axis orbit in later 3D graphs.
Bodies = [
    Planets.Sun, Planets.Mercury, Planets.Venus, Planets.Earth,
    Planets.Moon, Planets.Mars, Planets.Jupiter, Planets.Saturn,
    Planets.Uranus, Planets.Neptune, Planets.Pluto
]
# This is necessary when determining the time period of objects in the simulation, by re-arranging Kepler's 3rd Law from
# T^2 = 4pi/G(m+M)*R^3 to T = 2pi*sqrt(4pi/G(m+M))*R^3, where R is the distance from the object to the star of the system,
# and M is the mass of the star in the system. Hence, it wouldn't work without this.
Star = Planets.Sun
# Initialises the values for the Edited, Preset and Complete variables. These are used both for print statements to verify
# information to the user, and to exit the loop. The "Complete" variable breaks the loop when True, and proceeds to run
# the rest of the program.
Edited = " "
Preset = " "
Complete = False
# This loop re-runs, like the previous few, until a simulation system is chosen. As an N-body simulation was required, this loop
# is extensively more complex than the previous ones.
while Complete == False:
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("Do you wish to run a regular simulation of the Solar System?")
    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
    print("You have the option to modify the existing selection of planets in the Simulation, by adding or removing bodies.")
    print("You will have the option to modify the mass and distance of these bodies. Or to choose from a preset system.")
    print("View the README.txt file for more info on this.")
    EditSim = input("Type 'y' for yes, if you wish to run the default Solar System simulation. Or 'n' for no if you wish to modify it.")
    try:
        if EditSim == "y":
            Edited = "False" # This is used later for user verification.
            break  # Run a "Classic" Solar System simulation
        elif EditSim == "n":
            Edited = "True" # This is also used later for user verification.
            while Complete == False: # If the default option isn't chosen, we proceed to the preset simulations.
                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                print("Do you wish to run a preset simulation?")
                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                print("There are several preset simulations that I have already created.")
                print("Type 'sol' to run the solar system simulation preset.")
                print("Type 'sol9' to run the solar system with an extra planet, Planet Nine.")
                print("Type 'earthandmoon' to run the Earth-Moon simulation preset.")
                Preset = input("Otherwise, if you wish to modify the simulation, type 'modify' .")
                if Preset == "sol": # If the option "sol" is selected, it runs the default Solar system simulation.
                    break
                if Preset == "sol9": # If the option "sol9" is selected, it runs the Solar system simulation, with an extra Ninth Planet.
                    Bodies.append(Planets.Planet_Nine)
                    break 
                elif Preset == "earthandmoon": # If the option "earthandmoon" is selected, it runs a simulation of the Moon orbiting the Earth.
                    Bodies.clear()
                    Bodies.append(Planets.Earth)
                    Bodies.append(Planets.Moon)
                    Star = Planets.Earth
                    break
                elif Preset == "modify": # If the option "modify" is selected, the option to customise the simulation is provided.
                    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                    print("Do you wish to add your objects to the Solar system?")
                    print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                    KeepSol = input("Please type 'y' for yes, or 'n' for no.")
                    if KeepSol == "y": # From here, the code duplicates depending on if the user wishes to add to the Solar System preset or not.
                        while True: # If so, the original list of objects is conserved.
                            print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                            print("Do you wish to add an/another object?")
                            print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                            Addmore = input("Please type 'y' for yes, or 'n' for no.")
                            if Addmore == "y": # The option to add an object is provided.
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                print("Do you wish to add your object using Ephemeris data?")
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                EphCheck = input("Please type in 'y' for yes, or 'n' for no.")
                                if EphCheck == "y": # The option to add an object from Ephemeris data is selected.
                                    print("                                  ")
                                    print("Please input the URL of your Ephemeris website below:")
                                    Weblink = input("                                  ")
                                    print("Please input the ephemeris name (or Kernel chain) for your added object below:")
                                    EphName = input("                                  ")
                                    print("Please input your chosen name for the object below (this will show up in the legend of the generated 3D graph)")
                                    ChosenName = input("                                  ")
                                    print("Please input the mass for the object below (in kg).")
                                    ChosenMass = input("                                  ")
                                    # This utilises the "CreatePlanetFromEphemeris" function to add an object using an external site.
                                    # The code for this is described in more detail at the end of the Planets.py file
                                    Input = get_body_barycentric_posvel(EphName, t, ephemeris=Weblink)
                                    NewObject = CreatePlanet.CreatePlanetFromEphemeris(Input,ChosenName,ChosenMass)
                                    Bodies.append(NewObject) # Appends the new object
                                    continue # Continues asking the user if they wish to input more objects, until broken.
                                elif EphCheck == "n": # The option to add an object based on custom parameters is selected.
                                    print("                                  ")
                                    print("Please choose a name for your Object.")
                                    NameOfObject = input("                                  ")
                                    print("Please choose a starting velocity vector for your object (MUST be in the form [xvelocity, yvelocity, zvelocity])")
                                    VelocityOfObject = list(map(float, input("                                  ").strip("[]").split(",")))
                                    # This converts the input into a working 3D vector array for position.
                                    print("Please choose a starting position vector for your object (MUST be in the form [xposition, yposition, zposition])")
                                    PositionOfObject = list(map(float, input("                                  ").strip("[]").split(",")))
                                    # This converts the input into a working 3D vector array for velocity.
                                    print("Please choose the mass for your object (in kg)")
                                    MassOfObject = float(input("                                  "))
                                    # This utilises the similar "CreatePlanetFromCustom" function to add a new "Particle" object.
                                    # Like with the "CreatePlanetFromEphemeris" function, this is explained in more detail in the Planets.py file.
                                    NewCustomObject = CreatePlanet.CreatePlanetFromCustom(NameOfObject, VelocityOfObject, PositionOfObject, MassOfObject)
                                    Bodies.append(NewCustomObject)

                                    continue # Continues asking the user if they wish to input more objects, until broken.
                            elif Addmore == "n": # Once broken, asks the user which of their objects is the "star" of the simulation.
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                print("What is the main star of your simulation? (Type '1' if it was the first object you entered, 2 if it was the second, etc.)")
                                ChosenStar = input("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                Star = Bodies[int(ChosenStar) - 1]
                                Complete = True # Marks the simulation-choosing loop as complete, and breaks it to proceed with the rest of the program.
                                break
                            else:
                               raise ValueError("Invalid response, sorry. Please try again (ensure that you answered in lowercase).") 
                    elif KeepSol == "n": # Alternative option if the user wishes to start a new simulation afresh.
                        Bodies.clear() # Clears the "Bodies" list of all previous entries.
                        while True:
                            print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                            print("Do you wish to add an/another object?")
                            print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                            Addmore = input("Please type 'y' for yes, or 'n' for no.")
                            if Addmore == "y": # The option to add an object is provided.
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                print("Do you wish to add your object using Ephemeris data?")
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                EphCheck = input("Please type in 'y' for yes, or 'n' for no.")
                                if EphCheck == "y":  # The option to add an object from Ephemeris data is selected.
                                    print("                                  ")
                                    print("Please input the URL of your Ephemeris website below:")
                                    Weblink = input("                                  ")
                                    print("Please input the ephemeris name (or Kernel chain) for your added object below:")
                                    EphName = input("                                  ")
                                    print("Please input your chosen name for the object below (this will show up in the legend of the generated 3D graph)")
                                    ChosenName = input("                                  ")
                                    print("Please input the mass for the object below (in kg).")
                                    ChosenMass = input("                                  ")
                                    # This utilises the "CreatePlanetFromEphemeris" function to add an object using an external site.
                                    # The code for this is described in more detail at the end of the Planets.py file
                                    Input = get_body_barycentric_posvel(EphName, t, ephemeris=Weblink)
                                    NewObject = CreatePlanet.CreatePlanetFromEphemeris(Input,ChosenName,ChosenMass)
                                    Bodies.append(NewObject) # Appends the new object
                                    continue # Continues asking the user if they wish to input more objects, until broken.
                                elif EphCheck == "n": # The option to add an object based on custom parameters is selected.
                                    print("                                  ")
                                    print("Please choose a name for your Object.")
                                    NameOfObject = input("                                  ")
                                    print("Please choose a starting velocity vector for your object (MUST be in the form [xvelocity, yvelocity, zvelocity])")
                                    VelocityOfObject = list(map(float, input("                                  ").strip("[]").split(",")))
                                    # This converts the input into a working 3D vector array for position.
                                    print("Please choose a starting position vector for your object (MUST be in the form [xposition, yposition, zposition])")
                                    PositionOfObject = list(map(float, input("                                  ").strip("[]").split(",")))
                                    # This converts the input into a working 3D vector array for velocity.
                                    print("Please choose the mass for your object (in kg)")
                                    MassOfObject = float(input("                                  "))
                                    # This utilises the similar "CreatePlanetFromCustom" function to add a new "Particle" object.
                                    # Like with the "CreatePlanetFromEphemeris" function, this is explained in more detail in the Planets.py file.
                                    NewCustomObject = CreatePlanet.CreatePlanetFromCustom(NameOfObject, VelocityOfObject, PositionOfObject, MassOfObject)
                                    Bodies.append(NewCustomObject)
                                    continue # Continues asking the user if they wish to input more objects, until broken.
                            elif Addmore == "n": # Once broken, asks the user which of their objects is the "star" of the simulation.
                                print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                print("What is the main star of your simulation? (Type '1' if it was the first object you entered, 2 if it was the second, etc.)")
                                ChosenStar = input("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
                                Star = Bodies[int(ChosenStar) - 1]
                                Complete = True
                                break # Marks the simulation-choosing loop as complete, and breaks it to proceed with the rest of the program.
                            else:
                                raise ValueError("Invalid response, sorry. Please try again (ensure that you answered in lowercase).")              
                else:
                    raise ValueError("Invalid response, sorry. Please try again (ensure that you answered in lowercase).")
            break # Runs an edited simulation
        else:
            raise ValueError("Invalid response, sorry. Please try again (ensure that you answered in lowercase).")
    except ValueError:
        print("That's not in the correct format, sorry. Please try again.")
        
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
# Print statements for user verification, based on the "Preset" and "Edited" variables.
if Edited == "False":
    print("You chose to simulate the Solar System.")
else:
    if Preset == "sol":
        print("You chose to simulate the Solar System, but were a little indecisive about it.")
    elif Preset == "sol9":
        print("You chose to simulate the Solar System with Planet Nine. Nice choice!")
    elif Preset == "earthandmoon":
        print("You chose to simulate the Moon orbiting around the Earth.")
    else:
        print("You chose to edit the simulation.")
# Now all the conditions for the simulation are set, the simulation begins to run.
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Calculating simulation, please stand by.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
# Dictionary to store data
Data = {body.name: [] for body in Bodies}
TotalKE = []
TotalPE =[]
TotalE = []
TotalAngularE = []
StepsinTime = []
TotalMomentum = []
AngularMomentum = []
# Simulate the motion of each body
for step in range(timerange // deltaT):
    ETOTAL = 0
    KETOTAL = 0
    PETOTAL = 0
    ANGKE = 0
    MomentumStep = [0,0,0]
    AngMomentumStep = [0,0,0]
    for body in Bodies:
        # Saves the current positions for plotting
        Data[body.name].append(body.position.copy())
        # Updates each body's position and velocity
        body.updateGravitationalAcceleration(Bodies)
        EvalMethod(body)
        KETOTAL += body.kineticEnergy()
        PETOTAL += body.potentialEnergy(Bodies)
        ANGKE += body.AngularkineticEnergy()
        MomentumStep += body.Momentum()
        AngMomentumStep += body.AngularMomentum()
    StepsinTime.append((deltaT*step)/31536000)
    TotalKE.append(KETOTAL)
    TotalPE.append(PETOTAL)
    TotalAngularE.append(ANGKE)
    TotalE.append(KETOTAL + PETOTAL)
    TotalMomentum.append(MomentumStep)
    AngularMomentum.append(AngMomentumStep)
# This saves the data to a file called "SimulationData.npy"
np.save("SimulationData.npy", Data, allow_pickle=True)
# This loads the data back into the program, and converts it back into a dictionary, using the .item() function
DataIn = np.load('SimulationData.npy', allow_pickle=True).item()
# Converts these to arrays
for name in DataIn:
    DataIn[name] = np.array(DataIn[name])

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Simulation complete, plotting in graphical format.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

# Code for the 3D graph of the Solar System
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

# Plots each body's trajectories
for name, positions in DataIn.items():
    ax.plot(positions[:,0], positions[:,1], positions[:,2], label=name)

# Highlight the Sun at the centre (only if the simulation contains the Sun, and isn't custom)
if Edited == "False":
    ax.scatter(0, 0, 0, color='yellow', s=100, label='Sun')
elif Preset == "sol":
    ax.scatter(0, 0, 0, color='yellow', s=100, label='Sun')
elif Preset == "sol9":
    ax.scatter(0, 0, 0, color='yellow', s=100, label='Sun')
# Labels and legend
ax.set_xlabel('X (m)')
ax.set_ylabel('Y (m)')
ax.set_zlabel('Z (m)')
ax.set_title('3D Orbits of Celestial Bodies')
ax.legend()
plt.show()

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Plotting linear energy conservation of the simulation.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

# Code for plotting a graph of Linear Energy conservation
plt.plot(StepsinTime, TotalE, label = "Total Energy")
plt.plot(StepsinTime, TotalKE, label = "Linear Kinetic Energy")
plt.plot(StepsinTime, TotalPE, label = "Potential Energy")
plt.title("Linear Energy conservation of the Simulation")
plt.xlabel("Time/yrs")
plt.ylabel("Energy/J")
plt.legend()
plt.show()

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Plotting angular kinetic energy of the simulation.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

# Code for plotting a graph of angular kinetic energy
plt.plot(StepsinTime, TotalAngularE , label = "Angular KE")
plt.title("Angular KE of the Simulation")
plt.xlabel("Time/yrs")
plt.ylabel("Energy/J")
plt.legend()
plt.show()

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Plotting linear momentum of the simulation.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

# Code for plotting a graph of Linear Momentum
plt.plot(StepsinTime, TotalMomentum, label = "Linear Momentum")
plt.title("Linear Momentum of the Simulation")
plt.xlabel("Time/yrs")
plt.ylabel("Momentum/kg*m*s^-1")
plt.show()

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("Plotting angular momentum of the simulation.")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

# Code for plotting a graph of Angular Momentum
plt.plot(StepsinTime, AngularMomentum, label = "Angular Momentum")
plt.title("Angular Momentum of the Simulation")
plt.xlabel("Time/yrs")
plt.ylabel("Momentum/kg*m*s^-1")
plt.show()
# Tests comparing data to Kepler's 3rd Law. This is designed to only perform with the default simulation.
if Edited == "False":
    print(f"The Semi-Major Axis of the Earth is {(Planets.Earth.SemiMajorAxis(Planets.Sun, DataIn))/1000} kilometres.")
    print(f"The time period of the Earth is {(Planets.Earth.TimePeriod(Planets.Sun, DataIn))/(24*3600)} days.")
# Tests for energy and momentum conservation. These don't refer to Ephemeris data, and are less accurate.
# See the report for how these compare to % errors with Ephemeris data involved.
print("                                                            ")
print(f"The percentage error in Energy Conservation is {TotalE[-1]}")
print(f"The percentage error in Potential Energy is {((TotalPE[-1]-TotalPE[0])/TotalPE[0])*100} %")
print(f"The percentage error in Kinetic Energy is {((TotalKE[-1]-TotalKE[0])/TotalKE[0])*100} %")
print(f"The percentage error in Angular Energy is {((TotalAngularE[-1]-TotalAngularE[0])/TotalAngularE[0])*100} %")
print(f"The percentage error in Linear Momentum is {(((np.linalg.norm(TotalMomentum[-1]))-np.linalg.norm((TotalMomentum[0])))/np.linalg.norm(TotalMomentum[0]))*100} %")
print(f"The percentage error in Angular Momentum is {((np.linalg.norm(AngularMomentum[-1])-np.linalg.norm(AngularMomentum[0]))/np.linalg.norm(AngularMomentum[0]))*100} %")
print("                                                            ")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print(" Thank you for using; have a great day! :)")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("                                                            ")
