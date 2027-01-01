# Day 005 — Track a controlled change

This project shows the status of six fictional campus shuttle routes, A to F. I used Python to serve the route data on my computer and Git to save each version.

**The main task was to change one thing and prove it.** I changed route C from `On time` to `Delayed`. I checked that the other five routes stayed `On time`. Then I tested what would happen if another person changed C to `Cancelled` or a route went missing.

## What happened to route C?

| Version | Route C | Other routes | Git commit |
| --- | --- | --- | --- |
| Starting version | On time | A, B, D, E, F on time | `d29e531` |
| First change | Delayed | A, B, D, E, F on time | `6ac4240` |
| Second change | Cancelled | A, B, D, E, F on time | `c4e6b16` |
| Final version | Delayed | A, B, D, E, F on time | `f80a591` |

The final version has **all six routes**. I checked it in a fresh copy of the project. The submission ZIP contains the evidence log with commands, Git differences and test results.

## How the project works

The data lives in [public/status.json](public/status.json). A JSON file stores data in a format that Python and a browser can read. Each route has four fields. Here is the final record for C.

```json
{
  "route": "C",
  "state": "Delayed",
  "updated_at": "2027-01-01T09:50:49.931039+00:00",
  "version": 1
}
```

The `route` field identifies the shuttle. The `state` tells passengers what is happening. The `updated_at` field records the time. The `version` field is a positive number in the data. Git gives each saved snapshot its own commit ID, such as `f80a591`.

| File | What it does |
| --- | --- |
| [settings.json](settings.json) | Sets the folder to `public`, the port to `8014` and the maximum age to 60 minutes. |
| [sample.py](sample.py) | Creates sample route data. The `good` sample puts all six routes on time. |
| [app.py](app.py) | Runs a local web server and serves files from the public folder. |
| [start.py](start.py) | Checks that `status.json` exists before starting the server. |
| [validate.py](validate.py) | Checks the JSON, required fields, duplicate routes, allowed states, timestamps and version numbers. |
| [health.py](health.py) | Downloads the live file and checks that all six routes are valid and fresh. |
| [release_check.py](release_check.py) | Reads two saved Git versions and reports missing routes. |
| [demo.py](demo.py) | Starts a test server, tries good and bad samples, and checks the results. |

## Try the project

I used Windows PowerShell, Python 3.11 and Git. The scripts use Python's built-in libraries.

Open PowerShell in the project folder. On my computer I used this command.

```powershell
cd "A:\devops docs\lyrcon tasks\002_devops_cloud\05_take a controlled change"
python --version
git --version
```

### Check the saved versions first

Run this from the Git repository that contains the Day 005 commits. The server can stay stopped.

```powershell
python release_check.py d29e531 f80a591
```

The first ID is the starting version. The second is the final version. I got this result.

```text
d29e531 ['A', 'B', 'C', 'D', 'E', 'F'] C = On time
f80a591 ['A', 'B', 'C', 'D', 'E', 'F'] C = Delayed
PASS: both versions contain all six routes
```

The submission ZIP includes the saved JSON files in `versions/`. To run the Git comparison, use the repository with its commit history. To run the local server, the extracted ZIP is enough.

I renamed the folder from `day005` to `05_take a controlled change` after the exercise. The checker reads both paths. The commands in the history below show the original folder name.

### Run the live service with fresh data

The saved sample has a fixed timestamp. After 60 minutes, the live check reports a stale timestamp. To try the live check today, make a temporary copy and generate fresh data there. **Run `sample.py good` only in the copy** because it replaces the file and resets C to `On time`.

```powershell
$test = Join-Path $env:TEMP ("shuttle-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $test
New-Item -ItemType Directory -Path "$test\public"
Copy-Item -Path *.py, settings.json -Destination $test
cd $test
python sample.py good
python start.py
```

