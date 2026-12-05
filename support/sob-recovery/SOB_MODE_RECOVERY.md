# Restore inherited dismantling mode on Windows

Use this optional tool with SOB 1.0.3. It creates a separate manual save slot, then clears one eligible historical dismantling-mode assignment in that copy. The copy keeps its existing Recycler multiplier and accounting. Changing the canonical config cannot override a valid saved mode until that assignment is cleared.

1. In Space Haven, identify the affected manual save. For an autosave, load it and use stock **Save Game** to create a distinct manual slot first. Finish any away mission before saving. Close Space Haven and pause Steam Cloud or other folder synchronization for the save location.
2. Locate that slot's `save` folder under the active game's `savegames` directory. It contains files named `game` and `info`. In an interactive PowerShell window where you extracted the helper, run this example for a save stuck on Scrap:

   ```powershell
   python -B .\recover_sob_mode.py --checkpoint '<full path to the exact slot\save folder>' --expected-mode scrap
   ```

   If the saved mode you intend to clear is Blocks, use `--expected-mode blocks`. The helper requires Python 3, a fixed local NTFS volume, and a supported native format-21 checkpoint. It refuses already assigned Difficulty provenance, missing or duplicate mode entries, and unsupported paths or formats.
3. Review the displayed checkpoint, old mode and proposed new slot. If they match your intent and sync is paused, type **RECOVER**. Anything else cancels. The helper creates a new `SOB-Recovered-…` slot and keeps the original. Each deliberate invocation creates a distinct copy. Existing slots are preserved.
4. Set `dismantleMode=blocks` or `dismantleMode=scrap` in the active `configs/ScrapOrBlocks.properties`. Launch with SOB 1.0.3 enabled, select the newly named slot in stock **Load Game**, and continue saving normally. Future config edits take effect on this slot after a full restart. To return to the original, select its original slot.

The preview shows local paths. Share the result without private paths or save contents.
