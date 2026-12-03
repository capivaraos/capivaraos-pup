#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the package signatures recorded in the rpm database of an ISO.

Usage: check-iso-packages.py --fetch DIR
       check-iso-packages.py ISO DIR RPM...

--fetch downloads to DIR the keys that are not in this repository.

Every package must be signed by an expected key, compared with the fingerprint
below. A key that is not Fedora's is accepted only for the packages listed with
it. Unsigned packages must be the RPMs given, compared by header digest. A
gpg-pubkey entry, which rpm keeps for an imported key, is accepted only with
the tags of such an entry, each once, no files, one key whose fingerprint is
its version and that is stored exactly as the key below with that fingerprint,
and only gpg() provides. The keys that rpm reads from the database must be
exactly those of the entries, and every record must be in the name index under
its own name. A header may have, outside the signed region, only the tags that
rpm adds. A few packages must be present.
The check covers the headers recorded in the database.

The ISO is read in a sandbox (bwrap) without network, /home, /root or /run.
"""
import hashlib
import os
import sqlite3
import stat
import struct
import subprocess
import sys

import rpm

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# file under keys/, or URL: (fingerprint, packages it may sign; None for any)
KEYS = {
    "iso/fedora-45.asc": ("4f50a6114cd5c6976a7f1179655a4b02f577861e", None),
    "RPM-GPG-KEY-capivaraos": ("75fa334040fd01504aad9337e07f78ea407011bd", {"cos-config"}),
}
FINGERPRINTS = {fingerprint for fingerprint, _ in KEYS.values()}
MIN_PACKAGES = 1000
WORK_SIZE = 2 << 30
REQUIRED = {"cos-config", "capivara-central"}
# Tags that rpm adds to a header outside the signed region: signatures, digests
# and the data of the installation.
ADDED_TAGS = {257, 259, 261, 267, 268, 269, 273, 278, 279, 1008, 1029, 1046, 1099, 1127, 1128,
              5090, 5091, 5118, 5119}
# Tags of the entry rpm keeps for an imported key.
KEY_ENTRY_TAGS = {63, 266, 269, 273, 279, 1000, 1001, 1002, 1004, 1005, 1006, 1007, 1008, 1009,
                  1014, 1015, 1016, 1044, 1047, 1064, 1112, 1113, 1128}
REGION_TAG = 63
NAME = 1000
STRING = 6


def die(message):
    sys.exit(f"ERROR: {message}")


def run(*argv):
    return subprocess.run(argv, check=True, capture_output=True, text=True,
                          env={**os.environ, "LC_ALL": "C"}).stdout


def extract_db(iso, work):
    out = run("xorriso", "-indev", iso, "-find", "/LiveOS/squashfs.img", "-exec", "report_lba", "--")
    extents = [[int(n) for n in line.split(":", 1)[1].split(",")[1:3]]
               for line in out.splitlines() if line.startswith("File data lba:")]
    if not extents:
        die("squashfs.img not found in the ISO")
    for (start, blocks), (following, _) in zip(extents, extents[1:]):
        if start + blocks != following:
            die("squashfs.img is not contiguous")
    root = os.path.join(work, "root")
    subprocess.run(["unsquashfs", "-n", "-q", "-no-xattrs", "-o", str(extents[0][0] * 2048),
                    "-d", root, iso, "usr/lib/sysimage/rpm"],
                   check=True, stdout=subprocess.DEVNULL)
    return root


def database(root):
    """The rpm directory of the image, refusing links."""
    path = root
    for part in ("", "usr", "lib", "sysimage", "rpm"):
        path = os.path.join(path, part) if part else path
        if not stat.S_ISDIR(os.lstat(path).st_mode):
            die(f"{path} is not a directory")
    for entry in os.scandir(path):
        if not stat.S_ISREG(entry.stat(follow_symlinks=False).st_mode):
            die(f"{entry.path} is not a regular file")
    return path


def transaction(dbpath, flags=0):
    rpm.addMacro("_dbpath", dbpath)
    ts = rpm.TransactionSet("/", 0)
    ts.setVSFlags(flags)
    return ts


def verifier(dbpath):
    ts = transaction(dbpath)
    ts.setKeyring(ts.getKeyring())

    def check(blob):
        try:
            ts.hdrCheck(blob)
            return "ok"
        except rpm.error as exc:
            return "no key" if str(exc) == "public key not available" else "bad"
    return check


def identity(header):
    """Name and digest of the signed region, not of tags added to the header."""
    region = header[rpm.RPMTAG_HEADERIMMUTABLE]
    if not region:
        return None, None
    count, _ = struct.unpack(">II", region[:8])
    data = 8 + 16 * count
    name = None
    for i in range(count):
        tag, kind, offset, _ = struct.unpack(">IIiI", region[8 + 16 * i:24 + 16 * i])
        if tag == NAME and kind == STRING:
            start = data + offset
            name = region[start:region.index(b"\0", start)].decode()
            break
    return name, hashlib.sha256(bytes.fromhex("8eade80100000000") + region).hexdigest()


def added_tags(blob):
    """Tags of a database record that are outside the signed region."""
    count, _ = struct.unpack(">II", blob[:8])
    entries = [struct.unpack(">IIiI", blob[8 + 16 * i:24 + 16 * i]) for i in range(count)]
    if entries[0][0] != REGION_TAG:
        raise ValueError("no signed region")
    trailer = 8 + 16 * count + entries[0][2]
    size = -struct.unpack(">IIiI", blob[trailer:trailer + 16])[2] // 16
    if not 0 < size <= count:
        raise ValueError("bad signed region")
    return {entry[0] for entry in entries[size:]}


def stored_keys(ring):
    """The key as rpm stores it, for each key in a keyring."""
    ts = transaction(ring, rpm._RPMVSF_NOSIGNATURES)
    return {h["version"]: list(h[rpm.RPMTAG_PUBKEYS]) for h in ts.dbMatch("name", "gpg-pubkey")}


def key_entry_fingerprint(header, blob, pinned):
    """Fingerprint of a gpg-pubkey entry that holds exactly one pinned key, or None."""
    count, _ = struct.unpack(">II", blob[:8])
    tags = [struct.unpack(">I", blob[8 + 16 * i:12 + 16 * i])[0] for i in range(count)]
    if (len(tags) != len(KEY_ENTRY_TAGS) or set(tags) != KEY_ENTRY_TAGS or header["filenames"]
            or not all(p.startswith("gpg(") for p in header["providename"])):
        return None
    fingerprint = header["version"]
    if pinned.get(fingerprint) != list(header[rpm.RPMTAG_PUBKEYS]):
        return None
    return fingerprint


def unindexed(db, names):
    """Records that are not in the Name index under their own name."""
    con = sqlite3.connect(os.path.join(db, "rpmdb.sqlite"))
    rows = set(con.execute("select key, hnum from Name"))
    con.close()
    return [number for number, name in names.items() if (name, number) not in rows]


def check_database(root, rpms, work, key_files):
    db = database(root)
    rings, pinned = [], {}
    for source, (fingerprint, allowed) in KEYS.items():
        ring = os.path.join(work, "ring-" + fingerprint)
        run("rpmkeys", "--dbpath", ring, "--import", key_files[source])
        listed = run("rpmkeys", "--dbpath", ring, "--list").splitlines()
        if len(listed) != 1 or listed[0].split()[0] != fingerprint:
            die(f"{source} does not hold exactly the expected key")
        rings.append((source, verifier(ring), allowed))
        pinned.update(stored_keys(ring))
    empty = os.path.join(work, "ring-empty")
    os.mkdir(empty)
    no_key = verifier(empty)

    ts = transaction(empty, rpm._RPMVSF_NOSIGNATURES)
    built = set()
    for path in rpms:
        with open(path, "rb") as f:
            built.add(identity(ts.hdrFromFdno(f)))

    listing = subprocess.run(["rpmkeys", "--dbpath", db, "--list"], check=True, text=True,
                             capture_output=True, env={**os.environ, "LC_ALL": "C"})
    if listing.stderr:
        die(f"rpmkeys reported a problem while listing the keys of the image: {ascii(listing.stderr)}")
    keys = [line.split()[0] for line in listing.stdout.splitlines()]
    errors = [f"{ascii(key)}: key not expected in the image"
              for key in keys if key not in FINGERPRINTS]

    ts = transaction(db, rpm._RPMVSF_NOSIGNATURES)
    headers = {h[rpm.RPMTAG_DBINSTANCE]: h for h in ts.dbMatch()}
    con = sqlite3.connect(os.path.join(db, "rpmdb.sqlite"))
    blobs = dict(con.execute("select hnum, blob from Packages"))
    con.close()
    if set(headers) != set(blobs) or len(blobs) < MIN_PACKAGES:
        die(f"rpm database not read in full or too small: {len(headers)} headers, {len(blobs)} records")

    count, present, entry_keys = {}, set(), []
    for number, blob in blobs.items():
        h = headers[number]
        name, digest = identity(h)
        state = no_key(blob)
        kind = None
        if state == "no key":
            # Signed: the empty keyring cannot verify it, one of ours must.
            kind = next((source for source, check, allowed in rings
                         if (allowed is None or name in allowed) and check(blob) == "ok"), None)
        elif state == "ok":
            if name and (name, digest) in built:
                kind = "built here"
            elif name == "gpg-pubkey":
                fingerprint = key_entry_fingerprint(h, blob, pinned)
                if fingerprint in FINGERPRINTS:
                    kind = "key entries"
                    entry_keys.append(fingerprint)
        reason = None
        if kind is None and name == "gpg-pubkey" and state == "ok":
            reason = ("key entry not accepted: its tags, files, provides or key are not "
                      "those of an entry for an expected key")
        elif kind is None:
            reason = {"no key": "key not expected", "ok": "not signed"}.get(state, "bad signature")
        elif added_tags(blob) - ADDED_TAGS:
            reason = "unexpected tags"
        if reason:
            errors.append(f"{ascii(h['nevra'])}: {reason}")
        else:
            count[kind] = count.get(kind, 0) + 1
            present.add(name)
    if sorted(entry_keys) != sorted(keys) or len(set(keys)) != len(keys):
        errors.append(f"the key entries ({len(entry_keys)}) are not the keys that rpm "
                      f"reads ({len(keys)})")
    hidden = unindexed(db, {number: h["name"] for number, h in headers.items()})
    if hidden:
        errors.append(f"records missing from the name index: {len(hidden)}")
    errors += [f"{name}: missing" for name in REQUIRED - present]
    for kind, n in sorted(count.items()):
        print(f"  {n:5d}  {kind}")
    if errors:
        die("the ISO was not accepted:\n  " + "\n  ".join(sorted(errors)))
    print(f"OK: {len(blobs)} records")


def key_path(source, directory):
    if source.startswith("https://"):
        return os.path.join(directory, KEYS[source][0] + ".asc")
    return os.path.join(TOP, "keys", source)


def fetch(directory):
    for source in KEYS:
        if source.startswith("https://"):
            subprocess.run(["curl", "-q", "-fsSL", "--proto", "=https", "--connect-timeout", "30",
                            "--max-time", "120", "--max-filesize", "1000000",
                            "-o", key_path(source, directory), source], check=True)


def outside(iso, directory, rpms):
    argv = ["bwrap", "--unshare-all", "--unshare-user", "--disable-userns", "--die-with-parent",
            "--new-session", "--clearenv",
            "--setenv", "PATH", "/usr/bin:/usr/sbin", "--setenv", "HOME", "/nonexistent",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib64", "/lib64",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/bin", "/bin",
            "--ro-bind", "/etc/crypto-policies", "/etc/crypto-policies",
            "--dev", "/dev", "--proc", "/proc",
            "--size", str(WORK_SIZE), "--tmpfs", "/tmp",
            "--size", str(WORK_SIZE), "--tmpfs", "/work",
            "--ro-bind", os.path.join(TOP, "keys"), "/in/keys",
            "--ro-bind", os.path.abspath(directory), "/in/fetched",
            "--ro-bind", os.path.abspath(__file__), "/in/tests/check.py"]
    for i, path in enumerate([iso, *rpms]):
        argv += ["--ro-bind", os.path.abspath(path), f"/in/{i}"]
    argv += ["/usr/bin/python3", "-I", "/in/tests/check.py", "--inside", str(len(rpms) + 1)]
    return subprocess.run(argv, stdin=subprocess.DEVNULL).returncode


def inside(number):
    check_database(extract_db("/in/0", "/work"), [f"/in/{i}" for i in range(1, number)], "/work",
                   {source: key_path(source, "/in/fetched") for source in KEYS})


if __name__ == "__main__":
    if sys.argv[1:2] == ["--inside"]:
        inside(int(sys.argv[2]))
    elif sys.argv[1:2] == ["--fetch"] and len(sys.argv) == 3:
        fetch(sys.argv[2])
    elif len(sys.argv) > 3:
        sys.exit(outside(sys.argv[1], sys.argv[2], sys.argv[3:]))
    else:
        sys.exit(__doc__)
