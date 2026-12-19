# NACRE-04 · Reverse engineering the evidence

Teams analyse 14 small C programs, one for each fictional Nacre malware family. Each program **classifies records in a fixed, synthetic event table**. The binaries contain no malware and have no input or operational capability. A student can solve every case with static analysis.

## Prepare a session

From the repository root on Linux x86-64, with Python 3.10+ and GCC installed, run the following command.

```sh
python3 misp-exercise/reversing/build.py
```

The build produces two ZIP files under `misp-exercise/reversing/build/`. Alternatively, download the **NACRE-04** workflow artifacts on GitHub.

- Give participants **nacre-04-player.zip** only. It contains the binaries, their checksums, an analyst worksheet, optional hints, a family reference and a second briefing.
- Keep **nacre-04-instructor.zip** for the debrief. Open `key.md` for the expected rows, reasoning, UUIDs, campaign overlaps and DNS observations. The `src/` directory contains the C code.

The repository and workflow artifacts are public. For a blind session, distribute just the player ZIP and ask teams to work offline before looking up the source. Never upload the exercise binaries as malware sightings or send their hashes to production block lists.

## Run the exercise

| Round | Cases | Suggested task |
|---|---|---|
| Orientation | 01–04 | Read a record layout, identify branch conditions and justify rejected observations. |
| Correlation | 05–08 | Track state, timing and references across desks. |
| Ambiguity | 09–10 | List both viable families before using the independent context. Explain why matching techniques alone cannot distinguish them. |
| Resolver review | 11–12 | Compare the Shoal Recursor inventories and assess the limits of family attribution. |
| Extension | 13–14 | Recover a service interval and separate the channels reported in two campaigns. |

For a 60-minute class, allow 10 minutes for case 01, 20 minutes for 09–10, 20 minutes for 11–12 and 10 minutes to compare assessments. Leave the other cases for independent practice.

Score each case out of ten. Award three points for the exact rows, three for the rule and a rejected row, two for the technique mapping and two for explaining uncertainty. In 09–10, accept both candidate families before the additional evidence arrives. In 11–12, require teams to distinguish deployment from causation.

For a MISP handover, use a training instance. Record the sample hash as an exercise identifier with IDS disabled. Add the supported family as a hypothesis and record the cited incident, campaign and contrary evidence in an Analyst Note. The synthetic rows are teaching examples and add no new facts to Nacre’s incident register.

## Reproduce one result

In the instructor folder, run these commands to compare the player count with the selected row numbers.

```sh
gcc -std=c11 -O0 src/main.c src/case-01.c -o example
./example
gcc -std=c11 -O0 -DINSTRUCTOR src/main.c src/case-01.c -o explained
./explained
```

The build keeps function symbols for orientation and uses `-O0` for 01–04, `-Og` for 05–08 and `-O1` for 09–14. All cases share the same record layout. The build compares both modes with the answer key and validates family, campaign, incident, DNS and advisory references against the repository. Compiler versions can change the bytes, so use the checksums shipped with each build.
