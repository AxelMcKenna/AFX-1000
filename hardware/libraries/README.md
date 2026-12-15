# Shared KiCad library snapshots

These directories preserve complete, identical library trees from historical fabrication trials. Each directory name is the Git tree ID of its original contents. The [archive manifest](../archive/fabrication-v1.json) maps each tree to the trials that use it.

Treat these files as immutable. Editing a shared footprint would change every linked trial. Make a private copy for new work. Different library variants stay separate even where individual footprint names match.

Use a checkout with symbolic link support. Include this directory in sparse checkouts of historical trials. See [restoring an independent copy](../archive/README.md) for archive access and checks that need ordinary directories.
