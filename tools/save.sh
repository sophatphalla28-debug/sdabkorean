#!/usr/bin/env bash
# Save recorded audio to GitHub from a separate copy, so the recorder is never disturbed.
# Each try starts from the newest version on GitHub, so somebody else saving at the same moment is no problem.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; W="${RUNNER_TEMP:-/tmp}/save-copy"
me=(-c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com")
exec 9>"$W.lock"; flock 9   # one save at a time
for i in $(seq 1 15); do
  git -C "$ROOT" fetch -q origin main || { sleep $((i*2)); continue; }
  top=$(git -C "$ROOT" rev-parse FETCH_HEAD)
  if [ -e "$W/.git" ]; then git -C "$W" reset -q --hard "$top"; else git -C "$ROOT" worktree prune; git -C "$ROOT" worktree add -q -f --detach "$W" "$top" || { sleep 3; continue; }; fi
  # the lists first, then the sound files, so a list never names a file that is not there
  mkdir -p "$W/site/audio"
  find "$ROOT/site/audio" -maxdepth 1 -name '*.json' -exec cp {} "$W/site/audio/" \;
  find "$ROOT/site/audio" -maxdepth 1 -name '*.mp3' -exec cp -u {} "$W/site/audio/" \;
  [ -d "$ROOT/site/samples" ] && cp -r "$ROOT/site/samples" "$W/site/"
  git -C "$W" add -A site
  git -C "$W" diff --cached --quiet && { echo "Nothing new to save."; exit 0; }
  git -C "$W" "${me[@]}" commit -qm "Add recorded audio"
  new=$(git -C "$W" rev-parse HEAD)
  if git -C "$ROOT" push -q origin "$new:refs/heads/main"; then echo "Saved $(ls "$W/site/audio" | grep -c mp3) sound files."; exit 0; fi
  echo "Somebody else saved at the same time. Trying again ($i)."; sleep $((RANDOM%4+1))
done
echo "Could not save"; exit 1
