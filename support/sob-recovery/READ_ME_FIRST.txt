# Scrap or Blocks?: Save Recovery Tool

This tool may help if your existing world is stuck on Scrap or Blocks
and changing the configuration file no longer works.

It creates a separate copy of your save. Your original world remains
untouched.


STEP 1: Prepare your game

1. Make sure Scrap or Blocks? 1.0.3 is installed and enabled.
2. Load the affected world and finish any active away missions.
3. Use Save Game to make a manual save. Give it a name you will recognize,
   such as Orion Rescue Checkpoint, and note the time you saved.
4. Close Space Haven completely.
5. In Steam, right-click Space Haven in your library, choose Properties,
   and turn off Steam Cloud for the game under General if the option is
   available. Pause any other service that syncs your save folder.


STEP 2: Install Python

Open PowerShell from the Windows Start menu. At the prompt, type this
command and press Enter.

    python --version

If the result begins with Python 3, skip to Step 3. Otherwise, go to

    https://www.python.org/downloads/windows/

- If you choose Python Install Manager, install it, open a fresh PowerShell
  window, and run the following command to install Python 3.

    py install 3.14

- If you use a traditional Python 3 installer with an "Add Python to PATH"
  checkbox, select it before installing. This lets PowerShell find Python.

Close PowerShell, open it again, and try python --version. If it still
fails or opens the Store, use the fix for your installation method.

- Install Manager: In Windows Start, search for Manage app execution aliases.
  Turn on the Python (default) alias. If it is on already, turn it off and
  back on. Reopen PowerShell and retry.
- Traditional installer: Open Windows Installed apps, select your Python 3
  installation, and choose Modify if offered. Enable the option to add
  Python to your environment variables, or run the installer with the PATH
  option selected. If the Store still opens, turn off the App Installer
  shortcut for python.exe in Manage app execution aliases.

If python still fails, try the following. If it prints Python 3, use
py -3 in place of python at the start of the command in Step 5.

    py -3 --version

If neither command works, see the official Windows troubleshooting at
https://docs.python.org/3.14/using/windows.html#troubleshooting.


STEP 3: Find your save folder

1. In Steam, right-click Space Haven in your library and choose
   Manage > Browse local files.
2. Open savegames. Open the folder for the manual save you made, then open
   its save subfolder. You should see two files named game and info.
3. Click the File Explorer address bar, then press Ctrl+C to copy the
   full folder path. You are copying the path of the save folder itself.

Example only

    D:\SteamLibrary\steamapps\common\SpaceHaven\savegames\Orion Rescue Checkpoint\save

If your manual save is missing there, check the data folder of the launcher
or profile you used in Step 1, if it lists one. Otherwise, search for the
unique manual-save name in File Explorer from This PC. Use the save time
and the game and info files in savegames\<slot>\save to confirm the match.
If several copies match or you find only a cloud copy, stop and ask for help.
Leave the folders and files as they are.


STEP 4: Open the recovery tool

1. Right-click the downloaded ZIP and choose Extract All.
2. Open the extracted folder containing recover_sob_mode.py.
3. Click the File Explorer address bar, type the following, and press Enter.

    powershell

   A PowerShell window should open in that folder.


STEP 5: Run the recovery command

For a world stuck on Scrap, use this command. Replace YOUR SAVE PATH with
the path copied in Step 3. Keep the quotation marks and use one line.

    python -B .\recover_sob_mode.py --checkpoint "YOUR SAVE PATH" --expected-mode scrap

Here is a complete example using the fictional save in Step 3.

    python -B .\recover_sob_mode.py --checkpoint "D:\SteamLibrary\steamapps\common\SpaceHaven\savegames\Orion Rescue Checkpoint\save" --expected-mode scrap

For a world stuck on Blocks, use --expected-mode blocks. The expected mode
is the old mode the world is stuck on. You choose the mode you want in Step 7.


STEP 6: Confirm recovery

The tool shows the selected save, its current saved dismantling mode, and
the name of the recovered copy. Check all three before going ahead. Make
sure the game is still closed and sync is paused.

Type the following in capital letters, then press Enter.

    RECOVER

Wait for the message beginning with Created SOB-Recovered-. Keep that slot
name so you can find it in the game. If the tool reports an error, stop.
Leave the save files alone and follow the troubleshooting in Step 9.


STEP 7: Choose your dismantling mode

With the game closed, find the active configs folder. In a standard Steam
setup it is in the game folder, next to savegames. If you play through a
separate profile or launcher, check the active data folder it uses.

Open the existing file with the exact name ScrapOrBlocks.properties.
To see the full filename in File Explorer, turn on File name extensions
from the View menu (under Show on Windows 11). Right-click the file,
choose Open with, and select Notepad.

Change the line beginning with dismantleMode= to one of these.

    dismantleMode=blocks

    dismantleMode=scrap

Press Ctrl+S to save the change in the same file. Use Save rather than
Save As to keep the .properties extension. Leave the other settings alone.

If you cannot find the file, check that SOB 1.0.3 is enabled. Launch the
same game profile, load your world once, then close the game and check
again. If the file is still missing or several copies could be active,
ask for help locating the right one before making any changes.


STEP 8: Load your recovered world

1. Launch Space Haven the same way as in Step 1, with SOB 1.0.3 enabled.
2. Open Load Game and select the new slot beginning with SOB-Recovered-.
   Use the name shown by the tool to pick the right one.
3. Load it and try dismantling an ordinary, intact piece of equipment.
   Ship hulls still produce scrap in either mode.

The recovered copy keeps its existing Recycler multiplier and accounting.
Your original save is still available in Load Game. After any future
configuration change, fully close and restart the game before loading
the recovered world.

Once you have confirmed that the recovered world works correctly, close
Space Haven. You may then re-enable Steam Cloud and resume any
synchronization services you paused. If a cloud save conflict appears, do
not overwrite either copy until you have identified the correct save.


STEP 9: Troubleshooting and limitations

- Python is not recognized. Follow Step 2 and reopen PowerShell. If
  py -3 --version works, use the py -3 shortcut described there.
- The script cannot be found. Open PowerShell from the extracted folder
  as in Step 4. Check that recover_sob_mode.py is in that folder.
- The save cannot be found. Check the full path and quotation marks.
  The path must end in the save subfolder containing game and info.
  If your folder name includes a dollar sign, use single quotes around
  the path. Write any apostrophe inside those quotes twice.
- The saved mode does not match. Check that you picked the intended
  manual save. Use the mode the world was stuck on, even if your
  configuration file now says something different. If you are unsure
  which mode was saved, stop and ask for help.
- The tool refuses the save. Read its message. It checks for a closed game
  and a complete, supported manual save with one eligible historical mode.
  Saves with a mode chosen in Difficulty are ineligible, as are saves with
  a missing or duplicate mode entry. Stop if the save is refused. Leave
  the save files alone and keep the safety checks in place.
- The recovered world is missing from Load Game. Check for the Created
  message and look for the exact new slot next to the original under
  savegames. Start the game fresh using the same profile as in Step 1.
  If the slot still does not appear, ask for help before moving any files.

The tool supports Windows with Python 3 and local manual saves in the
game's format 21 on a fixed NTFS drive. Temporary slots, active away
missions, network drives, redirected folders, and cloud placeholders
are unsupported. Other operating systems and other save formats have
not been validated.

Keep your full folder paths and save contents private. See
SOB_MODE_RECOVERY.md for technical details.
