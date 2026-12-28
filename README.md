# FreeBSD ports and ports overlay

[![Open Weights Endorsed](https://kongeskog.github.io/boycott-claude/badges/open-weights-endorsed.svg)](https://kongeskog.github.io/boycott-claude/) [![Built Without Claude](https://kongeskog.github.io/boycott-claude/badges/no-claude.svg)](https://kongeskog.github.io/boycott-claude/)

FreeBSD ports and ports overlay used by jails on `srv01`.

## Ports in this overlay

| Origin | Version | Notes |
| --- | --- | --- |
| `audio/beets` | 2.12.0_3 | overlay fix: adds `www/py-requests-ratelimiter` for the MusicBrainz plugin; `BANDCAMP` option pulls `audio/py-beetcamp` |
| `audio/py-beetcamp` | 0.26.0 | Bandcamp autotagger source for beets |
| `databases/py-peewee` | 3.17.9 | overlay pin: the main-tree port builds peewee 4.x, which breaks consumers pinned to the 3.x API (frigate's `peewee_migrate` 1.14) |
| `databases/py-peewee-migrate` | 1.14.0 | database migrations for peewee (frigate) |
| `devel/py-filterpy` | 1.4.1 | pure-python Kalman filter, dependency of `py-norfair` |
| `devel/py-norfair` | 2.3.0 | object tracker (frigate) |
| `devel/py-ws4py` | 0.5.1 | websocket utilities (frigate) |
| `dns/technitium` | 15.6.2_1 | .NET 10 (`lang/dotnet`); `/usr/local/technitium`, data in `/var/db/technitium` |
| `editors/trelay` | 0.2.0 | unofficial TypeRelay CLI; daemon mode, rc.d sync service, protocol 6 |
| `finance/actual-fints` | 0.3.0 | imports FinTS/HBCI transactions (credit card, Festgeld) into Actual Budget; python-fints + actualpy |
| `multimedia/go2rtc` | 1.9.14 | RTSP/WebRTC/HLS restreamer, stream backend for frigate |
| `multimedia/jellyfin` | 12.4_1 | overlay fix: match `libunwind-devel` by name (the `g…` package version does not satisfy `>0`) |
| `net-p2p/libtorrent-mk` | 0.16.25_3 | libtorrent with BEP 19 webseed (`url-list`) support |
| `net-p2p/rtorrent-mk` | 0.16.25_1 | rTorrent linked against `libtorrent-mk`; conflicts with `net-p2p/rtorrent` |
| `net-p2p/slskd` | 0.26.2_1 | .NET 10, self-contained single-file build; fixed rc.d script |
| `net-mgmt/smartctl_exporter` | 0.15.0_4 | overlay fix: register SCSI endurance and verify metric descriptors (upstream PR #397) |
| `net/py-onvif-zeep` | 4.0.2 | async ONVIF client (frigate) |
| `security/frigate` | 0.18.4 | NVR with realtime local object detection; native install, prebuilt web UI, go2rtc restreamer; the web UI and API proxy live in the nginx jail |
| `security/py-http-ece` | 1.2.3 | encrypted content encoding for Web Push (frigate) |
| `security/py-vapid` | 1.9.2 | VAPID keys and JWT for Web Push (frigate) |
| `security/py-webpush` | 2.0.3 | Web Push client (frigate) |
| `sysutils/anytype` | 1.4.3-2026-04-21 | self-hosted Anytype sync server |
| `sysutils/grub2-bhyve` | | overlay patch for the port in the main tree |
| `textproc/py-titlecase` | 2.4.1 | title-case a string (frigate) |
| `www/authelia` | 4.39.28_4 | overlay backport: `webauthn.extensions_unsolicited_output_policy` (`reject`/`ignore`) from upstream PR #11432 so Safari WebAuthn logins accept the unsolicited `appId` extension output |
| `www/immich-mk` | 4.0.1 | Immich server fork of `www/immich` with the `-mk` package suffix; conflicts with `www/immich` |
| `www/immich-ml-mk` | 4.0.1 | Immich machine-learning fork of `www/immich-ml`; runs the service through Linux compat Python 3.12 with CUDA ONNX Runtime |
| `www/opodsync` | 0.5.3 | minimalist GPodder-compatible podcast sync server |
| `www/searchbase` | 1.5.7_2 | web search API and MCP gateway for AI agents; SearXNG, DDGS, DuckDuckGo, Brave, Mojeek and Staan backends |
| `www/searchbase-crawl-worker` | 1.5.7 | Playwright `/extract` fetch worker for Searchbase; runs as www on port 8010 |
| `www/py-searxng-devel-mk` | 20261024_2 | SearXNG fork: pin curl_cffi `chrome152` impersonation and query Seznam directly for LLM JSON clients |
| `irc/thelounge` | 4.5.2 | The Lounge web IRC client (Node 24); data in `/var/db/thelounge` |
| `www/actualbudget` | 26.12.0 | Actual Budget sync server (Node 24); data in `/var/db/actualbudget` |
| `www/typerelay-server` | 0.6.0_15 | TypeRelay sync/API server; pulls www/node24, optional MongoDB, bundled node_modules and editor wasm |
| `comms/zigbee2mqtt` | 2.14.0_1 | WIP: the main-tree origin is expired; it uses Node 24 and a FreeBSD-specific npm cache |

The following ports are in the main tree and are **not** duplicated in this
overlay: `databases/redisbloom`, `net-im/signal-cli`.

`filesystems/zfstools` was not imported: it only contains a patch fragment and
no `Makefile`, so it is not a usable port on its own.

## Related repositories

The `net-p2p/slskd` port is also maintained in the separate
[baud-9600/slskd-port](https://github.com/baud-9600/slskd-port) repository.
This overlay includes a copy so that the mports overlay is self-contained.

## Building with poudriere

Register the overlay as a null ports tree:

```sh
poudriere ports -c -p overlay -m null -M /usr/mports
```

Then build ports in the normal tree with the overlay applied:

```sh
poudriere bulk -j freebsd_15-1x64 -p HEAD -O overlay -z defaultopts -f /usr/local/etc/poudriere.d/port-list
```

The `defaultopts` set is optional. It is useful when the official package
repository should be used for dependencies that were built with default port
options.

## actual-fints

`finance/actual-fints` imports transactions over FinTS/HBCI into Actual
Budget. The PSD2 interface that Actual uses through Enable Banking delivers
only payment accounts at Volksbanken, so credit card and Tagesgeld accounts
have no sync at all; FinTS does deliver them once the bank unlocks the card
account for `HBCI/FinTS PIN/TAN`.

Bank side is `finance/py-fints`, the import goes through `finance/py-actualpy`,
so the tool is pure Python – no npm, no node_modules, no native module. The
two dependencies that are not in the main tree (`py-enum-tools`, `py-mt940`)
are installed from their pure-python wheels because their sdists build with
backends that would need additional ports.

The port installs `/usr/local/etc/periodic/daily/actual-fints`. It runs daily
and imports at most once a month: the importer records the month it finished,
and a run that timed out waiting for an approval in the banking app is retried
the next day instead of a month later.

A TAN per statement fetch is the bank's PSD2 requirement, not a bug: the
`tanMethod` in the config decides which generator or app it asks for. With a
card-based generator (962/982) the daily hook cannot answer it, so disable it
(`daily_actual_fints_enable="NO"`) and run `actual-fints sync` by hand.

`accounts[].since` and `accounts[].until` bound the import window. Set `until`
to the day before another sync source starts so the two never overlap.

```sh
cp /usr/local/etc/actual-fints.json.sample /usr/local/etc/actual-fints.json
chown root:actualbudget /usr/local/etc/actual-fints.json
chmod 640 /usr/local/etc/actual-fints.json
```

Importing trusts what is already in the ledger: a row whose bank reference is
known is skipped, otherwise day, amount, payee and the notes are compared, and
only an entry that matches none of them is added. Rows this tool writes carry
the bank's own reference in `financial_id`.

`actual-fints dedupe` finds rows that look double-imported, `--pick` asks per
finding, `--undo` reverts the last deleted batch from the journal in
`/var/db/actual-fints/dedupe-journal.jsonl`.

Any change under `files/` needs a `PORTREVISION` bump: the port has no distfile,
so poudriere sees no checksum change and would reuse the old package.

## Searchbase

`www/searchbase` installs the search gateway (REST and MCP on port 8080 by
default); `fetch_url` and `/api/v1/fetch` need a separate crawl-worker
exposing `/extract`. `www/searchbase-crawl-worker` provides that worker with
Playwright, native `www/chromium` and `textproc/py-html2text` instead of the
upstream Crawl4AI image, which is not packaged on FreeBSD.

Configure the gateway in `/etc/rc.conf`, for example with a local SearXNG
backend (JSON output enabled in `search.formats`):

```sh
sysrc searchbase_enable=YES
sysrc searchbase_search_provider=searxng
sysrc searchbase_searxng_provider_address=https://searx.example
sysrc searchbase_crawl_worker_address=http://playwright.example:8010
service searchbase start
```

The gateway runs as `searchbase` and appends its JSON logs to
`/var/log/searchbase.log`.

Enable the worker (it runs as `www`, uses `/usr/local/bin/chrome` and logs to
`/var/log/searchbase_crawl_worker.log`):

```sh
sysrc searchbase_crawl_worker_enable=YES
service searchbase_crawl_worker start
```

Playwright comes from the main-tree `www/py-playwright` port; the worker drives
the native `www/chromium` browser with `--no-sandbox`.

## searxng (mk fork)

`www/py-searxng-devel-mk` is based on `www/py-searxng-devel` and conflicts with
it. It carries two source patches:

- `searx/network/client.py`: `DEFAULT_IMPERSONATE = "chrome152"`, because the
  `chrome` alias resolves to `chrome154`, which the installed curl_cffi
  rejects with `ImpersonateError`.
- `searx/engines/seznam.py`: query the search URL directly instead of fetching
  the homepage, which redirects to `bcr.iva.seznam.cz` and often times out.

The instance configuration (`/usr/local/etc/searxng.yml`) is not shipped by
the port. Keep `json` in `search.formats` for Searchbase and other API clients.

## Local UID/GID

`net-p2p/slskd` uses UID/GID 789, `www/actualbudget` 786, `irc/thelounge`
787 and `www/searchbase` 788. The `UIDs` and `GIDs` files in this repo are
intended to be copied to the poudriere environment (for example
`/usr/local/etc/poudriere-UIDs` and `/usr/local/etc/poudriere-GIDs`) and copied
into the build jail by an executable poudriere hook. They are deliberately not
added to the host's `passwd`/`group` databases.

## Technitium

The port installs the application into `/usr/local/technitium`; configuration,
zones and cache live in `/var/db/technitium`. The web console listens on port
5380 and the DNS service on port 53.

```sh
sysrc technitium_enable=YES
service technitium start
```

## beets / MusicBrainz

The main-tree `audio/beets` 2.12.0_1 does not depend on
`www/py-requests-ratelimiter`; the MusicBrainz plugin fails to load with
`No module named 'requests_ratelimiter'`. The overlay port is based on the
main-tree 2.12.0_1 and adds that runtime dependency (`PORTREVISION=2`).

## zigbee2mqtt caveat

The `comms/zigbee2mqtt` origin is marked expired in the main tree (it used to
depend on `www/node20`). The overlay port uses Node 24 and the installed
2.14.0_1 package is working, so the port is kept as WIP. When bumping it,
regenerate the npm cache tarball on FreeBSD: `serialport/bindings-cpp` is
platform-specific.

## Frigate

`security/frigate` installs Frigate 0.18 natively, without Docker:

- the python package lands in the python3.12 site-packages,
- the web UI is built with `www/node24` and served by the nginx jail, which
  proxies `frigate.asdfghasdfgh.de` to this host,
- `multimedia/go2rtc` (1.9.14) restreams camera streams on port 1984,
- one rc script (`service frigate`) manages go2rtc and the frigate app.

Layout: config in `/config` (sample at `/config/config.yml.sample`),
recordings and clips in `/media/frigate`, web UI in
`/usr/local/share/frigate/web`.

Audio transcription is not available: sherpa-onnx and ctranslate2 are not
packaged for FreeBSD. The port patches frigate to import them lazily, so the
service runs without them and audio transcription stays disabled.

Object detection runs on the CPU through onnxruntime; there is no CUDA build
of onnxruntime for FreeBSD. The AI features (object descriptions, review
summaries, chat) are configured through the `genai` section, whose sample
points the `llamacpp` provider at a llama.cpp server (`base_url`), so the LLM
side can run in another jail on the GPU.
