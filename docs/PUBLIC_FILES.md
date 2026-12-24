# Public repository contents

This repository publishes the Streamlit app, executable research notebook, method documentation and numerical experiment outputs. Manuscripts, assignment templates, supervisor feedback, reference-manager libraries, slides and submission archives remain in the local project directory.

The feature archive, model weights and clinical images are also excluded from Git. The public app displays recorded rankings and supports viewing a local Kvasir folder in the browser. The private research package contains the assets needed for local reproduction.

Before committing, stage the intended files and run the following command from the repository root.

```bash
python scripts/check_public_files.py
```

The check examines the staged contents. It rejects paths outside the public file list, files over 10 MiB, email addresses, personal Windows paths and a few credential patterns. The GitHub workflow also runs it after pushes and on pull requests. These checks complement manual review. They cannot determine whether arbitrary prose contains private information, and a workflow failure after a push does not undo publication.

Only the results comparison chart is permitted as a standalone PNG. Notebook PNG outputs must be reviewed to confirm that they are experimental plots. The notebook should never contain private document attachments.

Git ignore rules do not remove already tracked files or erase history. If a private file is ever committed, removing it from the latest tree alone does not remove earlier copies.
