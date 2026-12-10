#!/usr/bin/env bash

wallpaper='Change Wallpaper'
powermenu='Manage Session'
update='System Update'
shaders='Shaders'
music='Music'
exit='Exit'

run_rofi() {
	echo -e "$wallpaper\n$update\n$powermenu\n$shaders\n$music\n$exit" | rofi -dmenu -theme-str 'inputbar { enabled: false; }'
}

run_cmd() {
	if [[ $1 == '--wallpaper' ]]; then
    $HOME/.scripts/menu/wallpaper.sh
  elif [[ $1 == '--powermenu' ]]; then
    $HOME/.scripts/menu/powermenu.sh
  elif [[ $1 == '--update' ]]; then 
    kitty $HOME/.scripts/update.sh
  elif [[ $1 == '--shaders' ]]; then
    $HOME/.scripts/menu/shaders.sh
  elif [[ $1 == '--music' ]]; then
    $HOME/.scripts/menu/music.sh
  else
    exit 0
  fi
}

chosen="$(run_rofi)"
case ${chosen} in
  $wallpaper) run_cmd --wallpaper;;
  $powermenu) run_cmd --powermenu;;
  $update) run_cmd --update;;
  $shaders) run_cmd --shaders;;
  $music) run_cmd --music;;
  $exit) run_cmd;;
esac
