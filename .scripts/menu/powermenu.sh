#!/usr/bin/env bash

shutdown='Shutdown'
reboot='Reboot'
lock='Lock'
suspend='Suspend'
logout='Logout'
back='Back'

confirm() {
	echo -e "Yes\nNo" | rofi -markup-rows -dmenu -mesg 'Are you Sure?' -theme-str 'inputbar { enabled: false; }'
}

run_rofi() {
  (echo -e "$shutdown\n$reboot\n$lock\n$suspend\n$logout\n$back" | rofi -dmenu -theme-str 'inputbar { enabled: false; }') || run_cmd --back
}

run_cmd() {
  if [[ $1 == '--back' ]]; then 
    $HOME/.scripts/menu/menu.sh
  else 
	  selected="$(confirm)"
	  echo "$selected"
	  if [[ "$selected" =~ "Yes" ]]; then
		  if [[ $1 == '--shutdown' ]]; then
			  systemctl poweroff
		  elif [[ $1 == '--reboot' ]]; then
			  systemctl reboot
		  elif [[ $1 == '--suspend' ]]; then
			  systemctl suspend
		  elif [[ $1 == '--logout' ]]; then
        hyprctl dispatch exit
      elif [[ $1 == '--lock' ]]; then
        hyprlock
      fi
	  else
	    $HOME/.scripts/menu/powermenu.sh
    fi
	fi
}

chosen="$(run_rofi)"
case ${chosen} in
    $shutdown) run_cmd --shutdown;;
    $reboot) run_cmd --reboot;;
    $lock) run_cmd --lock;;
    $suspend) run_cmd --suspend;;
    $logout) run_cmd --logout;;
    $back) run_cmd --back;;
esac
