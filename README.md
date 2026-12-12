# CISC121
Epidemic Spread Simulator

Demo video: add your 30-120 second video link here

An interactive simulation showing how vaccination, social distancing and disease traits change the course of an outbreak.

Features: 
Animated town where each dot is a person
Live sliders for infection chance, staying home, illness length and fatality rate
Population and vaccination settings (applied on Reset)
Click a healthy dot to infect it
Start, pause and step one day at a time
Live chart of healthy, infected, recovered and dead
Save a run as "Scenario A" and compare it with the next one
Installation

Requires Python 3 with Tkinter, which is included in most installers. No other packages are needed. On Ubuntu/Debian, if Tkinter is missing: sudo apt install python3-tk

Run
python app.py
How the model works
10 animation steps make one day.
An infected person may infect anyone within 10 pixels, with the chosen chance on each step.
Vaccination reduces that chance by 90%.
After the sick period, a person either recovers (and is immune) or dies.
Every run with the same population starts with the same crowd.

This is a teaching model. It does not predict any real disease.

Try this experiment
Run with 0% vaccinated until the outbreak ends, then click Save as A.
Set 60% vaccinated, click Reset, then Start.
Compare the two infection curves.
Lessons learned

Write this yourself: what was hard, and what do you understand now?

Opportunities

Ideas: an incubation period, hospital capacity, several connected towns, averaging many runs, exporting data.

Wins

Write this yourself: what are you most proud of?