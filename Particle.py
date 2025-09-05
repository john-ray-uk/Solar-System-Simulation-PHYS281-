import numpy as np

class Particle:

    """
    This is the class I will reference when creating new objects for the simulation.
    It defines the initial conditions of the objects,
    the functions to update the objects and the energy,
    momentum and time period of the objects.

    Later on (in Planets.py), I reference this Class when creating the default Solar System objects
    in the Planets Class, as well as when allowing the user to create their own in the CreatePlanet Class.

    """
    # This initialises the function, ensuring that the position, velocity, and acceleration are np.arrays,
    # the name of the object is a string, and the mass and radii of the objects are both floats:

    def __init__(
        self,
        position=np.array([0, 0, 0], dtype=float),
        velocity=np.array([0, 0, 0], dtype=float),
        acceleration=np.array([0, -10, 0], dtype=float),
        name='Ball',
        mass=1.0,
        radius = 1.0
    ):
        self.position = np.array(position, dtype=float)
        self.velocity = np.array(velocity, dtype=float)
        self.acceleration = np.array(acceleration, dtype=float)
        self.name = name
        self.mass = mass
        self.radius = radius
        self.G = 6.67408E-11 # Defines the gravitational constant for convenience later.
    
    def __str__(self):
        return "Particle: {0}, Mass: {1:.3e}, Position: {2}, Velocity: {3}, Acceleration: {4}".format(
            self.name, self.mass,self.position, self.velocity, self.acceleration
        )

    # Update via the Euler Method (this gives greater errors at larger time scales):
    def updateEuler(self, deltaT):
        self.position += self.velocity * deltaT
        self.velocity += self.acceleration * deltaT

    # Update via the Euler-Cromer Method (more accurate than the Euler Method with E conservation, but same errors):
    def updateEulerCromer(self,deltaT):
        self.velocity += self.acceleration*deltaT
        self.position += self.velocity*deltaT

    # Update via the Verlet Algorithm (significantly more accurate, but also takes longer):
    def updateVerlet(self, deltaT, Bodies):
        currentacceleration = self.acceleration
        self.position += self.velocity * deltaT + 0.5*currentacceleration*deltaT**2
        self.updateGravitationalAcceleration(Bodies)
        newacceleration = self.acceleration
        self.velocity += 0.5*(currentacceleration + newacceleration)*deltaT
    
    # This updates the acceleration of the objects by simulating the effects of gravity between
    # the object (self) and another object (body) for all of the objects (body in Bodies):
    def updateGravitationalAcceleration(self, Bodies):
        netacceleration = np.zeros(3, dtype=float) # Simply sets the initial acceleration to 0.
        for body in Bodies:
           if body is not self:  # This prevents the planets from being affected by their own gravity.
                distancevector = body.position - self.position # This finds the distance between the object self, and the object body.
                distancemagnitude = np.sqrt(np.sum(distancevector**2)) # This normalises this distance.
                if distancemagnitude > 0: # This stops it from dividing by zero.
                    acceleration = (self.G*body.mass*distancevector)/(distancemagnitude)**3 # Law of gravity re-arranged for acceleration.
                    netacceleration += acceleration # This adds the new acceleration to the total net acceleration.

        self.acceleration = netacceleration # This redefines the acceleration of the self object to be the 
                                             # net acceleration on it by all the objects in the Bodies list.
        return netacceleration

    # This defines the Linear Kinetic Energy of the object:
    def kineticEnergy(self):
        KinEnergy = 0 # Initialises it to be 0
        KinEnergy += 0.5*self.mass*(np.linalg.norm(self.velocity))**2 # KE = 0.5*m*v**2
        return KinEnergy

    # This defines the Angular or Rotational Kinetic Energy of the object (as it rotates about its own axis):
    def AngularkineticEnergy(self):
        AngKinEnergy = 0 # Initialises it to be 0
        AngKinEnergy += 0.25*(self.mass*(self.radius**2)*(np.linalg.norm(self.velocity)/self.radius))
        # This uses how KE_Angular = 0.5*I*w**2, where I = 0.5*m*R**2 and w = v/R, with R being the object's radius
        # This assumes that each object is a solid sphere, rather than a point mass.
        return AngKinEnergy

    # This defines the Potential Energy of the object:
    def potentialEnergy(self, Bodies):
        PotEnergy = 0  # Initialises it to be 0
        for body in Bodies:
            if body is not self: # Prevents it from having potential energy between itself.
                distancevector = body.position - self.position
                distancemagnitude = np.sqrt(np.sum(distancevector**2)) # Defines the distance between two objects, like in acceleration
                if distancemagnitude > 0: # Ensures that there's no division by zero
                    PotEnergy += -(self.G*self.mass*body.mass)/(distancemagnitude) # Equation for U = -GmM/R
        return PotEnergy

    # This defines the Linear Momentum of the object:
    def Momentum(self):
        linearmomentum = np.array([0,0,0],dtype=np.float64) # Initialises it as a vector quantity of magnitude 0
        linearmomentum += self.mass*((np.linalg.norm(self.velocity))) # P = MV
        return linearmomentum

    # This defines the Angular Momentum of the object:
    def AngularMomentum(self):
        angularmomentum = np.array([0,0,0],dtype=np.float64) # Initialises it as a vector quantity of magnitude 0
        NormalisedAngMomentum = np.array([0],dtype=np.float64) # Was recommended to normalise this for readability
        if np.linalg.norm(self.Momentum()) and np.linalg.norm(self.position) > 0: # Ensures that the cross product works properly
            angularmomentum += np.cross(self.position,self.Momentum()) # P_Angular = r X P
            NormalisedAngMomentum += np.linalg.norm(angularmomentum)
        return NormalisedAngMomentum

    # This defines the Semi-Major Axis of the object:
    def SemiMajorAxis(self,Star,positions):
        relativepositions = np.array([pos - Star.position for pos in positions[self.name]]) # Takes the list of  relative positions
        distances = np.linalg.norm(relativepositions, axis=1) # Normalises the components
        apoapsis = np.max(distances)  # Takes the maximum distance
        periapsis = np.min(distances)  # Takes the minimum distance
        SemiMajorAxis = (apoapsis + periapsis) / 2 # Equation for Semi-Major Axis = ( Rmax + Rmin ) / 2
        return SemiMajorAxis

    # This defines the Time Period of the object, to test accuracies:
    def TimePeriod(self,Star,positions):
        Period = 0 # Initialises it as 0
        if self.SemiMajorAxis(Star,positions) > 0: # To prevent division by 0
            Period = 2*np.pi*np.sqrt((self.SemiMajorAxis(Star,positions)**3)/(self.G*(self.mass+Star.mass)))
        # This is a re-arrangement of Kepler's 3rd Law: T^2 = (4Pi**2/G(M + m))*R**3
        # Re-arranged this gives: T = 2Pi*sqrt((R**3)/(G(M + m))), hence the equation above.
        return Period
