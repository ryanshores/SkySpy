# Pi receiver

Copy docker-compose.receiver.yml, docker-compose.pi-uat.yml, scripts/radio, feed.py and skyspy-feed.service to /srv/skyspy/receiver. Use a Docker-enabled Pi account with systemd user lingering enabled. Keep SDR++ Server disabled at boot. In SDR++ select the same RTL-SDR serial as UAT and close playback before returning to UAT.

Set ADSB_SDR_SERIAL and UAT_SDR_SERIAL to distinct device serials in /srv/skyspy/.env. Set FEEDER_LAT, FEEDER_LON and, when known, FEEDER_ALT_M. Leave the receiver HTTP binding on loopback port 8080. Set MINI_IP in /srv/skyspy/receiver/feed.env to the mini's LAN IPv4 address. Reserve both host addresses in DHCP.

```sh
cd /srv/skyspy
docker compose --env-file .env -f receiver/docker-compose.receiver.yml -f receiver/docker-compose.pi-uat.yml up -d
systemctl --user enable --now "$PWD/receiver/skyspy-feed.service"
mkdir -p ~/.local/bin
ln -s /srv/skyspy/receiver/radio ~/.local/bin/radio
```

From the mini check http://PI_IP:8081/data/aircraft.json. Only the configured source IPv4 can fetch this path. Do not publish either receiver port through the tunnel.

From a Pi login shell use `radio status`, `radio sdrpp` and `radio uat`. For a noninteractive command use `ssh ryan@pi.local '~/.local/bin/radio status'` with the remote command quoted to avoid local tilde expansion. The transient native SDR++ service listens on 5259. The older pi-uat-radio helper uses RTL-TCP and should stay idle. The decoder restart policy returns it to UAT after reboot. Inspect decoder logs for the selected serial and Ultrafeeder logs for the connection to dump978:30978.

## USB-stick installation

The standalone receiver uses journald for container output and RAM for temporary history. Graph collection, heatmaps and tar1090 history are disabled. Existing data volumes stay intact. The Pi already uses volatile journald, zram, tmpfs for /tmp and noatime. To bound journal use and retention, install the supplied drop-in on the Pi.

```sh
sudo install -D -m 0644 /srv/skyspy/receiver/90-skyspy.conf /etc/systemd/journald.conf.d/90-skyspy.conf
sudo systemctl restart systemd-journald
journalctl --disk-usage
```

Retention applies to rotated journal files. The 64 MiB limit or a reboot can discard logs sooner. No database, Redis or Celery process is required on the receiver.
