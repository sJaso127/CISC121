"""(no GUI code in this file)."""
# random gives us random positions, movement and infection chances
import random

# The five health states a person can be in (the SIR model, plus two extras)
SUSCEPTIBLE, INFECTED, RECOVERED, DEAD, VACCINATED = "S", "I", "R", "D", "V"

# Fixed settings, written in capitals because they never change
WIDTH, HEIGHT = 520, 420       # size of the town in pixels
TICKS_PER_DAY = 10             # one tick = one animation step
CONTACT_RADIUS = 10            # how close two people must be to spread disease
VACCINE_PROTECTION = 0.9       # a vaccine blocks 90% of infections


# One dot in the town: where it is, how it moves and how healthy it is
class Person:
    # Give each person a random starting position and velocity
    def __init__(self, rng):
        self.x = rng.uniform(5, WIDTH - 5)
        self.y = rng.uniform(5, HEIGHT - 5)
        self.dx = rng.uniform(-3, 3)
        self.dy = rng.uniform(-3, 3)
        self.caution = rng.random()    # low values are first to stay home
        self.state = SUSCEPTIBLE
        self.ticks_sick = 0

    # Move one step; dx and dy are how far the person travels each tick
    def move(self):
        self.x += self.dx
        self.y += self.dy
        if not 5 <= self.x <= WIDTH - 5:      # bounce off side walls
            self.dx = -self.dx
            self.x = min(max(self.x, 5), WIDTH - 5)
        if not 5 <= self.y <= HEIGHT - 5:     # bounce off top and bottom
            self.dy = -self.dy
            self.y = min(max(self.y, 5), HEIGHT - 5)


# The whole town: holds every person and applies the disease rules
class Simulation:
    # Set up a new outbreak with the chosen population and vaccination level
    def __init__(self, population=200, vaccinated=0.0, seed=1, first_cases=3):
        self.rng = random.Random(seed)    # same seed = same starting crowd
        # A list of Person objects, built with a list comprehension
        self.people = [Person(self.rng) for _ in range(population)]

        # These three can be changed while the simulation is running
        self.infection_chance = 0.15   # chance per tick of close contact
        self.recovery_days = 8
        self.fatality_rate = 0.02
        self.distancing = 0.0          # fraction of people staying home

        # Shuffle the people so that who gets vaccinated is random
        order = self.rng.sample(self.people, population)
        # Turn a fraction (such as 0.6) into a number of people
        number_vaccinated = round(population * vaccinated)
        for person in order[:number_vaccinated]:
            person.state = VACCINATED
        # Start the outbreak among unvaccinated people where possible
        for person in order[number_vaccinated:][:first_cases]:
            person.state = INFECTED

        # Keep records: time passed, total cases and a daily history for the chart
        self.tick = 0
        self.total_infections = self.count(INFECTED)
        self.history = [self.counts()]     # one entry per day

    # How many people are in one particular state
    def count(self, state):
        return sum(1 for p in self.people if p.state == state)

    # A dictionary of state -> number of people, used by the chart and labels
    def counts(self):
        result = {s: 0 for s in (SUSCEPTIBLE, INFECTED, RECOVERED, DEAD, VACCINATED)}
        for person in self.people:
            result[person.state] += 1
        return result

    # @property lets us write sim.day instead of sim.day()
    @property
    def day(self):
        return self.tick // TICKS_PER_DAY

    # Highest number of people sick at once (the top of the curve)
    @property
    def peak_infected(self):
        return max(max(h[INFECTED] for h in self.history), self.count(INFECTED))

    # The outbreak ends when nobody is infected
    @property
    def finished(self):
        return self.count(INFECTED) == 0

    # Used when the user clicks a dot; only healthy people can be infected this way
    def infect(self, person):
        if person.state == SUSCEPTIBLE:
            person.state = INFECTED
            self.total_infections += 1

    def step(self):
        """Advance the simulation by one tick."""
        # Do nothing once the outbreak is over
        if self.finished:
            return
        self.tick += 1

        # 1. Move everyone who is alive and not staying home.
        # The higher the distancing setting, the more people stay still.
        for person in self.people:
            if person.state != DEAD and person.caution >= self.distancing:
                person.move()

        # 2. Pass the disease on, then 3. let sick people recover or die
        self._spread()
        self._resolve_illness()

        # 4. Once per day (and at the very end), record the numbers for the chart
        if self.tick % TICKS_PER_DAY == 0 or self.finished:
            self.history.append(self.counts())

    # A leading underscore means this is a helper used only inside the class
    def _spread(self):
        # Make the list first, so new cases cannot spread during the same tick
        sick = [p for p in self.people if p.state == INFECTED]
        # Compare every sick person with every other person
        for carrier in sick:
            for other in self.people:
                if other.state not in (SUSCEPTIBLE, VACCINATED):
                    continue
                # Pythagoras: compare squared distances to avoid a slower square root
                distance_sq = (carrier.x - other.x) ** 2 + (carrier.y - other.y) ** 2
                if distance_sq > CONTACT_RADIUS ** 2:
                    continue
                # Vaccinated people are much less likely to catch it
                chance = self.infection_chance
                if other.state == VACCINATED:
                    chance *= 1 - VACCINE_PROTECTION
                # random() is between 0 and 1, so this succeeds with probability 'chance'
                if self.rng.random() < chance:
                    other.state = INFECTED
                    self.total_infections += 1

    # Count how long each person has been sick and end the illness when due
    def _resolve_illness(self):
        for person in self.people:
            if person.state != INFECTED:
                continue
            person.ticks_sick += 1
            if person.ticks_sick >= self.recovery_days * TICKS_PER_DAY:
                # A random draw decides between death and recovery
                died = self.rng.random() < self.fatality_rate
                person.state = DEAD if died else RECOVERED
