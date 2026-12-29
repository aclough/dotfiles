#!/bin/bash
# Hyprland with an xmonad-flavoured config.  Assumes setup-wayland.sh has been
# run for the shared bits (waybar, fuzzel, swaylock, wpaperd, wlogout...).

set -e

sudo apt install -y hyprland hyprland-qtutils xdg-desktop-portal-hyprland xdg-desktop-portal-gtk \
    xwayland nemo mako-notifier mate-polkit grim slurp playerctl hypridle papers

# The package enables hypridle as a user service for every user, including the
# login screen's, where it has no config and crash-loops on every boot.
# hyprland.conf starts it instead.  Waybar's package does the same, and at the
# login screen there's no layer shell for it to draw on.
sudo systemctl --global disable hypridle.service waybar.service

# The location service hangs while starting on about half of all boots and is
# killed after 90 seconds, leaving a failed unit.  Nothing here uses location.
sudo systemctl mask geoclue.service

mkdir -p ~/.config/hypr ~/.config/mako ~/.local/bin
ln -sfn ~/dotfiles/hyprland.conf ~/.config/hypr/hyprland.conf
ln -sfn ~/dotfiles/mako.conf ~/.config/mako/config
ln -sfn ~/dotfiles/hypridle.conf ~/.config/hypr/hypridle.conf
ln -sfn ~/dotfiles/screenshot.sh ~/.local/bin/screenshot.sh

# With no default set, PDFs open in Calibre's e-book viewer
xdg-mime default org.gnome.Papers.desktop application/pdf

# Per-machine monitor layout, if this machine has one
if [ -f ~/dotfiles/hyprland-"$(hostname)".conf ]; then
    ln -sfn ~/dotfiles/hyprland-"$(hostname)".conf ~/.config/hypr/host.conf
else
    [ -e ~/.config/hypr/host.conf ] || touch ~/.config/hypr/host.conf
fi

Hyprland --verify-config

echo "Log out and pick Hyprland at the login screen."
