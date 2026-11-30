# Climplus DSL Training v1

## Repository organisation

The repository is organised by training session: each session has its own folder containing the notebooks and any supporting material (data, images, exercises) for that session. Folder names start with the session's number in the programme, so they sort in timeline order.

```
Climplus_DSL_Training_v1/
├── NN_<Session Name>/         # one folder per training session, NN = place in the programme
│   ├── *.ipynb                # notebook(s) for the session
│   └── data/                  # session-specific data files (if any)
├── pyproject.toml             # shared Python version and dependencies
├── uv.lock                    # locked dependency versions
├── .env.example               # example environment file
└── README.md                  # this file
```

### Programme

Numbered sessions have (or will have) a folder in this repository; the number is the start of the folder name.

| Time | No. | Session | Folder | Slides |
|---|---|---|---|---|
| **Day 1, 1 December** | | **Best practice and foundations**<br><ins>beginner and experienced</ins> | | |
| 09:00 – 09:15 | | Intro session | | |
| 09:15 – 10:15 | | Workshop on science integrity / FAIR principles | | |
| 10:15 – 10:45 | | *break* | | |
| 10:45 – 12:00 | 01 | Workflow management, Git, AI-assisted workflows | [`01_Workflow_Git_AI/`](01_Workflow_Git_AI/) | |
| 12:00 – 13:00 | | *lunch* | | |
| 13:00 – 14:00 | 02 | Workshop on dataset types and sources | | |
| 14:00 – 15:00 | 03 | Computational research tools: GPUStack, OnDemand, TextLab | [`03_Computational_Research_Tools/`](03_Computational_Research_Tools/) | |
| 15:00 – 15:30 | | *break* | | |
| 15:30 – 17:00 | 04 | HPC hands-on | [`04_HPC/`](04_HPC/) | |
| | | | | |
| **Day 2, 2 December** | | **Programming and data processing**<br><ins>beginner track</ins> | | |
| 09:00 – 10:15 | 05 | Python basics | [`05_Python_Basics/`](05_Python_Basics/) | |
| 10:15 – 10:45 | | *break* | | |
| 10:45 – 12:00 | 06 | NumPy, pandas | [`06_NumPy_pandas/`](06_NumPy_pandas/) | |
| 12:00 – 13:00 | | *lunch* | | |
| 13:00 – 14:15 | 07 | Images, time series, and graphs | [`07_Data_types/`](07_Data_types/) | [PDF](07_Data_types/07_slides.pdf) |
| 14:15 – 14:45 | | *break* | | |
| 14:45 – 15:45 | 08 | LLM-based data processing, beginner | [`08_LLM_Data_Processing/beginner/`](08_LLM_Data_Processing/beginner/) | [PDF](08_LLM_Data_Processing/beginner/LLM-based%20data%20processing_Beginner.pdf) |
| 15:45 – 16:00 | | Q&A and closing session | | |
| | | | | |
| **Day 2, 2 December** | | **Programming and data processing**<br><ins>experienced track</ins> | | |
| 09:00 – 10:15 | 09 | Recap: Python basics, NumPy, pandas, images, time series, and graphs | [Python basics](05_Python_Basics/python_basics.ipynb), [NumPy and pandas](06_NumPy_pandas/numpy_pandas.ipynb), [images, time series, and graphs](07_Data_types/07_data_types.ipynb) | |
| 10:15 – 10:45 | | *break* | | |
| 10:45 – 12:00 | 10 | Data formats, NetCDF, HDF5, Zarr | [`10_Climate_data_formats/`](10_Climate_data_formats/) | [PDF](10_Climate_data_formats/10_slides.pdf) |
| 12:00 – 13:00 | | *lunch* | | |
| 13:00 – 14:15 | 08 | LLM-based data processing, advanced | [`08_LLM_Data_Processing/advanced/`](08_LLM_Data_Processing/advanced/) | [PDF](08_LLM_Data_Processing/advanced/LLM-based%20data%20processing_Advanced.pdf) |
| 14:15 – 14:45 | | *break* | | |
| 14:45 – 16:00 | | Q&A and closing session | | |

- **Session folders** are self-contained: you can work through a session without needing files from other sessions.
- **Dependencies** are shared across sessions and managed from the repository root. If you are setting up a standalone `clim-course` folder for the Day 1 exercises, follow the [Day 1 setup guide](01_Workflow_Git_AI/SETUP.md), which uses the same project files.

## Local Environment Setup

This project uses [uv](https://docs.astral.sh/uv/) to manage its Python 3.13 environment. [`pyproject.toml`](pyproject.toml) declares the Python requirement and dependencies; [`uv.lock`](uv.lock) records the exact package versions.

---

### 1. Install uv

#### macOS / Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Alternatively, with Homebrew (macOS):

```bash
brew install uv
```

#### Windows

In PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On either platform, open a new terminal and verify the installation:

```powershell
uv --version
```

### 2. Set up the environment

From the repository root, run:

```sh
uv sync
uv run python --version
```

`uv sync` finds or downloads Python 3.13, creates `.venv` in the repository root, and installs the versions recorded in `uv.lock`. The version check should report Python 3.13.x. This one `.venv` serves every session: no activation is needed when running commands with `uv run`, and in VS Code you select `.venv` as the notebook kernel.

The optional `whisper` dependency group is only needed for the [HPC laptop exercise](04_HPC/LAPTOP_EXERCISE.md). The exercise commands install it on demand with `uv run --group whisper`.
---

### Environment File
Create a copy of the .env.example file with
```
cp .env.example .env
```
Populate the environment variables (follow instructions by facilitator)

