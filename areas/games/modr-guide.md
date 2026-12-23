---
uid: 7dbb5225-a82a-4cda-a968-4e0bc27d4c6b
title: modr-guide
kind: guide
source: adhoc
date: 2026-12-21
tags: []
people: []
related: []
---

# modr Guide

Game mod manager. Repo: `~/Git/modr`. Run `modr <command> --help` for any option.
`-n` / `--dry-run` previews a change without making it.

## Pick a game

```sh
modr games                  # list games
modr use nuclear-option     # set the game for this terminal tab
modr use                    # show the current game
modr use --clear            # forget it
modr -g nuclear-option status   # one-off, without `use`
```

## Everyday (Nuclear Option)

```sh
modr status                 # what's enabled, downloaded, linked, MP safe
modr apply -n               # preview
modr apply                  # link all enabled mods
```

`apply` removes anything in the game's mods folder that it isn't linking,
including mods you copied in by hand.

## Playing with friends

```sh
modr apply --mp-safe -n     # preview, lists what is left out
modr apply --mp-safe        # only mods marked multiplayer_safe: true
modr apply                  # back to the full set
```

Mark mods in `~/Git/modr/games/nuclear-option/manifests/mods.yaml`:

```yaml
mods:
  some-mod:
    multiplayer_safe: true  # false if not safe; omit if unsure
```

- Unmarked mods are left out by `--mp-safe`.
- A custom or forked mod with no entry needs one (`source: custom` or `forked`).
- Only works for games using the generic driver (Nuclear Option, Star Valor).

## Add, update, clean up

```sh
modr import <url-or-zip> -n          # preview
modr import <url-or-zip> --apply     # add and link
modr import <url> --disabled         # add but leave off
modr import <url> --slug my-name     # choose the mod ID

modr update -n                       # check all for updates
modr update <mod-id>                 # update one
modr tidy -n                         # preview cleanup of unused files and links
modr tidy
```

To turn a mod off, set `enabled: false` in `mods.yaml`, then `modr apply`.

## Your own mods

```sh
modr dev scaffold <name> -t csharp   # or -t xml (default)
modr dev build <mod>                 # build, then apply
modr dev build <mod> --no-apply
modr dev build <mod> -c Debug
```

`dev build` applies all enabled mods, so run `modr apply --mp-safe` again afterwards if needed.

NOXMFD build and deploy: [[Nuclear Option - NOXMFD Deploy Command]]

## RimWorld only

```sh
modr order                  # show load order
modr order -w               # write ModsConfig.xml
```

## Steam Deck (not Nuclear Option)

```sh
modr status -d              # include a Deck connection check
modr deck push -c           # test SSH only
modr deck push -n           # preview
modr deck push
modr deck pull -n           # pick Workshop mods from the Deck
modr deck pull --all        # include dependencies in the picker
modr deck pull --copy       # copy files from the Deck instead of SteamCMD
```

## After changing modr itself

```sh
cd ~/Git/modr && make build && make install
```
