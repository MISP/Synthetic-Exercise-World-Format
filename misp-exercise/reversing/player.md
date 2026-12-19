# NACRE-04 · Which observations count?

Your desk has received 14 small Linux x86-64 programs. Each one selects rows from a table of invented observations. You need to explain what the rule recognizes and which fictional family profiles could fit the evidence.

Start with **case-01**. Work through **09 and 10 together**, then **11 and 12 together**. Save **14** for the campaign comparison. Case numbers do not encode family IDs.

## Analyse a case

1. Open a file from `bin/` in a disassembler such as Ghidra, or use the commands below. You can finish the lab without running any sample.
2. Locate `main`, then follow its call to `review`. Identify the event table and its length. The result uses one bit per row. Bit 0 selects row 1, bit 1 selects row 2, and so on.
3. Recover the selection rule. Include time boundaries, join keys and any state that changes as records arrive. Identify at least one plausible row the rule rejects.
4. Use the observation guide below, then consult `reference.md`. Record the supported technique IDs, family candidates and a limit on the inference in `worksheet.csv`. A capability assigned to a family may appear in only one of its campaigns.
5. For cases 11 and 12, open `second-brief.md` after recording your first assessment. For 14, explain which observations belong to the first batch and which belong to the second. Optional clues are in `hints.md`.

On Linux x86-64, start in the extracted player folder.

```sh
sha256sum -c SHA256SUMS
file bin/case-01
objdump -d -M intel --disassemble=review bin/case-01
objdump -s -j .rodata bin/case-01
```

Running a supplied program is optional. It accepts no data and prints only the number of selected records. If your archive reader dropped the execute permission, use `chmod +x bin/case-01` before `./bin/case-01`. Use a lab machine for classroom work.

## Observation guide

The symbol `events` starts a chronological table. Each record occupies eight bytes. Multi-byte quantities are unsigned and little-endian. The compact layout is the same in all cases.

| Byte offset | Width | Field |
|---|---|---|
| 0 | 2 | Tick within this fictional trace |
| 2 | 1 | Observation kind, in decimal below |
| 3 | 1 | Reporting desk number |
| 4 | 2 | Reference number |
| 6 | 2 | Reading, quantity or related reference, depending on context |

For example, the bytes `0a 00 1d 03 2c 01 04 00` describe tick 10, kind 29, desk 3, reference 300, value 4. Convert immediate values to the same number base before comparing.

| Kind | Observation | Kind | Observation |
|---|---|---|---|
| 11 | Local document read | 21 | Internal page replaced |
| 12 | Shared drive read | 22 | Public page replaced |
| 13 | Cloud object read | 23 | Service stopped |
| 14 | Local mailbox read | 24 | Claimed role or identity |
| 15 | Hosted mailbox read | 25 | Suspicious invitation through a service |
| 16 | Scheduled batch opened | 26 | Account access lost |
| 17 | Archive utility receipt | 27 | Unapproved debit |
| 18 | Desktop image recorded | 28 | Stored record edited |
| 19 | Audio excerpt recorded | 29 | Approval recorded |
| 20 | Video excerpt recorded | 30 | Batch reset |
| 31 | Service healthy | | |

These records describe fictional reports. A byte marking a mailbox read is a label. The programs only compare numbers in their own tables. No real mail, screen, account, service or network is accessed by the case logic.
