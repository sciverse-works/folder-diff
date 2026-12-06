# Folder Diff

Compare two directory trees before archiving, deploying or verifying a backup.

```sh
python folder_diff.py before after
```

Requires Python 3.10+ and no extra packages. Compares regular files byte-for-byte at matching case-sensitive relative paths. Ignores empty directories, timestamps, permissions, and links or reparse points encountered inside the trees. Run on stable inputs for a consistent report. Source files are read only.

The JSON Lines output uses `left-only`, `right-only` and `changed`. Exit codes are 0 for no differences, 1 for differences, and 2 for scan or argument errors.
