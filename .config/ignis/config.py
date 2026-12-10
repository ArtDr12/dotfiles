import base64, hashlib, os, subprocess, signal
from gi.repository import Gio, GLib
from ignis.app import IgnisApp
from ignis.widgets import Widget
from ignis.services.mpris import MprisService, MprisPlayer

mpris = MprisService.get_default()

def format_time(seconds: float | int | None) -> str:
    if not seconds or seconds < 0: return "0:00"
    total = int(seconds)
    mins, secs = divmod(total, 60)
    hours, mins = divmod(mins, 60)
    return f"{hours}:{mins:02d}:{secs:02d}" if hours else f"{mins}:{secs:02d}"

def get_thumbnail(meta: dict, fallback_url: str | None) -> str:
    uri = meta.get("mpris:artUrl", "")
    if uri.startswith("data:image"):
        digest = hashlib.md5(uri.encode()).hexdigest()
        path = f"/tmp/ignis_mpv_{digest}.png"
        if not os.path.exists(path):
            _, encoded = uri.split(",", 1)
            with open(path, "wb") as f: f.write(base64.b64decode(encoded))
        return path
    return fallback_url or "audio-x-generic-symbolic"

def set_mpv_volume(scale) -> None:
    subprocess.Popen(["playerctl", "-p", "mpv", "volume", f"{scale.value / 100:.2f}"])

def quit_mpv_instance(player: MprisPlayer) -> None:
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    bus_name = None
    for attr in dir(player):
        obj = getattr(player, attr, None)
        gproxy = getattr(obj, "gproxy", None)
        if gproxy and hasattr(gproxy, "get_name"):
            bus_name = gproxy.get_name()
            break

    if not bus_name:
        names = bus.call_sync(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "ListNames",
            None,
            None,
            Gio.DBusCallFlags.NONE,
            -1,
            None,
        ).unpack()[0]
        mpv_names = [n for n in names if n.startswith("org.mpris.MediaPlayer2.mpv")]
        if not mpv_names:
            return
        bus_name = mpv_names[0]

    if ".instance" in bus_name:
        pid_str = bus_name.rsplit(".instance", 1)[-1]
        if pid_str.isdigit():
            os.kill(int(pid_str), signal.SIGTERM)
            return

    pid = bus.call_sync(
        "org.freedesktop.DBus",
        "/org/freedesktop/DBus",
        "org.freedesktop.DBus",
        "GetConnectionUnixProcessID",
        GLib.Variant("(s)", (bus_name,)),
        None,
        Gio.DBusCallFlags.NONE,
        -1,
        None,
    ).unpack()[0]
    os.kill(pid, signal.SIGTERM)

def build_mpv_card(player: MprisPlayer) -> Widget.Box:
    return Widget.Box(
        vertical=True,
        css_classes=["mpv-widget"],
        spacing=8,
        child=[
            Widget.Button(
                halign="end",
                css_classes=["mpv-close-btn"],
                child=Widget.Icon(image="window-close-symbolic"),
                on_click=lambda _: quit_mpv_instance(player),
            ),
            Widget.Picture(
                height=120,
                content_fit="scale_down",
                image=player.bind(
                    "metadata",
                    transform=lambda meta: get_thumbnail(meta, player.art_url),
                ),
            ),
            Widget.Box(
                vertical=True,
                spacing=2,
                child=[
                    Widget.Label(
                        label=player.bind("title", transform=lambda t: t or "mpv"),
                        max_width_chars=25,
                        ellipsize="end",
                    ),
                    Widget.Label(
                        label=player.bind("artist", transform=lambda t: t or "Unknown Artist"),
                        max_width_chars=25,
                        ellipsize="end",
                        css_classes=["author"]
                    )
                ]
            ),
            Widget.Box(
                vertical=True,
                spacing=2,
                child=[
                    Widget.Scale(
                        min=0,
                        max=player.bind("length", transform=lambda l: l if l and l > 0 else 1),
                        value=player.bind("position", transform=lambda pos: pos or 0),
                        on_change=lambda s: player.set_position(s.value),
                        css_classes=["mpv-progress-slider"],
                    ),
                    Widget.CenterBox(
                        start_widget=Widget.Label(
                            label=player.bind("position", transform=format_time),
                            css_classes=["mpv-time"],
                        ),
                        end_widget=Widget.Label(
                            label=player.bind("length", transform=format_time),
                            css_classes=["mpv-time"],
                        ),
                    ),
                ],
            ),
            Widget.Box(
                halign="center",
                spacing=8,
                child=[
                    Widget.Button(
                        child=Widget.Icon(image="media-skip-backward-symbolic"),
                        on_click=lambda _: player.previous(),
                    ),
                    Widget.Button(
                        child=Widget.Icon(
                            image=player.bind(
                                "playback_status",
                                transform=lambda s: "media-playback-pause-symbolic"
                                if s == "Playing"
                                else "media-playback-start-symbolic",
                            )
                        ),
                        on_click=lambda _: player.play_pause(),
                    ),
                    Widget.Button(
                        child=Widget.Icon(image="media-skip-forward-symbolic"),
                        on_click=lambda _: player.next(),
                    ),
                ],
            ),
            Widget.Box(
                spacing=6,
                child=[
                    Widget.Icon(image="audio-volume-high-symbolic"),
                    Widget.Scale(
                        min=0,
                        max=100,
                        step=5,
                        value=100,
                        hexpand=True,
                        on_change=set_mpv_volume,
                        css_classes=["mpv-volume-slider"],
                    ),
                ],
            ),
        ],
    )


def mpv_widget() -> Widget.Box:
    return Widget.Box(
        child=mpris.bind(
            "players",
            transform=lambda players: [
                build_mpv_card(p)
                for p in players
                if "mpv" in (p.desktop_entry + p.identity).lower()
            ],
        )
    )


Widget.Window(
    namespace="mpris",
    anchor=["top", "right"],
    child=mpv_widget(),
    visible=mpris.bind(
        "players",
        transform=lambda players: any(
            "mpv" in (p.desktop_entry + p.identity).lower() for p in players
        ),
    ),
    margin_right=210,
    margin_top=-10
)

app = IgnisApp.get_default()
app.apply_css(os.path.expanduser("~/.config/ignis/style.scss"))
