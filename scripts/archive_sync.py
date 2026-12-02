#!/usr/bin/env python3
"""The owner disk in two PRIVATE repos (what used to be "move by disk"):
  GameFactoryGames : games without their own remote repo + Characters + CharacterKit (code, assets, owner files)
  GameFactoryRefs  : references/ of every game (videos, screens, frames) + owner reference videos
Paths inside the repos = paths relative to the games folder, so pull puts everything back in place.
  archive_sync.py push [--dry]   new/changed files -> repos, ~60 MB per commit, resumable (run again after a failure)
  archive_sync.py pull           repos -> games folder; local files that already exist are kept
The local git keeps no copies of files: blobs are deleted after each push (partial clone, origin is the promisor).
Files over 45 MiB are stored as <file>.gfpart000, 001, ... and joined back on pull.
Never stored: node_modules, .git, build output, .env*, settings.local.json, *.log. A secret scan aborts the push."""
import json, os, re, shutil, subprocess, sys, time

OWNER = "aillmdevel-tech"
GAMES_REPO, REFS_REPO = "GameFactoryGames", "GameFactoryRefs"
GAME_DIRS = ["DO NOT STOP", "RaccoonGang", "NoAsteroid", "ThrowSeed", "Enot", "Characters", "CharacterKit"]
REF_ONLY = ["Ragdoll Physics", "SpiderArm", "Survive Your Ideas"]  # their code lives in their own repos
SKIP_DIRS = {"node_modules", ".git", "dist", ".vite", "__pycache__", ".cache", "test-results", "playwright-report",
             ".pytest_cache", ".venv", "venv"}
PART = 45 * 1024 * 1024
BATCH = 60_000_000
PART_RE = re.compile(r"\.gfpart\d{3}$")
SECRET = re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-(?:ant|proj)-[A-Za-z0-9_-]{20,}"
                    rb"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[abp]-[0-9A-Za-z-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
TEXT = {".md", ".txt", ".json", ".js", ".ts", ".mjs", ".cjs", ".py", ".sh", ".html", ".css", ".yml", ".yaml",
        ".toml", ".lua", ".luau", ".cfg", ".ini", ".xml", ".csv", ".example", ""}

HOME = os.path.expanduser("~")
GAMES = re.search(r"^- Папка игр: `(.+?)`", open(f"{HOME}/.claude/CLAUDE.md").read(), re.M).group(1)
STORE = os.environ.get("ARCHIVE_STORE") or os.path.join(GAMES, "Rules", ".archive")
REMOTE = os.environ.get("ARCHIVE_REMOTE")  # test only: local folder with bare repos instead of GitHub
TOKEN = "" if REMOTE else subprocess.run(["gh", "auth", "token", "--user", OWNER], capture_output=True, text=True, check=True).stdout.strip()
HELPER = '!f() { test "$1" = get && echo username=%s && echo "password=$GH_TOKEN"; }; f' % OWNER
ENV = dict(os.environ, GH_TOKEN=TOKEN, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="2",  # token only in env
           GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="",
           GIT_CONFIG_KEY_1="credential.helper", GIT_CONFIG_VALUE_1=HELPER)


def git(d, *a, inp=None, ok=False):
    r = subprocess.run(["git", "-C", d, *a], input=inp, capture_output=True, env=ENV)
    if r.returncode and not ok:
        sys.exit(f"git {' '.join(a[:2])}: {r.stderr.decode(errors='ignore')[-600:]}")
    return r.stdout


def gh(*a):
    if REMOTE:
        return subprocess.CompletedProcess(a, 0, "PRIVATE" if "visibility" in a else "1", "")
    return subprocess.run(["gh", *a], capture_output=True, text=True, env=ENV)


def repo_for(rel):
    p = rel.split("/")
    if (len(p) > 1 and p[1] == "references") or "10_References" in p:
        return REFS_REPO
    return GAMES_REPO if p[0] in GAME_DIRS else None


def scan():
    out = {GAMES_REPO: {}, REFS_REPO: {}}
    for top in GAME_DIRS + REF_ONLY:
        root = os.path.join(GAMES, top) if top in GAME_DIRS else os.path.join(GAMES, top, "references")
        for dp, dn, fn in os.walk(root):
            dn[:] = [x for x in dn if x not in SKIP_DIRS]
            for f in fn:
                p = os.path.join(dp, f)
                if (os.path.islink(p) or f == ".DS_Store" or f.endswith((".blend1", ".log")) or "\n" in p
                        or (f.startswith(".env") and f != ".env.example") or p.endswith(".claude/settings.local.json")):
                    continue
                rel = os.path.relpath(p, GAMES)
                r = repo_for(rel)
                if r:
                    st = os.stat(p)
                    out[r][rel] = [st.st_size, st.st_mtime_ns]
    return out


