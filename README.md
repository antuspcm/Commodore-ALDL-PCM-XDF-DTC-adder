```
 ___ ___ _____  _______      _____ _______ ______
|   |   |     \|    ___|    |     \_     _|      |
|-     -|  --  |    ___|    |  --  ||   | |   ---|
|___|___|_____/|___|        |_____/ |___| |______|
```

**Adder for ALDL Commodore PCMs. By Antus / PCMHacking**

A utility for automatically locating and defining DTC flags in  
Holden Commodore ALDL PCM binary files, and updating an associated XDF.

**SCREENSHOT**
![XDF DTC Screenshot](screenshot.png)


**WHAT THIS DOES**

This application scans Holden ALDL PCM BIN files and attempts to locate DTC
structures by:

Matching enough of a known byte pattern. Most of the cars are very similar, 
though they do change between models.

Detecting strings of BB bytes in close proximity 
(Remove this check if needed for some manual tunes).

Once DTCs are identified, the tool updates the loaded XDF by removing existing
DTC entries if they are filed under a category which contains DTC and then inserting
newly generated flags.

**USAGE**

Load a BIN file

Load the corresponding XDF

Search for DTCs

If DTCs are found, update the XDF

Inspect the results in the viewer if required

Save the updated XDF using a new filename

The app will let you know if the XDF is too old and needs to be updated by loading a newer tunerpro first.
