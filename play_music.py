from ConsoleListInterface import MenuInterface, cls, moveCursor
from pytubefix import Playlist, exceptions
from termcolor import colored
from readchar import key
import urllib
import yaml
import json
import sys
import os

HOMEPATH = os.path.dirname(os.path.realpath(__file__))
DATAPATH = f"{HOMEPATH}\\data"
YTDATA   = f"{DATAPATH}\\ytdata.json"

SELECTED = "selected playlists"

LINK   = "link"
VIDEOS = "videos"

HELPPAGE = f"""{colored('Menu controls', 'red')}

    - arrow keys -> moving between options in the current menu.
    - enter      -> if the selected item is a submenu, enter said submenu.
                 -> if the selected item is an option, choose said option.
    - ctrl+u     -> update printed menu (if the menu or the console size was changed).
    - '?'        -> display current help page.
    - escape     -> exit menu (also backspace).
"""


# testing yt data file and repairing it if it's broken or it doesn't exist yet
try:
    json.load(open(YTDATA, encoding="utf-8")) # reading automplete file
except (FileNotFoundError, UnicodeDecodeError, json.decoder.JSONDecodeError):
    # fixing yt data file
    with open(YTDATA, 'w', encoding='utf-8') as file:
        json.dump({}, file)
    yt_data = {}


def main():
    # play directly from selected playlists
    if '-p' in sys.argv or "--play" in sys.argv:
        pass
        return

    menu_structure = yaml.safe_load(open(f"{DATAPATH}/main_menu.yaml"))

    yt_data = json.load(open(YTDATA, encoding="utf-8"))
    if SELECTED not in yt_data or not isinstance(yt_data[SELECTED], list):
        yt_data[SELECTED] = []

    menu = MenuInterface(menu_structure, dontPrintMenu=True, submenuColor="red", optionColor="light_red", 
                         pointerColor="light_red", helpColor="red", edgeColor="red")
    menu.configure(helpPage=HELPPAGE)

    menu.addOptions([], {f"'{pl}'": None for pl in yt_data if pl != SELECTED}, "playlists", dontPrintMenu=True)
    # showing selected playlists
    for new_playlist in yt_data[SELECTED]:
        changes = MenuInterface.selectMultipleOptions([], f"'{new_playlist}'",
                                                    [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')
        
        menu.changeOptionNames([], changes, dontPrintMenu=True)
        
    menu.removeOptions([], ["playlists"])

    while True:
        path = menu.interactWithMenu()

        path = path[0]

        # if path == "Play":

        # select/deselect options
        if path[0] == "'":
            new_playlist = path[1:path.rfind("'")]

            changes = MenuInterface.selectMultipleOptions([f"'{playlist}'" for playlist in yt_data[SELECTED]], f"'{new_playlist}'",
                                                          [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')

            # selecting playlist
            if new_playlist not in yt_data[SELECTED]:
                yt_data[SELECTED].append(new_playlist)
            # deselecting playlist
            else:
                yt_data[SELECTED].remove(new_playlist)

            with open(YTDATA, 'w', encoding='utf-8') as file:
                json.dump(yt_data, file)

            menu.changeOptionNames([], changes)


        if path == "Add":
            link = menu.separateInteraction(function=lambda: input(colored("Playlist link: ", "red")), showCursor=True)
            playlist = Playlist(link)
            try:
                if playlist.title in yt_data:
                    menu.separateInteraction(message=colored("There is another playlist saved with the same title.\n", "red"))
                    continue
                menu.separateInteraction(message=colored(f"{len(playlist.videos)} videos found, adding playlist.\n", "red"))
            except (urllib.error.HTTPError):
                menu.separateInteraction(message=colored(f"Playlist with this link does not exist.\n", "red"))
            except (KeyError, exceptions.RegexMatchError):
                menu.separateInteraction(message=colored(f"Playlist is private. Set it to unlisted or public to add.\n", "red"))
            else:
                yt_data[playlist.title] = {LINK: playlist.playlist_url, VIDEOS: [video.watch_url for video in playlist.videos]}
                
                with open(YTDATA, 'w', encoding='utf-8') as file:
                    json.dump(yt_data, file)
                menu.addOptions([], {f"'{playlist.title}'": None}, "Add")  

        if path == "Remove":
            answer = menu.separateInteraction(function=lambda: input("Type 'Yes' to remove selected playlists: "), showCursor=True)

            if answer 


        # if path == "Update":


        if path in ["Exit", key.ESC, key.BACKSPACE]:
            menu.exitInterface()
            return


if __name__=="__main__":
    main()