def secrets(files, rels):
    bad = []
    for rel in rels:
        if os.path.splitext(rel)[1].lower() in TEXT and files[rel][0] < 2_000_000:
            with open(os.path.join(GAMES, rel), "rb") as fh:
                if SECRET.search(fh.read()):
                    bad.append(rel)
    return bad


def open_repo(name):
    d = os.path.join(STORE, name)
    if not os.path.isdir(os.path.join(d, ".git")):
        if gh("repo", "view", f"{OWNER}/{name}", "--json", "name").returncode:
            r = gh("repo", "create", f"{OWNER}/{name}", "--private",
                   "--description", "GameFactory owner disk (private). Restore: CloudRulesAndSkills/scripts/archive_sync.py pull")
            if r.returncode:
                sys.exit(f"gh repo create {name}: {r.stderr[-300:]}")
        os.makedirs(d, exist_ok=True)
        git(d, "init", "-q", "-b", "main")
        git(d, "remote", "add", "origin", (f"file://{REMOTE}/{name}.git" if REMOTE else f"https://github.com/{OWNER}/{name}.git"))
        uid = gh("api", "user", "--jq", ".id").stdout.strip()
        for k, v in [("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                     ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
                     ("gc.auto", "0"), ("core.compression", "1"), ("pack.compression", "1"), ("pack.window", "0"),
                     ("http.postBuffer", "524288000"), ("user.name", OWNER),
                     ("user.email", f"{uid}+{OWNER}@users.noreply.github.com")]:
            git(d, "config", k, v)
        if git(d, "ls-remote", "origin", "main").strip():  # continue the remote history (e.g. on a new machine)
            git(d, "fetch", "-q", "--filter=blob:none", "--depth=1", "origin", "main")
            git(d, "update-ref", "refs/heads/main", "FETCH_HEAD")
            git(d, "read-tree", "main")
    if gh("repo", "view", f"{OWNER}/{name}", "--json", "visibility", "--jq", ".visibility").stdout.strip() != "PRIVATE":
        sys.exit(f"ABORT: {name} is not private")
    return d


def drop_blobs(d):
    """File contents are on GitHub after a push: delete local loose blobs, keep commits and trees."""
    objs = os.path.join(d, ".git", "objects")
    loose = [x + f for x in os.listdir(objs) if len(x) == 2 for f in os.listdir(os.path.join(objs, x))]
    if not loose:
        return
    res = git(d, "cat-file", "--batch-check=%(objectname) %(objecttype)", inp="\n".join(loose).encode() + b"\n", ok=True)
    for line in res.decode().splitlines():
        sha, _, kind = line.partition(" ")
        if kind == "blob":
            os.remove(os.path.join(objs, sha[:2], sha[2:]))


def push_main(d):
    for i in range(6):
        r = subprocess.run(["git", "-C", d, "push", "-q", "--no-thin", "origin", "main"], capture_output=True, env=ENV)
        if not r.returncode:
            return
        print(f"  push retry {i + 1}: {r.stderr.decode(errors='ignore')[-200:].strip()}", flush=True)
        time.sleep(20)
    sys.exit("ABORT: push failed; run push again to resume")


def push_repo(name, files, dry):
    mpath = os.path.join(STORE, name + ".manifest.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else {}
    changed = sorted(r for r, v in files.items() if man.get(r) != v)
    gone = [r for r in man if r not in files]
    print(f"{name}: {len(files)} files, {sum(v[0] for v in files.values()) / 1e9:.2f} GB; to check/send {len(changed)} "
          f"({sum(files[r][0] for r in changed) / 1e9:.2f} GB), removed {len(gone)}", flush=True)
    bad = secrets(files, changed)
    if bad:
        sys.exit("ABORT: possible secrets in:\n  " + "\n  ".join(bad))
    if dry:
        return
    d = open_repo(name)
    remote = git(d, "ls-remote", "origin", "main").split(b"\t")[0].decode()
    local = git(d, "rev-parse", "-q", "--verify", "main", ok=True).strip().decode()
    if local and local != remote:  # a commit left from a failed run
        push_main(d)
    drop_blobs(d)
    by_base = {}
    for e in git(d, "ls-files", "-s", "-z").split(b"\0"):
        if e:
            path = e.split(b"\t", 1)[1].decode()
            by_base.setdefault(PART_RE.sub("", path), []).append(path)
    st = {"lines": [], "done": [], "size": 0, "sent": 0}

    def rm(rel, keep=()):  # paths that are rewritten in place stay, so a re-check of the same file changes no tree
        for p in by_base.pop(rel, []):
            if p in keep:
                continue
            st["lines"].append(b"0 " + b"0" * 40 + b"\t" + p.encode() + b"\0")

    def flush():
        if not st["lines"]:
            return
        git(d, "update-index", "-z", "--index-info", inp=b"".join(st["lines"]))
        tree = git(d, "write-tree", "--missing-ok").strip().decode()
        head = git(d, "rev-parse", "-q", "--verify", "main^{tree}", ok=True).strip().decode()
        if tree != head:
            parent = git(d, "rev-parse", "-q", "--verify", "main", ok=True).strip().decode()
            c = git(d, "commit-tree", tree, *(["-p", parent] if parent else []), "-m",
                    f"archive: {len(st['done'])} files").strip().decode()
            git(d, "update-ref", "refs/heads/main", c)
            push_main(d)
        drop_blobs(d)
        for r in st["done"]:
            if r in files:
                man[r] = files[r]
            else:
                man.pop(r, None)
        json.dump(man, open(mpath, "w"))
        st["sent"] += st["size"]
        print(f"  {name}: {st['sent'] / 1e9:.2f} GB checked", flush=True)
        st.update(lines=[], done=[], size=0)

    def mode(p):
        return b"100755" if os.access(p, os.X_OK) and not p.endswith((".png", ".jpg", ".mp4")) else b"100644"

    for r in gone:
        rm(r)
        st["done"].append(r)
    small = []

    def hash_small():
        if small:
            shas = git(d, "hash-object", "-w", "--no-filters", "--stdin-paths",
                       inp="\n".join(os.path.join(GAMES, r) for r in small).encode() + b"\n").split()
            for r, sha in zip(small, shas):
                st["lines"].append(mode(os.path.join(GAMES, r)) + b" " + sha + b"\t" + r.encode() + b"\0")
            st["done"].extend(small)
            small.clear()
        flush()

    for r in changed:
        p = os.path.join(GAMES, r)
        n = -(-files[r][0] // PART)
        rm(r, {f"{r}.gfpart{i:03d}" for i in range(n)} if files[r][0] > PART else {r})
        if files[r][0] > PART:
            hash_small()
            with open(p, "rb") as fh:
                i = 0
                while chunk := fh.read(PART):
                    sha = git(d, "hash-object", "-w", "--no-filters", "--stdin", inp=chunk).strip()
                    st["lines"].append(b"100644 " + sha + b"\t" + f"{r}.gfpart{i:03d}".encode() + b"\0")
                    st["size"] += len(chunk)
                    i += 1
                    if st["size"] >= BATCH:
                        flush()
            st["done"].append(r)
        else:
            small.append(r)
            st["size"] += files[r][0]
            if st["size"] >= BATCH:
                hash_small()
    hash_small()
    print(f"{name}: up to date", flush=True)


def join_parts():
    for top in GAME_DIRS + REF_ONLY:
        for dp, _, fn in os.walk(os.path.join(GAMES, top)):
            for f in fn:
                if not f.endswith(".gfpart000"):
                    continue
                base = os.path.join(dp, f[:-len(".gfpart000")])
                parts = sorted(os.path.join(dp, x) for x in fn if PART_RE.sub("", x) == os.path.basename(base) and x != os.path.basename(base))
                if not os.path.exists(base):
                    with open(base + ".tmp", "wb") as out:
                        for p in parts:
                            with open(p, "rb") as fh:
                                shutil.copyfileobj(fh, out, 8 << 20)
                    os.replace(base + ".tmp", base)
                for p in parts:
                    os.remove(p)


def pull():
    os.makedirs(STORE, exist_ok=True)
    for name in (GAMES_REPO, REFS_REPO):
        tmp = os.path.join(STORE, name + "-pull.git")
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"{name}: downloading", flush=True)
        r = subprocess.run(["git", "clone", "-q", "--bare", "--depth", "1",
                            (f"file://{REMOTE}/{name}.git" if REMOTE else f"https://github.com/{OWNER}/{name}.git"), tmp], env=ENV)
        if r.returncode:
            sys.exit(f"clone {name} failed")
        a = subprocess.Popen(["git", "-C", tmp, "archive", "--format=tar", "main"], stdout=subprocess.PIPE, env=ENV)
        subprocess.run(["tar", "-x", "-k", "-f", "-", "-C", GAMES], stdin=a.stdout)  # -k: keep existing local files
        a.wait()
        shutil.rmtree(tmp)
        join_parts()
        print(f"{name} -> {GAMES}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "push":
        os.makedirs(STORE, exist_ok=True)
        all_files = scan()
        for n in (GAMES_REPO, REFS_REPO):
            push_repo(n, all_files[n], "--dry" in sys.argv)
    elif cmd == "pull":
        pull()
    else:
        sys.exit(__doc__)
