# generic lego ev3 vending machine system
This repository contains the program for the generic lego ev3 vending machine which is shown and explained [here](https://youtu.be/ScNfbOpL-O4).
The program consists of a python script which can be run on the [ev3dev](https://www.ev3dev.org/) operating system. The [python language bindings](https://github.com/ev3dev/ev3dev-lang-python) were used to control motors/read sensors connected to the brick.  
## Notes
- key handling could be improved: product selection needs to be "timed well", see video
- ignored multithreading shared object locking, exceptions wont be handled
