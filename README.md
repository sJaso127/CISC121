# CISC121
Epidemic Spread Simulator

Demo video: Is pasted in submission, GITHUB only allows 100MB uploads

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

Requires Python 3 with Tkinter, which is included in most installers. No other packages are needed. 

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

Lessons learned: One of the main challenges I faced was choosing the right functions and syntax for each situation, especially since many of the library functions were completely new to me. As a result, I spent extra time researching which functions to use and learning how they worked. 

Opportunities: Something I can definitely improve on is the overall experience with the map of "people". An example of an improvement is to create a city like area where "staying at home can be more realistic". Other than that, i can improve the overall aesthetic of the GUI. 

Ideas: an incubation period, hospital capacity, several connected towns, averaging many runs, exporting data.

Wins: Something I am most proud of achieving is learning so much new syntax and libraries that I would not have used before in a normal occasion. I am also proud of implementing the side-by-side curve comparison feature (saving a baseline run and comparing it against different vaccination rates), which makes the real-world impact of herd immunity immediately visual and easy to test.