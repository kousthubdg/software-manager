# Software Manager – User Guide

How to build service images, put a release in the release path, upload it in Software Manager,
build the prerequisites package, install a branch (online or offline) and install / start / stop
the platform. Hosts are any Ubuntu/Linux machine with Docker; nothing here depends on a particular
machine. Values in `<angle brackets>` are yours to fill in.

Related: `plan.md` (design and code map), `test.md` (how it is tested).

---

## 1. The pieces

| Piece | Where | Port | What it does |
|---|---|---|---|
| Service folders | `<services root>/<service>/` | – | each service: `build/` + `src/`, own image, own release |
| Docker registry | `docker-registry` | 5000 | holds the built images (`<registry>/<service>:<version>`). **Office / build PC only** — not on each branch |
| Release path | `SM_RELEASE_SOURCE` (e.g. `/mnt/releases`) | – | engineers drop releases here; **Software Manager only reads it** |
| Software Manager | `software-manager` | 2999 | web UI + API: Release Uploader, store, prerequisites packages, nodes, deployments. **Office** uploads + catalog; **branch** installs and runs pods |
| sm-agent | every node | 2997 | runs the pods (docker compose) on that node |
| sm-logger | manager node | 2998 | collects logs from agents |

Software Manager keeps its own data under `$HOME/AlarmCenter/software-manager/data/`
(each path can be changed in `src/env.defaults` / the env file):

| Folder | Env | Contents |
|---|---|---|
| `state/` | `SM_STATE_DIR` | SQLite DB, initial admin password, secrets (**local to that site** — office and each branch have their own) |
| `releases/<version>/` | `SM_RELEASE_STORE` | stored releases: `manifest.yml`, `resolved.json`, `<service>/image.tar`, `<service>/scripts.tar` |
| `bundles/` | `SM_BUNDLE_DIR` | prerequisites packages built from the UI |
| `import/` | `SM_IMPORT_DIR` | releases handed over by `prereq.sh` or catalog download; imported at start-up |

### 1a. Office PC vs branch PC (final topology)

This product is designed to stay free to host: **your office PC** is the private catalog and registry. Branches do not need Netlify, Vercel, or a public cloud manager.

| Role | Machine | Runs | Job |
|---|---|---|---|
| **Office** | Build / office PC (always-on when branches download) | `docker-registry` `:5000` + Software Manager `:2999` | Build images, upload releases, publish the **Release catalog**, build USB packages |
| **Branch** | Site manager node (+ other nodes) | Software Manager `:2999`, sm-agent `:2997`, sm-logger `:2998`, platform pods | First install from USB; later get releases via catalog (LAN/VPN) or small USB; **Install / Update / Start / Stop / Restart / Rollback** |

- Identity for catalog access is a **branch key** (secret from the office Settings). Do **not** use MAC address as the only identity.
- Branches behind NAT connect **out** to the office (`:2999`). The office does not dial into the branch. Same LAN → office LAN IP. Remote → WireGuard / Tailscale (or similar) to the office.
- Agents load **image tars** from the branch Software Manager. Do **not** run `registry:2` on every branch.
- Start/Stop stay on the **branch** Deployment page even if the office PC is offline.

---

## 2. Build the Docker images of the services (build machine)

Every service has its own `build/build.sh` with a menu (or pass the option number):

| Option | Does |
|---|---|
| 1 | build the Docker image |
| 2 | build + save `build/release/<service>/<service>.tar` + `install.sh` |
| 3 | clear the release folder |
| 4 | 3 + 2 (+ 6 if the service has `build/sm/`) |
| 5 | push the image to `${REGISTRY}` |
| 6 | build the Software Manager scripts tar `build/release/<service>/<service>_scripts.tar` |

The version comes from `build/buildConfig.yml` (`version:`). Bump it there before a new release.

One service:

```bash
cd <services root>/alarm/build
./build.sh 4                                 # image + release + scripts tar
REGISTRY=<registry-host>:5000 ./build.sh 5   # push
```

