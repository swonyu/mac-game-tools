# Mac Game Tools

A few shell and Python utilities for a local Steam library on macOS. Preview a CrossOver launch, check the bottle layout, switch renderers, or make a Markdown compatibility table from your own notes. The library tools run offline. Launching the Steam client can use the network.

## Start with a sample

Use Python 3.10 or newer and Bash. Run these commands from the repository root. The example titles and results are fictional.

```sh
python3 data/make_triage.py example
./launch-game.sh 101
./switch-renderer.sh dxmt
python3 -m unittest discover -s tests
```

The first command prints a four-row Markdown table. **Sample Canal Race** shows **Tested locally** because [results.json](example/results.json) marks it as `works` with `d3dmetal`. **Example Moon Garden** shows **Requires setup** because [ratings.json](example/ratings.json) lists tweaks. The script reads those files without running a game.

Both shell commands print **Preview only**. They skip the installation checks, so a preview can succeed even on a Mac without CrossOver. The [tests](tests/test_tools.py) use temporary folders, a fake launcher and generated binary records. No game, Steam install or CrossOver license is required.

## CrossOver

The default bottle is named `Steam`. Set `BOTTLE` to another bottle name, `BOTTLES` to its parent folder, or `CX_BIN` to the CrossOver bin directory as needed.

- `./troubleshoot.sh` shows whether the expected files and a recognized renderer setting are present. It leaves out paths, hardware details, login data, running processes, library contents and logs.
- `./launch-game.sh` previews a Steam launch. Add a numeric app ID to preview a game.
- `./switch-renderer.sh dxmt` previews a renderer change. The choices are `d3dmetal`, `dxmt`, `dxvk` and `wined3d`. Compatibility varies.

### Launch Steam

To start the client, supply the launch flag first. An optional numeric app ID goes after it.

```sh
./launch-game.sh --launch
```

### Change the renderer

Quit Steam and every other program in the bottle, then make a separate backup. The switch script never stops programs for you. To apply the previewed change to `dxmt`, run this command with the bottle stopped.

```sh
./switch-renderer.sh dxmt --apply
```

The script saves the original file as `cxbottle.conf.before-renderer` next to the bottle configuration and refuses to overwrite an earlier backup. To undo, quit the bottle, preserve any newer edits, then restore the saved file as `cxbottle.conf`.

If the [renderer editor](data/renderer.py) reports an ambiguous configuration, check for duplicate `[EnvironmentVariables]` sections or repeated `CX_GRAPHICS_BACKEND` lines. The editor stops before creating a backup in that case. A recognized setting in the diagnostics only means the script found a matching line.

## Local catalog

The optional cache parser accepts a path to a Steam `packageinfo.bin` file. It prints a count by default. The package cache can include tools and unrelated entries and cannot prove ownership. Formats vary between client versions. To match cached IDs against your own offline catalog, use the pipeline below with local paths.

```sh
python3 data/owned_library.py /path/to/packageinfo.bin --list | python3 data/resolve_names.py /path/to/catalog.json
```

Follow the [sample catalog](example/catalog.json) format. Place `catalog.json` and any optional `ratings.json` and `results.json` files in a separate directory. Use the same app ID string as the key in each file, then pass that directory to `data/make_triage.py`. Keep caches, app IDs, notes, backups and generated reports private.

For games and demos, a local status of `works` or `broken` takes priority. If you only recorded the status, [the table generator](data/make_triage.py#L35-L48) leaves the renderer and note as dashes. That keeps a failed run from picking up a success note from another rating. The [local verdict test](tests/test_tools.py#L40-L46) checks both outcomes. Other item types go under **Tools or DLC**.

The utilities include no client, games, account export, game library or compatibility database.
