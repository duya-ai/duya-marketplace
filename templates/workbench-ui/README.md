# Static workbench extension starter

Copy both files into your own plug-in directory. Change the ID and display name in `duya-plugin.json`. Edit the single JSON declaration in `index.html` to change the panel, sidebar section, or accent color. Delete the contributions you do not need. Do not repeat their titles or mount points in the manifest.

To try it without publishing, copy both files to a new subdirectory under `plugins/` in your local Duya data root. Refresh Plugin Hub, enable the plug-in, and open Coding. The panel appears alongside Files and Changes in a session. Disable the plug-in to remove all its contributions.

No build step or Kernel code is needed. This static template cannot execute scripts, read a workspace, or save documents. Publishing an official package is separate: assign its official package ID, choose the files for release review, and regenerate the index.