All services (helper, runs each service's own `build.sh` in turn):

```bash
cd <services root>/platform/scripts
./build-all-services.sh 4                    # build everything
./build-all-services.sh 4 ui cds             # only some
REGISTRY=<registry-host>:5000 ./build-all-services.sh 5    # push all images
./build-all-services.sh 6                    # scripts tars
```

Log in to the registry first if it needs auth: `docker login <registry-host>:5000`.
Check what is in the registry: `platform/scripts/reg-catalog.sh`.

### Scripts tar (what option 6 packs)

Per service, `build/sm/` holds:

- `compose_template.yml` (or `composetemplate.yml`) – exactly one service; its key or
  `container_name` must be `{{container_name}}`. Placeholders such as `{{image}}`, `{{service_port}}`,
  `{{data_dir}}` are filled in by the agent at install time.
- `pre_start.sh` (or `prestart.sh`) – optional; runs in the pod data folder before start, `$1` is
  the container name (creates env files, folders…).

---

## 3. Put a release in the release path

The release path is a plain folder (local disk or a share mounted on the manager host at
`SM_RELEASE_SOURCE`). One folder per release version:

```
<release path>/
  V1.0.0/
    upload_releaseinfo_YELLOW_METAL_PLATFORM.yml
    alarm/alarm_scripts.tar
    cds/cds_scripts.tar
    ...
  pre_requisite_installer/
    1.0.0/sm_pre_requisites.tar
```

### 3.1 The release YML

Generate a draft from the build configs, then check it:

```bash
cd <services root>/platform/scripts
REGISTRY=<registry-host>:5000 SOFTWARE_VERSION=1.0.0 \
  MANIFEST_OUT=/tmp/upload_releaseinfo_YELLOW_METAL_PLATFORM.yml \
  ./build-all-services.sh manifest
```

Each installer entry looks like:

```yaml
- name: alarm
  image: <registry-host>:5000/alarm
  image_ver: 1.0.0
  datafile_path: none
  datafile_ver: none
  datafile_md5sum: none
  datafile_size_bytes: none
  scripts_ver: 1.0.0
  scripts_path: alarm/alarm_scripts.tar     # relative to the YML's folder
```

### 3.2 Copy the files

```bash
REL=<release path>/V1.0.0
mkdir -p "$REL"
cp /tmp/upload_releaseinfo_YELLOW_METAL_PLATFORM.yml "$REL/"
for s in alarm cds ...; do                      # every service in the YML
  mkdir -p "$REL/$s"
  cp <services root>/<folder of $s>/build/release/$s/${s}_scripts.tar "$REL/$s/"
done
```

Edit `scripts_path` in the YML to `<service>/<service>_scripts.tar` if the draft has absolute paths.

### 3.3 Prerequisites installer

Build the prerequisites tar once per Software Manager version (needs option 2 done for
`sm-agent`, `sm-logger`, `software-manager`):

```bash
python3 <services root>/platform/scripts/make_prerequisites.py 1.0.0 --out <release path>
# -> <release path>/pre_requisite_installer/1.0.0/sm_pre_requisites.tar
```

(`--out` can be left out when `SM_RELEASE_SOURCE` is set; `SERVICES_ROOT` overrides where the
service folders are.)

---

## 4. Open Software Manager and log in

- URL: `https://<manager-host>:2999` (or `http://` when `SM_HTTPS=false`).
- First login: user `admin` (`SM_ADMIN_USER`). The password is `SM_ADMIN_PASSWORD` if it was set
  at install, otherwise it is generated once into `<state dir>/initial-admin-password`
  (`$HOME/AlarmCenter/software-manager/data/state/initial-admin-password`). Change it in **Settings**.
- Roles: **viewer** (read only), **operator** (upload, build packages, install/start/stop),
  **admin** (users, settings, delete). Create users in **Settings**.
- **Settings → Registries → Add / edit registry**: enter the registry host, user, password and CA certificate
  (`docker-registry/data/certs/ca.crt`) once. Needed for uploads that read images from the registry.

---

## 5. Upload a release (Release page → Release Uploader)

1. **Release** page → card **Release Uploader**. It shows the release path (read only) and a
   dropdown of the release folders in it (`V1.0.0`, …).
2. Pick the folder → **Upload**. Software Manager:
   - reads the YML,
   - checks every image in the registry (digest + size) and every scripts tar
     (template, one service, `{{container_name}}`, `docker compose config`) and datafile md5,
   - then **stores** everything in its release store: each image is saved as `image.tar`
     (digest verified), each scripts tar copied.
3. Status goes `scanning → scanned → downloading → downloaded`. Errors show on the release
   (`scan_failed` / `download_failed`) with the reason; fix the release path and upload again.

Alternative: card **Upload a release file (.yml)** – choose or paste a YML (paths in it must be
reachable from the manager).

**Stored releases**: select a version to see services, images, digests, sizes and status.
The release path is never modified.

**Re-upload the same version** (e.g. `V1.0.0` after an image was re-pushed with the same tag, a
service was added to the YML, or a scripts tar changed): pick the same folder – the button becomes
**Re-upload 1.0.0** and a dialog says *"You are re-uploading 1.0.0 (stored … by …)"*. Confirm, and
everything is checked and stored again. The stored copy stays in use until the new one is ready;
if the check or download fails, the stored copy is kept and the reason shows on the release
(*Re-upload failed …*). A successful re-upload raises the **revision** shown next to the version.
Uploading the same version from a YML file asks the same question. Deployments are not changed
by a re-upload – see section 9.

---

## 6. Build the prerequisites package (for a branch / offline site)

Use a **full** prerequisites package for the **first** install of Software Manager on a branch (or to repair a broken manager). For later versions when SM is already installed, prefer section 7a (catalog) or a **small** package / copy of only `releases/<new-ver>/` (section 9) — do not rebuild the full multi‑GB kit every time.

Release page → card **Prerequisites package**:

1. Pick the prerequisites installer version (from `pre_requisite_installer/` in the release path).
2. Tick the stored (downloaded) releases to include.
3. **Build package** → a row appears in the table when ready
   (`sm_pre_requisites_<ver>_<timestamp>.tar`, several GB with all images).
4. **Download** it (or copy it from `SM_BUNDLE_DIR` on the manager host) to a USB disk / the site.
   **Delete** removes it (admin).

The package contains `prereq.sh`, the `sm-agent`, `sm-logger`, `software-manager` images and
`releases/<version>/` with everything needed – no network or registry needed at the site.

---

## 7. Install a branch (site)

On **every node** (as root), unpack the package and run `prereq.sh`:

```bash
mkdir -p /opt/sm-install && tar -xf sm_pre_requisites_<...>.tar -C /opt/sm-install
cd /opt/sm-install
# manager node (also runs software-manager + sm-logger):
sudo bash prereq.sh --manager --branch <branch name> --node-name <node1>
# other nodes:
sudo bash prereq.sh --manager-ip <manager ip> --branch <branch name> --node-name <node2>
```

`prereq.sh --check` only reports. Useful options: `--data-root DIR`, `--gpu`, `--no-firewall`,
`--registry HOST:PORT --registry-ca FILE --registry-user USER` (only for online sites that pull from
a registry). It is safe to run again.

What happens: Docker + compose, log rotation, live-restore, NTP check, firewall, then sm-agent
(and on the manager node sm-logger + software-manager). On the manager node the releases in the
package are copied to `SM_IMPORT_DIR`; Software Manager imports them at start-up, so **all release
versions from the package appear as `downloaded`** without any network. `prereq.sh` prints the
node **token** at the end – keep it for the next step.

---

## 7a. New releases reach the branches automatically (office → branch)

Do this once per branch after Software Manager is installed. Afterwards every release you upload
at the **office PC** can download to that branch by itself (when the office is reachable).

**Catalog URL vs registry:** the branch Settings field is the **office Software Manager address**
(`https://<office-ip>:2999`). That is the **catalog** (lists versions and serves image tars). It is
**not** the Docker registry URL (`:5000`). Branches normally never talk to `:5000`; they get
`image.tar` files through the catalog (or USB).

**At the office Software Manager** (this machine — where you upload releases):

1. **Settings → Release catalog → Turn on publishing (generate branch key)**.
2. Copy the **branch key** shown (it is shown only once; *Generate new branch key* replaces it,
   *Turn off publishing* stops it). Prefer **one key per branch** (generate, give to that site, keep
   a note offline; generating a new key invalidates the previous one for everyone using it).
3. Make port **2999** reachable from the branch:
   - same LAN → office LAN IP;
   - remote branch → WireGuard / Tailscale (or similar) to the office PC;
   - leave the office PC **on** when downloads should run.
   Branches only connect *to* the office, never the other way round. Do not rely on Netlify/Vercel
   or a public “lifelong free” host for this manager.

**At each branch Software Manager**:

1. **Settings → Release catalog**: *Office address* `https://<office host or IP>:2999`,
   *Branch key* = the key from the office, optional *Office CA certificate* (the office manager's
   certificate; without it the connection is encrypted but the certificate is not checked) → **Save**.
   The same can be given when installing: `prereq.sh --manager … --office-url https://<office>:2999
   --office-key-file <file with the key>`.
2. The branch asks the office every `SM_CENTRAL_POLL_SEC` (default 5 min; **Check now** on the
   Release page asks immediately). New versions are **downloaded automatically** (images, scripts,
   datafiles, md5-checked) and then appear as `downloaded` in **Stored releases** and in the
   **Deployment** version dropdown. Card **Releases from the office** on the Release page shows
   each version: *available*, *downloading %*, *downloaded*, *failed* (with reason), *update*
   (the office re-uploaded a version that is stored here; it is fetched again automatically, or
   with **Get update**) or *conflict* (same version number but different content here and the
   office copy is not newer – not touched).
3. Installing / updating stays a manual click on the **Deployment** page.

Set `SM_CENTRAL_AUTO_DOWNLOAD=false` to only list them; then use **Download** on each row.
Branches without any connection still use USB (sections 6, 7 and 9).

---

## 8. Nodes, deployment, install / start / stop

1. **Nodes → Add Node**: name, IP, agent port (2997), token printed by `prereq.sh`. Repeat for
   each node; it should turn online.
2. **Deployment**: choose the release **version** from the dropdown, map each pod (service) to a
   node, optional per-pod overrides (ports…), save.
3. **Install**: the manager sends each node its pods; the agent loads `image.tar` (offline) or
   pulls from the registry, verifies the digest, renders the compose file, runs `pre_start.sh`
   and starts the container. Progress is in the job list.
4. **Start / Stop / Restart** per pod or for the whole deployment. **Update** to a newer stored
   version keeps a backup and can **roll back**. **Delete** removes the containers (data stays
   under `SM_DATA_ROOT`, default `/opt/yellowmetal`).
5. **Logs**: live and stored logs per node/pod (from sm-logger); download a support bundle
   (secrets masked).

---

## 9. New version later

1. Bump `version` in the changed services' `buildConfig.yml`, build (option 4), push (option 5),
   scripts tar (option 6).
2. New folder `<release path>/V1.0.1/` with the YML and scripts tars (section 3).
3. Release Uploader → pick `V1.0.1` → Upload (office).
4. Get `1.0.1` onto the branch, then Deployment → select `1.0.1` → **Update** (DB backup first;
   failed health on a changed pod rolls back when versions differ).

**How the branch gets `1.0.1` (Software Manager already installed):**

| Path | What to do |
|---|---|
| **Online catalog** (section 7a) | Branch polls / **Check now** → version shows `downloaded` → Update |
| **Small USB / disk** | Office: build a prerequisites package with **only** `1.0.1` ticked, **or** copy the office `releases/1.0.1/` folder onto USB. On the branch manager node, unpack so those files land under `SM_IMPORT_DIR` (or run `prereq.sh --manager` only to hand over releases — it does not reinstall the whole platform if SM is already there). Restart/import → `downloaded` → Update |
| **Full prereq kit again** | Only if the branch manager is missing or broken (section 6 + 7) |

Do **not** require a full multi‑GB first-install USB for every later release when SM is healthy.

**Same version changed (re-upload)**: push the image with the same tag (option 5) and/or edit the YML
in the same folder, then **Re-upload** it (section 5). Each deployment on that version then shows
*"Release 1.0.0 was re-uploaded … changed / added / removed …"* with **Apply changes**. Only those
pods are touched: changed pods get the new image (the agent compares the image ID, so a re-pushed
tag is loaded), added pods need a node in the dialog, removed pods are taken down. The database is
backed up first; because the tag is the same, a changed pod that fails is not rolled back
automatically (added pods are removed again). Branches get the re-upload as *update* (section 7a)
and then show the same **Apply changes**. Offline branches: same small USB / import path as above.

---

## 10. Troubleshooting

| Symptom | Check |
|---|---|
| Release folder not in dropdown | `SM_RELEASE_SOURCE` and that the folder is mounted into the manager container (read only) |
| `scan_failed`: image not found | image pushed (option 5)? tag = `image_ver`? registry settings in Settings |
| `scan_failed`: scripts tar | template name, exactly one service, `{{container_name}}` |
| Release not shown at site after prereq | manager log: `import` lines; leftover folder in `SM_IMPORT_DIR` = skipped/failed (reason in log) |
| Branch: "the office refused the branch key" | office generated a new key? paste the current key in Settings → Release catalog (one key per branch preferred; not MAC) |
| Branch: office not reachable | catalog URL is `:2999` (not registry `:5000`); LAN IP or WireGuard/Tailscale; office PC on; firewall; `curl -k https://<office>:2999/health` from the branch |
| Branch: release *conflict* | that version number exists here with other content; delete it here (if not deployed) and Download |
| Node offline | agent running (`docker ps`), port 2997 open, token matches |
| Pod not starting | Logs page → pod log; `docker logs <container>` on the node |
