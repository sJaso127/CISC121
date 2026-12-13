"""Tkinter interface for the epidemic simulator. Run with: python app.py"""
# tkinter is Python's built-in library for windows, buttons and drawing
import tkinter as tk

# The simulation rules live in model.py; this file only handles the screen
from model import (DEAD, HEIGHT, INFECTED, RECOVERED, SUSCEPTIBLE, VACCINATED,
                   WIDTH, Simulation)

# Dictionaries that look up the colour and label for each health state
COLOURS = {SUSCEPTIBLE: "#3b82f6", INFECTED: "#ef4444", RECOVERED: "#22c55e",
           DEAD: "#6b7280", VACCINATED: "#a855f7"}
NAMES = {SUSCEPTIBLE: "Healthy", INFECTED: "Infected", RECOVERED: "Recovered",
         DEAD: "Died", VACCINATED: "Vaccinated"}
# Width and height of the graph in pixels
CHART_W, CHART_H = 800, 200


# Builds the window and connects the controls to the simulation
class App:
    # root is the main window
    def __init__(self, root):
        self.root = root
        # False means the animation is paused
        self.running = False
        self.saved = None      # results of "Scenario A" for comparison
        root.title("Epidemic Spread Simulator")
        root.resizable(False, False)

        # Layout uses a grid: controls on the left, town on the right,
        # chart underneath and a text summary at the bottom
        controls = tk.Frame(root, padx=10, pady=10)
        controls.grid(row=0, column=0, sticky="n")
        self.town = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#111827",
                              highlightthickness=0)
        self.town.grid(row=0, column=1, padx=10, pady=10)
        # Call on_click whenever the left mouse button is pressed on the town
        self.town.bind("<Button-1>", self.on_click)
        self.chart = tk.Canvas(root, width=CHART_W, height=CHART_H, bg="white",
                               highlightthickness=0)
        self.chart.grid(row=1, column=0, columnspan=2, padx=10)
        self.status = tk.Label(root, font=("TkDefaultFont", 11), justify="left")
        self.status.grid(row=2, column=0, columnspan=2, pady=8)

        # A short reminder at the very bottom of the window
        tk.Label(root, text="Population and Vaccinated apply after Reset.").grid(
            row=3, column=0, columnspan=2, pady=(0, 8))

        # Create one slider for each setting: (parent, label, lowest, highest, start)
        self.population = self.slider(controls, "Population (on reset)", 50, 400, 200)
        self.vaccinated = self.slider(controls, "Vaccinated % (on reset)", 0, 95, 0)
        self.infection = self.slider(controls, "Infection chance %", 1, 50, 15)
        self.distancing = self.slider(controls, "Staying home %", 0, 95, 0)
        self.recovery = self.slider(controls, "Days sick", 2, 20, 8)
        self.fatality = self.slider(controls, "Fatality rate %", 0, 30, 2)
        self.speed = self.slider(controls, "Animation speed", 1, 10, 4)

        # command= is the function that runs when a button is pressed
        buttons = tk.Frame(controls)
        buttons.pack(fill="x", pady=(8, 0))
        self.play_button = tk.Button(buttons, text="Start", command=self.toggle)
        actions = [self.play_button,
                   tk.Button(buttons, text="Step one day", command=self.step_day),
                   tk.Button(buttons, text="Reset", command=self.reset),
                   tk.Button(buttons, text="Save as A", command=self.save)]
        # Arrange the four buttons in two rows of two
        for i, button in enumerate(actions):
            button.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
        buttons.columnconfigure((0, 1), weight=1)

        # Create the first town, then start the repeating animation loop
        self.reset()
        self.loop()

    # Helper function so the slider code is not repeated seven times
    def slider(self, parent, label, low, high, start):
        scale = tk.Scale(parent, label=label, from_=low, to=high,
                         orient="horizontal", length=220)
        scale.set(start)
        scale.pack()
        return scale

    # Sliders show percentages, so divide by 100 to get fractions
    def apply_settings(self):
        """Copy the live slider values into the model."""
        self.sim.infection_chance = self.infection.get() / 100
        self.sim.distancing = self.distancing.get() / 100
        self.sim.recovery_days = self.recovery.get()
        self.sim.fatality_rate = self.fatality.get() / 100

    # Throw away the old simulation and build a new one
    def reset(self):
        self.running = False
        self.play_button.config(text="Start")
        self.sim = Simulation(self.population.get(), self.vaccinated.get() / 100)
        self.town.delete("all")
        # Create one circle per person once; later we only move and recolour it
        self.dots = [self.town.create_oval(0, 0, 0, 0, outline="")
                     for _ in self.sim.people]
        self.draw()

    # Start / Pause button; it cannot start if the outbreak has ended
    def toggle(self):
        self.running = not self.running and not self.sim.finished
        self.play_button.config(text="Pause" if self.running else "Start")

    # Pause, then run ticks until the day number goes up by one
    def step_day(self):
        self.running = False
        self.play_button.config(text="Start")
        self.apply_settings()
        target = self.sim.day + 1
        while self.sim.day < target and not self.sim.finished:
            self.sim.step()
        self.draw()

    # Remember this run's results so the next run can be compared with it.
    # list() makes a copy, so later changes do not affect the saved history.
    def save(self):
        self.saved = {"history": list(self.sim.history),
                      "peak": self.sim.peak_infected,
                      "total": self.sim.total_infections,
                      "deaths": self.sim.count(DEAD),
                      "days": self.sim.day}
        self.draw()

    def on_click(self, event):
        """Clicking a healthy dot infects that person."""
        for person in self.sim.people:
            # 8 pixels squared is 64: was the click close enough to this dot?
            if (person.x - event.x) ** 2 + (person.y - event.y) ** 2 <= 64:
                self.sim.infect(person)
                break
        self.draw()

    # The animation loop: advance one tick, redraw, then schedule itself again
    def loop(self):
        if self.running:
            self.apply_settings()
            self.sim.step()
            self.draw()
            if self.sim.finished:
                self.running = False
                self.play_button.config(text="Start")
        # after() waits some milliseconds without freezing the window.
        # A higher speed setting means a shorter wait.
        self.root.after(110 - 10 * self.speed.get(), self.loop)

    # Refresh everything on screen to match the simulation
    def draw(self):
        # zip() pairs each circle with its person
        for dot, person in zip(self.dots, self.sim.people):
            x, y = person.x, person.y
            self.town.coords(dot, x - 4, y - 4, x + 4, y + 4)
            self.town.itemconfig(dot, fill=COLOURS[person.state])
        self.draw_chart()

        # Build the summary text shown under the chart
        counts = self.sim.counts()
        text = f"Day {self.sim.day}   " + "   ".join(
            f"{NAMES[s]}: {counts[s]}" for s in NAMES)
        text += (f"\nThis run: peak {self.sim.peak_infected}, "
                 f"total infections {self.sim.total_infections}, deaths {counts[DEAD]}")
        if self.saved:
            a = self.saved
            text += (f"\nScenario A: peak {a['peak']}, total infections {a['total']}, "
                     f"deaths {a['deaths']} (saved on day {a['days']})")
        if self.sim.finished:
            text += "\nThe outbreak is over."
        self.status.config(text=text)

    # Redraw the line graph from scratch
    def draw_chart(self):
        c = self.chart
        c.delete("all")
        history = self.sim.history
        # The horizontal axis shows at least 30 days and grows as needed
        days = max(30, len(history) - 1,
                   len(self.saved["history"]) - 1 if self.saved else 0)
        size = len(self.sim.people)
        if self.saved:
            size = max(size, sum(self.saved["history"][0].values()))

        # Helper: turn daily counts into (x, y) points and join them.
        # Screen y grows downward, so we subtract from the bottom of the chart.
        def line(data, state, **style):
            points = []
            for day, counts in enumerate(data):
                points += [30 + day / days * (CHART_W - 40),
                           CHART_H - 20 - counts[state] / size * (CHART_H - 40)]
            if len(data) > 1:
                c.create_line(*points, fill=COLOURS[state], width=2, **style)

        # Draw the axes and their labels
        c.create_line(30, 20, 30, CHART_H - 20, CHART_W - 10, CHART_H - 20)
        c.create_text(15, 20, text=str(size))
        c.create_text(15, CHART_H - 20, text="0")
        c.create_text(CHART_W - 30, CHART_H - 9, text=f"day {days}")
        # Solid lines are the current run; the dashed line is saved Scenario A
        for state in (SUSCEPTIBLE, INFECTED, RECOVERED, DEAD):
            line(history, state)
        if self.saved:
            line(self.saved["history"], INFECTED, dash=(5, 3))
        for i, state in enumerate((SUSCEPTIBLE, INFECTED, RECOVERED, DEAD)):
            c.create_text(200 + i * 110, 10, text=NAMES[state], fill=COLOURS[state])
        if self.saved:
            c.create_text(670, 10, text="- - A: infected", fill=COLOURS[INFECTED])


# Only open the window when this file is run directly
if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
