from ConsoleListInterface import MenuInterface, moveCursor, waitForEnter
from pytubefix import Playlist, exceptions
from termcolor import colored
from secrets import choice
from readchar import key
import webbrowser
import cursor
import urllib
import yaml
import json
import sys
import os

HOMEPATH = os.path.dirname(os.path.realpath(__file__))
DATAPATH = f"{HOMEPATH}\\data"
YTDATA   = f"{DATAPATH}\\ytdata.json"

# currently selected playlists
SELECTED = "currently selected playlists"

# playlist data (link to playlist and list of links to videos)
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


def get_playlist(url, interaction_pos):
    moveCursor(interaction_pos, 3)
    print(colored("Getting playlist data...", "red"))
    playlist = Playlist(url)
    try:
        moveCursor(interaction_pos + 1, 3)
        if len(playlist.videos) == 0:
            raise KeyError
        print(colored(f"{len(playlist.videos)} videos found.\n", "red"))
    except (urllib.error.HTTPError):
        print(colored(f"Playlist with this link does not exist. Playlist might be private.\n", "red"))
        playlist = None
    except (KeyError, exceptions.RegexMatchError):
        print(colored(f"Playlist is private. Set it to unlisted or public to add.\n", "red"))
        playlist = None

    cursor.hide()
    moveCursor(interaction_pos + 3, 3)
    print("Press enter to continue.")
    waitForEnter()

    return playlist


