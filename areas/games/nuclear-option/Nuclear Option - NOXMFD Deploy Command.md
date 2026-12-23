---
uid: 35e42d7c-96ae-467f-8ded-9e8c5ea3c0bf
title: Nuclear Option - NOXMFD Deploy Command
kind: fact
source: self
date: 2026-12-20
tags: []
people: []
related: []
---

dotnet build /home/tylerkilburn/Git/NOXMFD/NOXMFD.csproj -c Release -t:CoreBuild -p:GameDir="/mnt/gaming/SteamLibrary/steamapps/common/Nuclear Option"
mkdir -p /home/tylerkilburn/Git/modr/games/nuclear-option/mods/forked/noxmfd
cp /home/tylerkilburn/Git/NOXMFD/bin/Release/netstandard2.1/NOXMFD.dll /home/tylerkilburn/Git/modr/games/nuclear-option/mods/forked/noxmfd/NOXMFD.dll
/home/tylerkilburn/Git/modr/bin/modr nuclear-option apply --mp-safe
