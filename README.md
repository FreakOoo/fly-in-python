_This project has been created as part of the 42 curriculum by mchopin._

## DESCRIPTION 

This project is yet another path finding related project in the 
new python curriculum of 42. 

This time we simulate and optimise the path finding of an army of drones.

There are maps composed of nodes, linked with, well, links. 
There are several extra attributes like priority or the opposite of priority.
There's also fancy text colours for everything because it was mandatory for readability, although honestly this project's output is not that legible either way. However I devised an evil plan to make it a bit better, it will 
be explained in extras.

How this project is structured:

  config file gets read 
  map gets read 
  stuff is setup according to the config

Now the interesting stuff:

  The shortest path gets calculated, in this project with
  the Dijkstra algorithm.
  
  Then every tick (or turn), the drones do their thing.
  There are limits for links and zones. So 
  Alternate paths get calculated so drones don't inefficiently pile up.

Small tangent: THIS IS USELESS. The project passes, if all drones
take the exact same path...
It's not entirely entirely useless, it improves pathfinding slightly,
but if the point was to learn to make efficient pathfinding, it's strange 
to allow NOT clever pathfinding.
The only reason I calculate other options is because of some wording in 
the subject, a particularly pedantic code reviewer could nail me for this. 

This added complexity does very little. I could make it do more but I won't.
Anyways:

  This cycle continues until all drones reach the end or the hard turn
  limit is reached (which I set to avoid extremely long locks).

And that's about it. 

The only interesting part of all this is the use of the Dijkstra algorithm,
the addition of priority, link limits, zone population limits, all that. 

The actually cool part was dijkstra with extra steps. 
But, big but, that is like 10% of this if I'm being very generous. 
It could be fun if you make your own visualizer but I genuinely don't have 
the time to be doing extra fancies now.

## ALGORITHM

**1. Shortest route.** `Scout.shawty()` runs Dijkstra from the end zone back
to the start. Entering a normal or priority zone costs 1 turn, a restricted
zone costs 2, and blocked zones are skipped. The cost is a pair
`(turns, -priority zones)`, so when two routes take the same number of turns,
the one through more priority zones wins.

**2. Alternative routes.** `Scout.routes()` takes the cheapest route, then
runs Dijkstra again with each of its middle zones banned in turn. Every new
route is searched the same way, up to 6 routes in total. Routes are computed
once, not recalculated during the simulation.

**3. Sharing the drones.** `Planner.assign()` gives each drone the route where
it would arrive first. A route that already carries `m` drones and can carry
`c` per turn (its narrowest zone or link) is estimated at
`cost + m // c` turns, so busy routes get more expensive and drones spill
over to the next route.

**4. One turn.** `Simulation.step()` plays a turn in two phases:
1. Drones in flight towards a restricted zone land. They have no choice, so
   their spot was reserved when they left (the `pending` counter).
2. The other drones try to move, those closest to the end first, so a drone
   can enter a zone that another drone leaves on the same turn. A drone moves
   only if the next zone has room and the link is not full, otherwise it waits.

The start and end zones have no capacity limit. Link capacity counts both
directions, and a drone in flight counts on its link for both turns.

**5. Safety net.** `Simulation.best()` runs the multi-route version and the
single-route version and keeps the faster one. Drones on different routes
can block each other, so this guarantees the extra logic never makes a map
worse. A run stops with an error if it exceeds the hard turn limit of
`4 * (drones + zones) + 10` turns, which only happens if drones get stuck.

**Complexity.** With V zones, E connections and N drones:
- Dijkstra: O((V + E) log V).
- Finding up to 6 routes: at most 6 * V Dijkstra runs, done once.
- Assigning drones: O(N * routes).
- One turn: O(N log N), because of the sort. The number of turns grows with
  N when a bottleneck lets one drone through per turn, so a whole run is
  roughly quadratic in N. 1000 drones on the sample map take about a second.
- Memory: O(V + E + N), plus one route list per drone.

**Known limits.** The route split is an estimate and assumes routes do not
share zones. Routes are also only found by banning single zones, so some good
combinations are missed. A full scheduler that reserves zones for every future
turn would do better, which is why the Challenger map is not beaten.

## RESULTS

| Map | Drones | Turns | Target | Routes used |
|---|---|---|---|---|
| easy / linear path | 2 | 4 | 6 | 1 |
| easy / simple fork | 4 | 4 | 8 | 2 |
| easy / basic capacity | 4 | 4 | 6 | 1 |
| medium / dead end trap | 5 | 8 | 12 | 1 |
| medium / circular loop | 6 | 15 | 15 | 1 |
| medium / priority puzzle | 5 | 7 | 12 | 2 |
| hard / maze nightmare | 8 | 13 | 30 | 3 |
| hard / capacity hell | 12 | 16 | 35 | 2 |
| hard / ultimate challenge | 15 | 26 | 45 | 1 |
| challenger / impossible dream | 25 | 53 | 45 (record) | 4 |

Every mandatory map meets its target. The optional Challenger map does not
beat the 45 turn record.

## VISUAL REPRESENTATION

The output is colored in the terminal:
- Every zone name is printed in the color given in the map file
  (`orange`, `gold`, `crimson` and so on, `rainbow` cycles colors per letter).
  An unknown color is printed uncolored.
- Each turn starts with a dim turn number, so you can count turns at a glance.
- The map is listed with each zone's position, type, capacity and neighbors,
  with `[START]` and `[END]` tags, followed by the route found.
- The last line gives the turn count, the number of moves, and the turns per
  drone, and `routes used` shows how many different routes were given out.

Colors only appear on a terminal. When the output is piped, or with the
`--plain` flag, it prints the exact format from the subject (one line per
turn, like `D1-roof1 D2-corridorA`), without colors or turn numbers.

## INSTRUCTIONS

This program has a Makefile that does all the work for you.
Enter the project directory and run:

```
make install
make run
```

`make install` creates a virtual environment and installs flake8 and mypy.
`make run` runs the default map, `config.txt`.

To run another map, or several at once:

```
python3 main.py maps/easy/02_simple_fork.txt
python3 main.py maps/easy/*.txt
```

Add `--plain` to turn the colors off.

Other rules: `make debug` (runs pdb), `make lint`, `make lint-strict`
and `make clean`.

That's about it.
You can make your own maps,
you can mess with the config file or whatever, the world's your oyster.

## RESOURCES

I used AI for the very tedious input parsing, and for formatting, because 
with the new 42 curriculum we need to have a README.md, be flake8 compliant,
be mypy compliant, and also have docstrings that need to be google format compliant (that last one is not enforce but it's expected).
I don't like spending half my project time on documentation so there's that.

I also had a lot of explanation from AI to understand core topics for the project. Debugging was mostly done by hand since I was a smartypant about my design. 
AI was also used to brainstorm on the project architecture and task order.

## EXTRAS
If you want to see a clearer run than the text output, 
I'm sorry I didn't make a visualizer for you, I was short on time. 
ALTHOUGHBEIT, you can run this with pdb to run the code line by line and 
essentially simulate a run.  
It gets messy with complicated maps so and there are a lot of 
less interesting things in the code so you can try to run this.
It's supposed to be a more easy way to go through the pseudo simulation.


```
python3 -m pdb -c "b algo.py:36" -c "b algo.py:131" -c "b simulation.py:78" -c "c" main.py --plain maps/easy/02_simple_fork.txt
```

If this doesn't work the way you intented or hoped, I blame python and pdb.

