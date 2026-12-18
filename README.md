# Youtube Player

## Description
Simple console interface for selecting Youtube playlists and playing random videos from them.
Run with ```python play_music.py```.

## Requirements 
- The [ConsoleListInterface](https://github.com/MihneaZar/ConsoleListInterface) for the MenuInterface class;
- The [PyYAML](https://pypi.org/project/PyYAML/) library for the main menu structure.

## How to Use
The interface is simple. It has the following options:
- ```Play``` -> play a randomly selected video from any of the selected playlists;
- ```playlists``` -> select and deselect playlists to be considered for playing random videos;
- ```Add``` -> add playlist by inputing its url;
- ```Remove``` -> remove selected playlists from the application (```Yes``` must be typed exactly that way to confirm removal);
- ```Update``` -> update all selected playlists, in case videos were added/removed or the name was changed;
- ```Exit``` -> exit application (can be done with ```Esc``` or ```Backspace``` as well).

## Play directly
Play a random video from the last selected playlists with ```python play_music.py -p``` or ```python play_music.py --play```. <br>
The [Dir-Explorer README](https://github.com/MihneaZar/dir-explorer/blob/main/README.md#creating-a-windows-alias) explains how to create Windows aliases and use a hotkey manager to create a hotkey for this application. <br>
You can create a hotkey for adding/removing playlists, and one for playing videos directly.

## Additional Information
The commands ```python dir_explorer.py -h``` or ```python dir_explorer.py --help``` explain how to give a path argument to the Dir-Explorer. <br>
Typing ```?``` while in the app will open the help menu. <br><br>
Only tested on Windows 11.

-------------------------------------------------------------------------

*Copyright (c) 2026 Mihnea Bogdan Zarojanu*