Leave this terminal open. The server listens at [http://127.0.0.1:8014/status.json](http://127.0.0.1:8014/status.json). The address `127.0.0.1` means your own computer.

Open a second terminal in the same temporary folder. Run these commands.

```powershell
python health.py
Invoke-RestMethod http://127.0.0.1:8014/status.json | Format-Table route,state
```

The first command checks readiness. The second shows you what passengers would see. For the fresh sample, expect six rows with `On time`. To try the delayed case, edit only C's state in the temporary `public/status.json` and repeat both commands.

In my original delayed test, the server returned HTTP 200, the health check exited with `0`, and the table showed C as `Delayed`. Press **Ctrl+C** in the first terminal to stop the server.

## How I completed Day 005

The commands below show how I built the project. The branches already exist in my repository. To follow the history without changing files, use the `git log`, `git diff` and `git show` commands below.

### 1. Prepare a working starting version

I copied the Day 004 Python files and settings into `day005`. I used a separate folder so I could test changes safely. The first time I ran the sample command, Python reported `Public folder does not exist`. The settings pointed to a folder called `public`, so I created it inside `day005`.

```powershell
New-Item -ItemType Directory -Path public
python demo.py
python sample.py good
python start.py
```

I ran the demo first because it creates and removes its own test file. Then I made the good sample and checked it in a second terminal with `python health.py`. All six routes were ready. I stopped the server before saving the files.

### 2. Save the baseline in Git

A **baseline** is the working version I can return to. A **commit** is a saved snapshot. A **branch** gives me a place to try a change while keeping the starting version available.

I created the branch with `git switch -c day005-baseline` before copying the Day 004 files. The `-c` option creates the branch and switches to it.

```powershell
git add app.py demo.py health.py sample.py settings.json start.py validate.py public/status.json
git commit -m "Day 005(take a controlled change): save working six-route shuttle baseline"
git rev-parse HEAD
git ls-files public/status.json
```

`git add` selects the files for the next commit. `git rev-parse HEAD` prints the full ID of the current commit. The last command confirmed that Git tracked the data file. That matters because a fresh checkout needs the file to start the service.

### 3. Change just route C

```powershell
git switch -c day005-delayed
code public\status.json
git diff -- public/status.json
```

I changed C's state and saved the file before running `git diff`. The minus sign shows the old line. The plus sign shows the new line.

```diff
     "route": "C",
-    "state": "On time",
+    "state": "Delayed",
```

I checked that only this line changed, then saved the new version.

```powershell
git add public/status.json
git commit -m "Change route C to Delayed"
git diff d29e531 6ac4240 -- ":/day005/public/status.json"
```

The last command lets me review the same change later, even after committing it.

### 4. Add a check that works offline

I added `release_check.py` in commit `6b30c93`. It uses Git to read the file from each commit. For example, this command prints the original data.

```powershell
git show d29e531:day005/public/status.json
python release_check.py d29e531 6ac4240
```

The script checks both files with `validate.py`, lists the route IDs and prints C's state. It compares the two sets of IDs to find deletions. Finally, it checks that both versions contain exactly A through F.

The script can pass when C changes from `On time` to `Cancelled` because both states are valid. I used the Git diff and the printed state to confirm which change I wanted. The offline check also works after the timestamps get old.

### 5. Create and resolve a conflict

I started another branch from the same baseline. I changed C to `Cancelled` there.

```powershell
git switch -c day005-cancelled day005-baseline
code public\status.json
git add public/status.json
git commit -m "Change route C to Cancelled"
git switch day005-delayed
git merge day005-cancelled
```

Both branches changed the same line. Git asked me to choose a value. I kept `Delayed` because the shuttle could still run later. In this merge, `--ours` selected the file from the current branch, `day005-delayed`.

```powershell
git restore --ours -- public/status.json
git add public/status.json
git commit -m "Resolve route C conflict by keeping Delayed"
git log -1 --oneline
python release_check.py d29e531 HEAD
```

The merge produced `f80a591`. The checker showed C as `Delayed` and all six route IDs.

### 6. Check a fresh copy and recover a missing file

I made a fresh copy to prove that the saved files were enough to reproduce the result.

```powershell
$copy = Join-Path $env:TEMP "day005-review"
git clone --branch day005-delayed (git rev-parse --show-toplevel) $copy
cd "$copy\day005"
Get-Content public\status.json | ConvertFrom-Json | Format-Table route,state
```

The copy showed C as `Delayed`. I moved the file out of this copy to simulate a missing file. The start script reported the missing file. I then tried two ways to recover it.

```powershell
Move-Item public\status.json ..\saved-status.json
python start.py
git restore --source=d29e531 -- public/status.json
Get-Content public\status.json | ConvertFrom-Json | Format-Table route,state
git restore --source=f80a591 -- public/status.json
Get-Content public\status.json | ConvertFrom-Json | Format-Table route,state
git diff -- public/status.json
```

The baseline restored C to `On time`. The merge restored C to `Delayed` and preserved the reviewed change. The final diff was empty. The recovered file matched the merged version exactly.

### 7. Test a missing route

In the review copy, I created a test branch and removed the F record and the comma after E. The file still contained valid JSON.

```powershell
git switch -c day005-missing-f
code public\status.json
git add public/status.json
git commit -m "Test case: remove route F"
python release_check.py day005-delayed HEAD
$LASTEXITCODE
```

The test commit was `bf0bb23`. The checker printed `FAIL: deleted routes ['F']` and returned exit code `1`. This was the expected result. The test proved that the checker caught the missing route.

```powershell
git switch day005-delayed
python release_check.py d29e531 HEAD
```

The final check passed with exit code `0`. F was back and C was still `Delayed`. The deletion commit exists in the review copy.

## Day 004 checks I repeated

I ran `python demo.py` in a temporary folder with an empty `public` directory and the server stopped. All 11 checks gave the expected exit codes. The faults were simulated. The results below came from running the tests.

| Test | Observed result |
| --- | --- |
| Server stopped | Exit 1, connection failed |
| File missing before startup | Exit 1, startup stopped |
| Delayed startup with retry | Exit 0, server became ready |
| Healthy sample | Exit 0, all six routes ready |
| File missing while running | HTTP 404, exit 2 |
| File restored | Exit 0 |
| Broken JSON | Exit 3 |
| Empty list | Exit 4 |
| Duplicate route B | Exit 4 |
| Old timestamp on F | Exit 5 |
| Normal sample again | Exit 0 |

The `evidence.txt` file in the submission ZIP shows each command and result.

## What I learned

HTTP 200 tells me that the server returned a file. The duplicate-route test also returned HTTP 200, but the data failed validation. I need to check the contents too.

Git lets me see exactly what changed and recover a known version. The live check tells me whether passengers can use the current data. The offline check tells me whether a saved change lost any routes.
