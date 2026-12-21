# Sweep chunks (20MB split)
Reassemble: cat part-000.bin part-001.bin ... part-010.bin > all.tgz && tar xzf all.tgz
Contains all 1,919 files from MANIFEST.md (10 m-endorphin trees + fetch goal). SHA256SUMS.txt verifies each part.
Note: earlier part-003.tar.gz in this folder is superseded by these parts; ignore it.
