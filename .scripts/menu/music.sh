#!/usr/bin/env bash

all='All'
back='Back'

run_rofi() {
  ((echo "$all"; for a in $HOME/Music/Playlists/*; do echo -e "$(basename "${a%.*}")"; done; echo "$back") | rofi -dmenu -p "Choose a playlist") || run_cmd --back
}

run_cmd() {
  if [[ $1 == '--all' ]]; then 
    mpv --no-video --shuffle $HOME/Music/
  elif [[ $1 == '--back' ]]; then
    $HOME/.scripts/menu/menu.sh 
  else 
    mpv "$HOME/Music/Playlists/$chosen.m3u" --no-video --shuffle  
  fi
}

chosen="$(run_rofi)"
case ${chosen} in 
  $all) run_cmd --all;;
  $back) run_cmd --back;; 
  *) run_cmd ${chosen};;
esac
