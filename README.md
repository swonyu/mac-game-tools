# Mac Game Tools

A few shell and Python utilities for a local Steam library on macOS. Preview a CrossOver launch, check the bottle layout, switch renderers, or make a Markdown compatibility table from your own notes. The library tools run offline. Launching the Steam client can use the network.

## Start with a sample

Use Python 3.10 or newer and Bash. The example titles and results are fictional.

```sh
python3 data/make_triage.py example
python3 -m unittest discover -s tests
```

The tests use temporary folders, a fake launcher and generated binary records. No game, Steam install or CrossOver license is required for the tests.

## CrossOver

The default bottle is named `Steam`. Set `BOTTLE` to another bottle name, `BOTTLES` to its parent folder, or `CX_BIN` to the CrossOver bin directory as needed.

- `./troubleshoot.sh` shows whether the expected files and a recognized renderer setting are present. It leaves out paths, hardware details, login data, running processes, library contents and logs.
- `./launch-game.sh` previews a Steam launch. Add a numeric app ID to preview a game. Supply the launch flag as the first argument to start the client.
- `./switch-renderer.sh dxmt` previews a renderer change. The choices are `d3dmetal`, `dxmt`, `dxvk` and `wined3d`. Compatibility varies. Make a separate backup and quit all programs in the bottle before using the apply flag.

```sh
./launch-game.sh --launch
./switch-renderer.sh dxmt --apply
```

The two commands above are independent examples. The switch script never stops programs for you. It saves the original file as `cxbottle.conf.before-renderer` next to the bottle configuration and refuses to overwrite an earlier backup. To undo, quit the bottle, preserve any newer edits, then restore the saved file as `cxbottle.conf`.

## Local catalog

The optional cache parser accepts a path to a Steam `packageinfo.bin` file. It prints a count by default. The package cache can include tools and unrelated entries and cannot prove ownership. Formats vary between client versions. To match cached IDs against your own offline catalog, use the pipeline below with local paths.

```sh
python3 data/owned_library.py /path/to/packageinfo.bin --list | python3 data/resolve_names.py /path/to/catalog.json
```

Follow the [sample catalog](example/catalog.json) format. Place a catalog and optional [ratings](example/ratings.json) and [local results](example/results.json) in a separate directory, then pass that directory to `data/make_triage.py`. Local results take precedence over ratings. Unknown entries stay untested. Keep caches, app IDs, notes, backups and generated reports private.

The utilities include no client, games, account export, game library or compatibility database.
