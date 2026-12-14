_this project was made as part of the 42 curriculum by mchopin_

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

## INSTRUCTIONS

This program has a makefile that does all the work for you.
Enter the project directory. run
```
```
```
```make run``
then 
````
```make run`


That's about it.
You can make your own maps,
you can mess with the config file or whatever, the world's your oyster.

```
```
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


````
```
python3 -m pdb -c "b algo.py:36" -c "b algo.py:131" -c "b simulation.py:57" -c "c" main.py --plain maps/easy/02_simple_fork.txt````

If this doesn't work the way you intented or hoped, I blame python and pdb.

