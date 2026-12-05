#!/usr/bin/env python3
"""Adapt the 5.15 SUSFS patch to vfs_statx()'s backported error guard.

5.15.227 LTS added

    error = vfs_getattr(&path, stat, request_mask, flags);
    if (error)
        goto out_path;

between vfs_getattr() and the mnt_id assignment in vfs_statx(). The SUSFS
patch's pre-image jumps straight from vfs_getattr() to mnt_id, so hunk #5 of
fs/stat.c rejects ("Hunk #5 FAILED at 282"). Fold the guard into the hunk as
context (and bump both line counts) so the SUSFS hooks land after the error
check. No-op on sublevels that do not carry the guard.
"""
import sys

root = sys.argv[1]
patch_path = root + "/50_add_susfs_in_gki-android13-5.15.patch"
src_path = root + "/fs/stat.c"

src = open(src_path, encoding="utf-8").read()
anchor_src = "\terror = vfs_getattr(&path, stat, request_mask, flags);\n" \
             "\tif (error)\n" \
             "\t\tgoto out_path;\n"
if anchor_src not in src:
    print("5.15 stat guard: source has no vfs_statx error guard; nothing to adapt")
    sys.exit(0)

patch = open(patch_path, encoding="utf-8").read()

old_anchor = (
    " \terror = vfs_getattr(&path, stat, request_mask, flags);\n"
    "+\n"
    "+#ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n"
)
new_anchor = (
    " \terror = vfs_getattr(&path, stat, request_mask, flags);\n"
    " \tif (error)\n"
    " \t\tgoto out_path;\n"
    "+\n"
    "+#ifdef CONFIG_KSU_SUSFS_SUS_KSTAT\n"
)
if new_anchor in patch:
    print("5.15 stat guard: patch already adapted")
    sys.exit(0)
if old_anchor not in patch:
    sys.exit("ERROR: 5.15 stat guard: patch anchor not found")

patch = patch.replace(old_anchor, new_anchor, 1)

old_hdr = "@@ -218,12 +282,38 @@ static int vfs_statx("
new_hdr = "@@ -218,14 +282,40 @@ static int vfs_statx("
if patch.count(old_hdr) != 1:
    sys.exit("ERROR: 5.15 stat guard: hunk header matched "
             + str(patch.count(old_hdr)) + " times")
patch = patch.replace(old_hdr, new_hdr, 1)

open(patch_path, "w", encoding="utf-8").write(patch)
print("5.15 stat guard: adapted fs/stat.c hunk for the 5.15.227 error guard")