def main():
    yt_data = json.load(open(YTDATA, encoding="utf-8"))
    if SELECTED not in yt_data or not isinstance(yt_data[SELECTED], list):
        yt_data[SELECTED] = []

    # play directly from selected playlists
    if '-p' in sys.argv or "--play" in sys.argv:
        if not yt_data[SELECTED]:
            print(colored("No playlist selected.", "red"))
            return

        # get videos from all selected playlists
        all_videos = []
        for playlist in yt_data[SELECTED]:
            all_videos += yt_data[playlist][VIDEOS]

        webbrowser.open(choice(all_videos))
        return

    menu_structure = yaml.safe_load(open(f"{DATAPATH}/main_menu.yaml"))

    menu = MenuInterface(menu_structure, dontPrintMenu=True, submenuColor="red", optionColor="light_red", 
                         pointerColor="light_red", helpColor="red", edgeColor="red")
    menu.configure(helpPage=HELPPAGE)

    # adding playlists to menu
    menu.addOptions([], {f"'{pl}'": None for pl in yt_data if pl != SELECTED}, "Add", dontPrintMenu=True)

    # selecting playlists that were selected before
    for selected_playlist in yt_data[SELECTED]:
        changes = MenuInterface.selectMultipleOptions([], f"'{selected_playlist}'", [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')
        
        menu.changeOptionNames([], changes, dontPrintMenu=True)

    menu.printList()

    while True:
        path = menu.interactWithMenu()

        path = path[0]

        # play random video from one of selected playlists
        if path == "Play":
            if not yt_data[SELECTED]:
                menu.separateInteraction(message=colored("No playlist selected.\n", "red"))
                continue

            # get videos from all selected playlists
            all_videos = []
            for playlist in yt_data[SELECTED]:
                all_videos += yt_data[playlist][VIDEOS]

            webbrowser.open(choice(all_videos))

        # select/deselect playlists
        if path[0] == "'":
            selected_playlist = path[1:path.rfind("'")]

            changes = MenuInterface.selectMultipleOptions([f"'{playlist}'" for playlist in yt_data[SELECTED]], f"'{selected_playlist}'",
                                                          [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')

            # selecting playlist
            if selected_playlist not in yt_data[SELECTED]:
                yt_data[SELECTED].append(selected_playlist)
            # deselecting playlist
            else:
                yt_data[SELECTED].remove(selected_playlist)

            with open(YTDATA, 'w', encoding='utf-8') as file:
                json.dump(yt_data, file)

            menu.changeOptionNames([], changes)


        # add playlist
        if path == "Add":
            url = menu.separateInteraction(function=lambda: input(colored("Playlist link: ", "red")), showCursor=True)
            playlist = menu.separateInteraction(function=lambda: get_playlist(url, menu.getInteractionPos()))

            # error when downloading playlist info
            if not playlist:
                continue

            if playlist.title in yt_data:
                menu.separateInteraction(message=colored("There is another playlist saved with the same title.\n", "red"))
                continue
                
            yt_data[playlist.title] = {LINK: playlist.playlist_url, VIDEOS: [video.watch_url for video in playlist.videos]}
            
            with open(YTDATA, 'w', encoding='utf-8') as file:
                json.dump(yt_data, file)
            menu.addOptions([], {f"'{playlist.title}'": None}, "Add")  

            menu.updatePos([option for option in menu.getItems()].index("Add"))

        # remove selected playlists
        if path == "Remove":
            answer = menu.separateInteraction(function=lambda: input(colored("Type", "red") + " Yes " + colored("to remove selected playlists: ", "red")), showCursor=True)

            if answer == "Yes":
                for selected_playlist in yt_data[SELECTED]:
                    # deselecting playlist for easier removal
                    changes = MenuInterface.selectMultipleOptions([f"'{playlist}'" for playlist in yt_data[SELECTED]], f"'{selected_playlist}'",
                                [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')
                    menu.changeOptionNames([], changes, dontPrintMenu=True)
                    
                    del yt_data[selected_playlist]

                menu.removeOptions([], [f"'{playlist}'" for playlist in yt_data[SELECTED]])

                yt_data[SELECTED] = []
                with open(YTDATA, 'w', encoding='utf-8') as file:
                    json.dump(yt_data, file)

                menu.updatePos([option for option in menu.getItems()].index("Remove"))

        # update playlist videos
        if path == "Update":
            # deselecting all playlists (just in menu) to update them easier
            # this is in case playlist name has changed
            for selected_playlist in yt_data[SELECTED]:
                changes = MenuInterface.selectMultipleOptions([f"'{playlist}'" for playlist in yt_data[SELECTED]], f"'{selected_playlist}'",
                            [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')
                menu.changeOptionNames([], changes, dontPrintMenu=True)
            menu.removeOptions([], [playlist for playlist in yt_data if playlist != SELECTED])

            new_yt_data = {SELECTED: []}
            for playlist_name in yt_data:
                # ignoring entry for currently selected playlists
                if playlist_name == SELECTED:
                    continue

                # updating selected playlists
                if playlist_name in yt_data[SELECTED]:
                    playlist = menu.separateInteraction(message=colored("Updating playlist ", "red") + colored(playlist_name, "light_red") + colored(":", "red"),
                                                        function=lambda: get_playlist(yt_data[playlist_name][LINK], menu.getInteractionPos() + 1))

                    new_yt_data[playlist.title] = {LINK: playlist.playlist_url, VIDEOS: [video.watch_url for video in playlist.videos]}

                    new_yt_data[SELECTED].append(playlist.title)

                # leave other playlists as they were
                else:
                    new_yt_data[playlist_name] = yt_data[playlist_name]

            yt_data = new_yt_data

            with open(YTDATA, 'w', encoding='utf-8') as file:
                json.dump(yt_data, file)

            # re-adding playlists to menu
            menu.addOptions([], {f"'{playlist}'": None for playlist in yt_data if playlist != SELECTED}, "Add", dontPrintMenu=True)
        
            # reselecting playlists that were selected before
            for selected_playlist in yt_data[SELECTED]:
                changes = MenuInterface.selectMultipleOptions([], f"'{selected_playlist}'", [f"'{playlist}'" for playlist in yt_data if playlist != SELECTED], 'x')
                
                menu.changeOptionNames([], changes, dontPrintMenu=True)
            
            menu.updatePos([option for option in menu.getItems()].index("Update"))

            menu.printList()


        if path in ["Exit", key.ESC, key.BACKSPACE]:
            menu.exitInterface()
            return


if __name__=="__main__":
    main()

