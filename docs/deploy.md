# Automatic deployment

GitHub tests each push to `main` by booting the game. Every two minutes your
server checks for a new commit, and once its test has passed, backs up the
database and deploys it.

The server only makes outbound requests. No runner, open ports or GitHub
secrets are needed.

**Anyone who can push to `main` still controls the server**, because their code
runs with Docker, which amounts to root. Turn on two-factor sign-in, and ideally
use a machine or VM with nothing else important on it.

## Set up (Ubuntu, once)

1. Install Docker Engine with the Compose plugin, plus `git`, `curl` and
   `python3`.
2. Create a user for deployments, with no sudo, and clone the repo:

       sudo useradd -m -s /bin/bash warehouse
       sudo usermod -aG docker warehouse
       sudo -u warehouse git clone https://github.com/danielhood/the-warehouse /home/warehouse/the-warehouse

3. Create the settings file:

       sudo install -m 640 -o root -g warehouse /dev/null /etc/the-warehouse.env
       sudoedit /etc/the-warehouse.env

   Add `ADMIN_PASSWORD=` followed by a password you pick. It is only used when
   the game is first created.

4. Install the updater and start the timer:

       SRC=/home/warehouse/the-warehouse/deploy
       sudo install -m 755 $SRC/warehouse-update /usr/local/bin/
       sudo install -m 644 $SRC/warehouse-update.service $SRC/warehouse-update.timer /etc/systemd/system/
       sudo systemctl daemon-reload
       sudo systemctl enable --now warehouse-update.timer

## Use it

| Task | Command |
| --- | --- |
| Watch deployments | `journalctl -u warehouse-update -f` |
| Pause (during the event) | `sudo systemctl disable --now warehouse-update.timer` |
| Resume | `sudo systemctl enable --now warehouse-update.timer` |
| Retry a failed deploy | `sudo rm /home/warehouse/.warehouse-deployed` |

- Each deploy restarts the game and disconnects players.
- Backups are in `/home/warehouse/warehouse-backups` (newest ten).
- To undo a bad change, `git revert` it and push.
- Changes to files in `deploy/` are not applied automatically. Repeat step 4.
- This relies on the repo being public. A private repo would need a read-only
  credential on the server.
